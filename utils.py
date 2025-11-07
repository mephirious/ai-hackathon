import os
import pandas as pd
from math import radians, cos, sin, sqrt, atan2
from typing import List, Dict, Tuple, TypedDict, Optional


EARTH_RADIUS_KM: float = 6371.0


class POI(TypedDict, total=False):
    name: str
    city: str
    region: str
    district: str
    address: str
    category: str
    subcategory: str
    hours: str
    lat: float
    lon: float
    distance_km: float
    description: str


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = EARTH_RADIUS_KM
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c


def _read_csv_with_fallbacks(csv_path: str, sep: str = ';') -> pd.DataFrame:
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    try:
        return pd.read_csv(csv_path, sep=sep, encoding='utf-8-sig', on_bad_lines='skip', low_memory=False)
    except UnicodeDecodeError:
        return pd.read_csv(csv_path, sep=sep, encoding='utf-8', on_bad_lines='skip', low_memory=False)


def _validate_headers(df: pd.DataFrame) -> None:
    russian_headers = {'Название', 'Широта', 'Долгота'}
    english_headers = {'name', 'lat', 'lon'}
    columns = set(df.columns)
    if not (russian_headers.issubset(columns) or english_headers.issubset(columns)):
        raise ValueError("CSV missing required headers: expected {'Название','Широта','Долгота'} or {'name','lat','lon'}")


def load_poi_data(csv_path: str = "data/gis.csv", delimiter: str = ';') -> pd.DataFrame:
    df = _read_csv_with_fallbacks(csv_path, sep=delimiter)
    _validate_headers(df)

    rename_map = {
        'Название': 'name',
        'Город': 'city',
        'Рубрика': 'category',
        'Подрубрика': 'subcategory',
        'Время работы': 'hours',
        'Адрес': 'address',
        'Широта': 'lat',
        'Долгота': 'lon',
        'Регион': 'region',
        'Район': 'district',
    }
    df = df.rename(columns=rename_map)

    cols = ['name', 'city', 'region', 'district', 'address', 'category', 'subcategory', 'hours', 'lat', 'lon']
    df = df[[c for c in cols if c in df.columns]]
    if not set(['name', 'lat', 'lon']).issubset(df.columns):
        raise ValueError("CSV normalization failed: required columns missing after rename")

    for col in ['lat', 'lon']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    df = df.dropna(subset=['lat', 'lon'])

    if 'description' not in df.columns:
        df['description'] = df.apply(
            lambda row: f"{row.get('category', '')} {row.get('subcategory', '')}".strip(),
            axis=1
        )

    if 'city' in df.columns and 'region' in df.columns:
        df['city'] = df['city'].fillna(df['region'])

    if df.empty:
        fallback = pd.DataFrame([
            {'name': 'CoffeeNOVA', 'city': 'Астана', 'lat': 51.1094, 'lon': 71.4267, 'category': 'Кафе', 'description': 'Кафе с розетками', 'hours': '10:00–22:00'},
            {'name': 'Starbucks Mega', 'city': 'Астана', 'lat': 51.1098, 'lon': 71.4260, 'category': 'Кофейня', 'description': 'Кофе, Wi-Fi', 'hours': '09:00–23:00'},
        ])
        df = fallback

    return df


def retrieve_nearby_poi(df: pd.DataFrame, user_latlon: Tuple[float, float], max_dist: float = 3.0) -> List[POI]:
    lat, lon = user_latlon
    df = df.dropna(subset=['lat', 'lon']).copy()
    distances = df.apply(lambda row: haversine(lat, lon, row['lat'], row['lon']), axis=1)
    df['distance_km'] = distances
    nearby = df[df['distance_km'] <= max_dist].copy()
    nearby = nearby.sort_values('distance_km').head(10)

    result: List[POI] = []
    for _, row in nearby.iterrows():
        result.append({
            'name': str(row.get('name', 'Без названия')),
            'city': str(row.get('city', 'Астана')),
            'lat': float(row['lat']),
            'lon': float(row['lon']),
            'distance_km': round(float(row['distance_km']), 3),
            'description': str(row.get('description', '')),
            'category': str(row.get('category', '')),
            'hours': str(row.get('hours', ''))
        })
    return result


def filter_by_tags(poi_list: List[Dict], tags: List[str]) -> List[Dict]:
    if not tags:
        return poi_list
    filtered: List[Dict] = []
    for p in poi_list:
        text = f"{p['name']} {p['description']} {p['category']} {p.get('city', '')}".lower()
        if any(tag.lower() in text for tag in tags):
            filtered.append(p)
    return filtered