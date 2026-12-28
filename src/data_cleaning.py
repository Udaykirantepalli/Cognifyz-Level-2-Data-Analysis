"""Load and validate restaurant records using explicit column aliases."""
from pathlib import Path
import re
import pandas as pd

ALIASES = {
    'name': ['restaurant_name', 'restaurant', 'name'],
    'rating': ['aggregate_rating', 'aggregated_rating', 'rating'],
    'votes': ['votes', 'vote_count'],
    'cuisines': ['cuisines', 'cuisine'],
    'latitude': ['latitude', 'lat'],
    'longitude': ['longitude', 'lon', 'lng'],
    'location': ['address', 'location', 'locality'],
    'id': ['restaurant_id', 'res_id'],
}
REQUIRED = ('name', 'rating', 'votes', 'cuisines', 'latitude', 'longitude')


def load_data(path):
    """Return cleaned rows and an audit. Rating zero denotes unrated."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f'Dataset missing: {path}. Supply the original restaurant CSV.')
    raw = pd.read_csv(path)
    normalized = {re.sub(r'[^a-z0-9]+', '_', str(c).lower()).strip('_'): c for c in raw.columns}
    if len(normalized) != len(raw.columns):
        raise ValueError('Column names collide after normalization. Rename them before loading.')
    mapping = {}
    for key, aliases in ALIASES.items():
        match = next((normalized[a] for a in aliases if a in normalized), None)
        if match is not None:
            mapping[match] = key
    missing = set(REQUIRED) - set(mapping.values())
    if missing:
        raise ValueError(f'Missing fields {sorted(missing)}. Available columns: {list(raw.columns)}')
    audit = {'input_rows': len(raw), 'exact_duplicates': int(raw.duplicated().sum())}
    df = raw.drop_duplicates().rename(columns=mapping).copy()
    for col in ('name', 'cuisines', 'location'):
        if col not in df:
            df[col] = pd.NA
        df[col] = df[col].astype('string').str.strip().str.replace(r'\s+', ' ', regex=True).replace('', pd.NA)
    for col in ('rating', 'votes', 'latitude', 'longitude'):
        df[col] = pd.to_numeric(df[col], errors='coerce').replace([float('inf'), -float('inf')], float('nan'))
    audit['unrated_or_invalid'] = int((~df.rating.between(1, 5)).sum())
    df['rating'] = df.rating.where(df.rating.between(1, 5))
    df['votes'] = df.votes.where(df.votes.ge(0))
    valid_geo = df.latitude.between(-90, 90) & df.longitude.between(-180, 180) & ~((df.latitude == 0) & (df.longitude == 0))
    audit['invalid_coordinates'] = int((~valid_geo).sum())
    df.loc[~valid_geo, ['latitude', 'longitude']] = float('nan')
    audit['missing_cuisines'] = int(df.cuisines.isna().sum())
    audit['clean_rows'] = len(df)
    return df.reset_index(drop=True), audit


def combination(value):
    """Canonicalize complete combinations so ordering and case do not split groups."""
    if pd.isna(value):
        return pd.NA
    parts = {p.strip().casefold() for p in str(value).split(',') if p.strip()}
    return ', '.join(sorted(parts)) if parts else pd.NA
