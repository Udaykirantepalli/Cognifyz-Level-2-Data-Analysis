"""Summarize ratings and votes and export charts."""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def analyze(df, charts):
    ratings = df.rating.dropna()
    ranges = pd.cut(ratings, [1, 2, 3, 4, 5], include_lowest=True,
                    labels=['1–2', '>2–3', '>3–4', '>4–5'])
    table = ranges.value_counts(sort=False).rename_axis('rating_range').reset_index(name='restaurants')
    fig, ax = plt.subplots()
    ax.hist(ratings, bins=[1, 2, 3, 4, 5], color='#167d9a', edgecolor='white')
    ax.set(title='Distribution of rated restaurants', xlabel='Aggregate rating', ylabel='Restaurants')
    fig.savefig(charts / 'ratings_histogram.png', bbox_inches='tight')
    plt.close(fig)
    fig, ax = plt.subplots()
    sns.barplot(data=table, x='rating_range', y='restaurants', color='#167d9a', ax=ax)
    ax.set(title='Restaurants by rating range', xlabel='Rating range', ylabel='Restaurants')
    fig.savefig(charts / 'rating_ranges.png', bbox_inches='tight')
    plt.close(fig)
    fig, ax = plt.subplots()
    ax.hist(df.votes.dropna(), bins=40, color='#167d9a')
    ax.set(title='Distribution of restaurant votes', xlabel='Votes', ylabel='Restaurants')
    fig.savefig(charts / 'votes_distribution.png', bbox_inches='tight')
    plt.close(fig)
    return {'rating_ranges': table, 'vote_summary': df.votes.describe().rename_axis('statistic').reset_index(name='votes')}
