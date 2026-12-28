"""Estimate potential chains from repeated names and distinct locations."""
import matplotlib.pyplot as plt
import pandas as pd


def analyze(df, charts):
    data = df.dropna(subset=['name']).copy()
    data['chain_name'] = data.name.str.casefold()
    # Coordinates identify locations when addresses are unavailable.
    data['site'] = data.location.str.casefold()
    coords = data.latitude.round(5).astype(str) + ',' + data.longitude.round(5).astype(str)
    data['site'] = data.site.fillna(coords.where(data.latitude.notna()))
    table = data.groupby('chain_name').agg(outlets=('site', 'nunique'),
        mean_rating=('rating', 'mean'), rated=('rating', 'count'),
        total_votes=('votes', lambda s: s.sum(min_count=1)),
        mean_votes=('votes', 'mean')).reset_index()
    table = table[table.outlets >= 2].sort_values(['outlets', 'chain_name'], ascending=[False, True])
    top = table.head(10).iloc[::-1]
    for col, title, filename in [('outlets', 'Potential chains by outlet count', 'chain_outlets'),
            ('mean_rating', 'Mean rating of largest potential chains', 'chain_ratings'),
            ('total_votes', 'Total votes of largest potential chains', 'chain_votes')]:
        fig, ax = plt.subplots(figsize=(9, 5))
        valid = top.dropna(subset=[col])
        ax.barh(valid.chain_name, valid[col], color='#167d9a')
        ax.set(title=title, xlabel=col.replace('_', ' ').title())
        fig.savefig(charts / f'{filename}.png', bbox_inches='tight')
        plt.close(fig)
    fig, ax = plt.subplots()
    valid = table.dropna(subset=['mean_rating'])
    ax.scatter(valid.outlets, valid.mean_rating, alpha=.65, color='#29866d')
    ax.set(title='Outlets and ratings of potential chains', xlabel='Distinct outlets', ylabel='Mean rating')
    fig.savefig(charts / 'chain_outlets_ratings.png', bbox_inches='tight')
    plt.close(fig)
    return {'potential_chains': table}
