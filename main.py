"""Run all four analyses on a supplied restaurant CSV."""
from pathlib import Path
import argparse
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from src.data_cleaning import load_data
from src import ratings_analysis, cuisine_analysis, geographic_analysis, restaurant_chains

ROOT = Path(__file__).resolve().parent


def run(dataset, root=ROOT):
    df, audit = load_data(dataset)
    charts = root / 'visualizations'
    outputs = root / 'outputs'
    reports = root / 'reports'
    for directory in (charts, outputs, reports):
        directory.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(dataset)
    pd.DataFrame({'column': raw.columns, 'dtype': raw.dtypes.astype(str).values,
                  'missing': raw.isna().sum().values}).to_csv(outputs / 'column_audit.csv', index=False)
    plt.style.use('seaborn-v0_8-whitegrid')
    tables = {}
    for module in (ratings_analysis, cuisine_analysis, geographic_analysis, restaurant_chains):
        tables.update(module.analyze(df, charts))
    for name, table in tables.items():
        table.to_csv(outputs / f'{name}.csv', index=False)
    pd.DataFrame([audit]).to_csv(outputs / 'summary_statistics.csv', index=False)
    pd.DataFrame([{'metric': k, 'value': v} for k, v in audit.items()] +
                 [{'metric': 'mean_rating', 'value': df.rating.mean()},
                  {'metric': 'mean_votes', 'value': df.votes.mean()}]).to_csv(
                      outputs / 'analysis_results.csv', index=False)
    write_report(df, audit, tables, reports)
    return tables


def write_report(df, audit, tables, directory):
    def leader(table, name, value):
        if table.empty:
            return 'No eligible observations'
        row = table.iloc[0]
        return f"{row[name]} ({row[value]:.2f})"

    ranges = tables['rating_ranges'].sort_values('restaurants', ascending=False)
    cuisines = tables['cuisine_combinations']
    ranking = tables['cuisine_ranking']
    clusters = tables['geo_clusters']
    chains = tables['potential_chains']
    clustered = clusters[clusters.cluster != '-1']
    top_cuisine = cuisines.head(3)
    cuisine_details = ', '.join(f"{r.combination} ({r.restaurants} rows, {r.mean_rating:.2f} rated mean)"
                               for r in top_cuisine.itertuples() if pd.notna(r.mean_rating))
    chain_details = ', '.join(f"{r.chain_name} ({r.outlets} outlets, {r.mean_rating:.2f} rating, {r.total_votes:.0f} votes)"
                             for r in chains.head(5).itertuples() if pd.notna(r.mean_rating) and pd.notna(r.total_votes))
    city_details = ''
    if 'City' in df:
        cities = df.City.value_counts().head(3)
        city_details = ', '.join(f'{city} ({count})' for city, count in cities.items())
    cluster_detail = ''
    city_file = directory.parent / 'outputs' / 'cluster_cities.csv'
    if not clustered.empty and city_file.is_file():
        city_table = pd.read_csv(city_file, dtype={'cluster': str})
        largest_id = str(clustered.sort_values('restaurants', ascending=False).iloc[0]['cluster'])
        leaders = city_table[city_table.cluster == largest_id].sort_values('restaurants', ascending=False).head(3)
        cluster_detail = ', '.join(f'{r.City} ({r.restaurants})' for r in leaders.itertuples())
    report = f"""# Cognifyz Technologies — Level 2 Restaurant Analysis

## Introduction and objectives
This exploratory analysis examines restaurant ratings, cuisine combinations,
geographic concentration and potential chains to support business decisions.
The implementation uses Python, pandas, NumPy, Matplotlib, Seaborn, Plotly and scikit-learn.

## Dataset and preparation
The source is a restaurant-level CSV with names, ratings, votes, cuisines and
coordinates. The column audit in ../outputs/ records data types and missing values.
The input contained {audit['input_rows']} rows. Removed {audit['exact_duplicates']}
exact duplicates, leaving {audit['clean_rows']} rows. Ratings outside 1–5 or missing
were excluded from rating calculations ({audit['unrated_or_invalid']} rows).
Missing or invalid coordinates affected {audit['invalid_coordinates']} rows.
Missing cuisines affected {audit['missing_cuisines']} rows.
Negative votes were excluded. Each remaining row is treated as an observation.
The most represented cities are {city_details or 'unavailable'}.

## Task 1 — Ratings
Ratings were grouped into one-point intervals to identify the most common range.
The leading range is {leader(ranges, 'rating_range', 'restaurants')}.
Mean votes are {df.votes.mean():.2f}, with median {df.votes.median():.2f},
minimum {df.votes.min():.2f} and maximum {df.votes.max():.2f}.
The histogram and range chart describe customer ratings, while the vote
distribution helps assess differences in engagement. See the rating and vote
charts in ../visualizations/ and the corresponding CSV tables in ../outputs/.

## Task 2 — Cuisine combinations
Complete comma-separated combinations were normalized for case and order.
The most common combination is {leader(cuisines, 'combination', 'restaurants')}.
Among combinations with at least {cuisine_analysis.MIN_RATED} valid ratings,
the highest mean is {leader(ranking, 'combination', 'mean_rating')}.
Frequency indicates representation in this dataset. Ratings can guide further
research into appealing menus, with sample size and location considered.
The three most frequent combinations are {cuisine_details or 'unavailable'}.
The leading rated combination may have a small sample, so its mean should be
validated with additional observations.
See cuisine_combinations.png, cuisine_ratings.png and cuisine_frequency.png.

## Task 3 — Geography
Valid coordinates were mapped and clustered using DBSCAN with a 1 km radius
and five minimum samples. {len(clustered)} clusters were identified.
{('Largest cluster by restaurant count is ' + leader(clustered.sort_values('restaurants', ascending=False), 'cluster', 'restaurants')) if not clustered.empty else 'No clusters met the density threshold.'}
The cluster CSV provides approximate centers. Concentrations can inform local
market research. Results depend on the chosen radius and sample coverage.
Cluster −1 represents noise. The cluster_cities.csv table provides city counts
where the source includes a City column.
The largest cluster's city breakdown is {cluster_detail or 'unavailable'}.
See locations.html, density.html and clusters.html when valid coordinates exist.
Map tiles require an internet connection.

## Task 4 — Potential chains
Names were normalized for case and repeated names at two or more distinct
addresses or coordinate pairs were treated as potential chains.
The largest candidate is {leader(chains, 'chain_name', 'outlets')}.
Ratings and votes are aggregated over matching rows. Shared names can belong
to unrelated businesses, and missing locations can reduce outlet counts.
Among the five largest candidates, the observed figures are {chain_details or 'unavailable'}.
Outlet count reflects footprint, while votes provide a separate measure of engagement.
Use these comparisons to prioritize verification of brands and customer engagement.
See chain charts and potential_chains.csv.

## Overall business insights and conclusion
Use the observed rating ranges, cuisine frequencies and mapped concentrations
to prioritize follow-up research. Vote counts reflect engagement and may vary
with restaurant age and coverage. These descriptive comparisons cannot establish
causation or confirm franchise ownership. Validate candidates and review local
market conditions before making investment decisions.
"""
    (directory / 'Level_2_Final_Report.md').write_text(report, encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=ROOT / 'dataset' / 'restaurant_data.csv')
    args = parser.parse_args()
    try:
        run(args.data)
    except (FileNotFoundError, ValueError) as exc:
        parser.exit(1, f'Analysis stopped: {exc}\n')
