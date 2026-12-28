# Cognifyz Technologies — Level 2 Restaurant Analysis

## Introduction and objectives
This exploratory analysis examines restaurant ratings, cuisine combinations,
geographic concentration and potential chains to support business decisions.
The implementation uses Python, pandas, NumPy, Matplotlib, Seaborn, Plotly and scikit-learn.

## Dataset and preparation
The source is a restaurant-level CSV with names, ratings, votes, cuisines and
coordinates. The column audit in ../outputs/ records data types and missing values.
The input contained 9551 rows. Removed 0
exact duplicates, leaving 9551 rows. Ratings outside 1–5 or missing
were excluded from rating calculations (2148 rows).
Missing or invalid coordinates affected 497 rows.
Missing cuisines affected 9 rows.
Negative votes were excluded. Each remaining row is treated as an observation.
The most represented cities are New Delhi (5473), Gurgaon (1118), Noida (1080).

## Task 1 — Ratings
Ratings were grouped into one-point intervals to identify the most common range.
The leading range is >3–4 (4388.00).
Mean votes are 156.91, with median 31.00,
minimum 0.00 and maximum 10934.00.
The histogram and range chart describe customer ratings, while the vote
distribution helps assess differences in engagement. See the rating and vote
charts in ../visualizations/ and the corresponding CSV tables in ../outputs/.

## Task 2 — Cuisine combinations
Complete comma-separated combinations were normalized for case and order.
The most common combination is north indian (936.00).
Among combinations with at least 5 valid ratings,
the highest mean is european, mediterranean, north indian (4.59).
Frequency indicates representation in this dataset. Ratings can guide further
research into appealing menus, with sample size and location considered.
The three most frequent combinations are north indian (936 rows, 3.18 rated mean), chinese, north indian (616 rows, 3.11 rated mean), mughlai, north indian (395 rows, 3.28 rated mean).
The leading rated combination may have a small sample, so its mean should be
validated with additional observations.
See cuisine_combinations.png, cuisine_ratings.png and cuisine_frequency.png.

## Task 3 — Geography
Valid coordinates were mapped and clustered using DBSCAN with a 1 km radius
and five minimum samples. 96 clusters were identified.
Largest cluster by restaurant count is 60 (3312.00)
The cluster CSV provides approximate centers. Concentrations can inform local
market research. Results depend on the chosen radius and sample coverage.
Cluster −1 represents noise. The cluster_cities.csv table provides city counts
where the source includes a City column.
The largest cluster's city breakdown is New Delhi (3311), Noida (1).
See locations.html, density.html and clusters.html when valid coordinates exist.
Map tiles require an internet connection.

## Task 4 — Potential chains
Names were normalized for case and repeated names at two or more distinct
addresses or coordinate pairs were treated as potential chains.
The largest candidate is cafe coffee day (83.00).
Ratings and votes are aggregated over matching rows. Shared names can belong
to unrelated businesses, and missing locations can reduce outlet counts.
Among the five largest candidates, the observed figures are cafe coffee day (83 outlets, 3.00 rating, 2428 votes), domino's pizza (79 outlets, 2.93 rating, 6643 votes), subway (63 outlets, 3.00 rating, 6124 votes), green chick chop (51 outlets, 3.10 rating, 964 votes), mcdonald's (48 outlets, 3.41 rating, 5291 votes).
Outlet count reflects footprint, while votes provide a separate measure of engagement.
Use these comparisons to prioritize verification of brands and customer engagement.
See chain charts and potential_chains.csv.

## Overall business insights and conclusion
Use the observed rating ranges, cuisine frequencies and mapped concentrations
to prioritize follow-up research. Vote counts reflect engagement and may vary
with restaurant age and coverage. These descriptive comparisons cannot establish
causation or confirm franchise ownership. Validate candidates and review local
market conditions before making investment decisions.
