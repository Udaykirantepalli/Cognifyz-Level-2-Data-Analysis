"""Map valid coordinates and cluster nearby observations using haversine distance."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.cluster import DBSCAN

EARTH_KM = 6371.0088
EPS_KM = 1
MIN_SAMPLES = 5


def analyze(df, charts):
    geo = df.dropna(subset=['latitude', 'longitude']).copy()
    if geo.empty:
        return {'geo_clusters': pd.DataFrame(columns=['cluster', 'restaurants'])}
    coords = np.radians(geo[['latitude', 'longitude']].to_numpy())
    labels = DBSCAN(eps=EPS_KM / EARTH_KM, min_samples=MIN_SAMPLES,
                    metric='haversine', algorithm='ball_tree').fit_predict(coords)
    geo['cluster'] = labels.astype(str)
    if 'City' in geo:
        (charts.parent / 'outputs').mkdir(exist_ok=True)
        geo.groupby(['cluster', 'City'], dropna=False).size().rename('restaurants').reset_index().to_csv(
            charts.parent / 'outputs' / 'cluster_cities.csv', index=False)
    center = {'lat': float(geo.latitude.median()), 'lon': float(geo.longitude.median())}
    options = dict(lat='latitude', lon='longitude', center=center, zoom=5,
                   map_style='open-street-map', hover_name='name')
    px.scatter_map(geo, title='Restaurant locations', **options).write_html(charts / 'locations.html')
    density = go.Figure(go.Densitymap(lat=geo.latitude, lon=geo.longitude, radius=12))
    density.update_layout(title='Restaurant density', map=dict(style='open-street-map', center=center, zoom=5))
    density.write_html(charts / 'density.html')
    px.scatter_map(geo, color='cluster', title='DBSCAN clusters (−1 denotes noise)',
                   **options).write_html(charts / 'clusters.html')
    return {'geo_clusters': geo.groupby('cluster').agg(restaurants=('name', 'size'),
            latitude=('latitude', 'mean'), longitude=('longitude', 'mean')).reset_index()}
