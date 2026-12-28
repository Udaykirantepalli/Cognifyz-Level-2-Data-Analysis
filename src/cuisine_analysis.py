"""Compare full cuisine combinations with a minimum rating sample."""
import matplotlib.pyplot as plt
from .data_cleaning import combination

MIN_RATED = 5


def analyze(df, charts):
    data = df.assign(combination=df.cuisines.map(combination)).dropna(subset=['combination'])
    table = data.groupby('combination').agg(restaurants=('name', 'size'),
        rated=('rating', 'count'), mean_rating=('rating', 'mean')).reset_index()
    table = table.sort_values(['restaurants', 'combination'], ascending=[False, True])
    top = table.head(10)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top.combination.iloc[::-1], top.restaurants.iloc[::-1], color='#167d9a')
    ax.set(title='Top cuisine combinations', xlabel='Restaurants')
    fig.savefig(charts / 'cuisine_combinations.png', bbox_inches='tight')
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 6))
    rated = top.dropna(subset=['mean_rating']).iloc[::-1]
    ax.barh(rated.combination, rated.mean_rating, color='#29866d')
    ax.set(title='Mean rating of popular combinations', xlabel='Mean rating', xlim=(0, 5))
    fig.savefig(charts / 'cuisine_ratings.png', bbox_inches='tight')
    plt.close(fig)
    fig, ax = plt.subplots()
    ax.hist(table.restaurants, bins=25, color='#167d9a')
    ax.set(title='Frequency of cuisine combinations', xlabel='Restaurants per combination', ylabel='Combinations')
    fig.savefig(charts / 'cuisine_frequency.png', bbox_inches='tight')
    plt.close(fig)
    return {'cuisine_combinations': table,
            'cuisine_ranking': table[table.rated >= MIN_RATED].sort_values('mean_rating', ascending=False)}
