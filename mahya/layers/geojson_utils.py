import json

from django.contrib.gis.geos import GEOSGeometry
from django.db import transaction

from layers.models import Line, Point, Polygon

BATCH_SIZE = 500

MODEL_BY_TYPE = {
    'Point': Point,
    'LineString': Line,
    'Polygon': Polygon,
}

LAYER_EXPORT_MAP = {
    'point': (Point, 'point'),
    'line': (Line, 'line'),
    'polygon': (Polygon, 'polygon'),
}


def _geometry_parts(geometry_dict):
    geom = GEOSGeometry(json.dumps(geometry_dict), srid=4326)
    geom_type = geom.geom_type

    if geom_type in MODEL_BY_TYPE:
        return [(geom_type, geom)]

    if geom_type == 'MultiPoint':
        return [('Point', part) for part in geom]
    if geom_type == 'MultiLineString':
        return [('LineString', part) for part in geom]
    if geom_type == 'MultiPolygon':
        return [('Polygon', part) for part in geom]

    return []


def import_geojson(data):
    if data.get('type') == 'Feature':
        features = [data]
    elif data.get('type') == 'FeatureCollection':
        features = data.get('features', [])
    else:
        raise ValueError('Only Feature or FeatureCollection is supported')

    buckets = {name: [] for name in MODEL_BY_TYPE}

    for feature in features:
        geometry = feature.get('geometry')
        if not geometry:
            continue

        properties = feature.get('properties') or {}

        for geom_type, geom in _geometry_parts(geometry):
            model = MODEL_BY_TYPE[geom_type]
            buckets[geom_type].append(model(properties=properties, geom=geom))

    saved = {'points': 0, 'lines': 0, 'polygons': 0}

    with transaction.atomic():
        if buckets['Point']:
            Point.objects.bulk_create(buckets['Point'], batch_size=BATCH_SIZE)
            saved['points'] = len(buckets['Point'])
        if buckets['LineString']:
            Line.objects.bulk_create(buckets['LineString'], batch_size=BATCH_SIZE)
            saved['lines'] = len(buckets['LineString'])
        if buckets['Polygon']:
            Polygon.objects.bulk_create(buckets['Polygon'], batch_size=BATCH_SIZE)
            saved['polygons'] = len(buckets['Polygon'])

    return saved


def get_stats():
    points = Point.objects.count()
    lines = Line.objects.count()
    polygons = Polygon.objects.count()
    return {
        'points': points,
        'lines': lines,
        'polygons': polygons,
        'total': points + lines + polygons,
    }


def clear_all_data():
    with transaction.atomic():
        deleted = {
            'points': Point.objects.count(),
            'lines': Line.objects.count(),
            'polygons': Polygon.objects.count(),
        }
        Point.objects.all().delete()
        Line.objects.all().delete()
        Polygon.objects.all().delete()
    deleted['total'] = deleted['points'] + deleted['lines'] + deleted['polygons']
    return deleted


def export_geojson(layer_type=None):
    from django.core import serializers

    if layer_type:
        if layer_type not in LAYER_EXPORT_MAP:
            raise ValueError('Type must be point, line, or polygon')
        layers = [LAYER_EXPORT_MAP[layer_type]]
    else:
        layers = list(LAYER_EXPORT_MAP.values())

    features = []

    for model, layer_name in layers:
        queryset = model.objects.only('id', 'properties', 'geom')
        if not queryset.exists():
            continue

        raw = serializers.serialize(
            'geojson',
            queryset,
            geometry_field='geom',
            fields=('properties',),
        )
        collection = json.loads(raw)

        for feature in collection['features']:
            props = feature['properties']
            attrs = props.pop('properties', {}) or {}
            props.update(attrs)
            props['layer_type'] = layer_name
            props['db_id'] = feature.get('id')
            features.append(feature)

    return {'type': 'FeatureCollection', 'features': features}