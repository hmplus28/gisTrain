import json

from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from layers.geojson_utils import clear_all_data, export_geojson, get_stats, import_geojson


def map_page(request):
    return render(request, 'layers/map.html')


@require_GET
def health_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
        return JsonResponse({'ok': True, 'database': 'connected'})
    except Exception as exc:
        return JsonResponse({'ok': False, 'database': 'disconnected', 'error': str(exc)}, status=503)


@require_GET
def layer_stats(request):
    return JsonResponse(get_stats())


@require_GET
def layers_geojson(request):
    layer_type = request.GET.get('type')
    try:
        return JsonResponse(export_geojson(layer_type=layer_type))
    except ValueError as exc:
        return JsonResponse({'ok': False, 'error': str(exc)}, status=400)


@csrf_exempt
@require_POST
def clear_data_view(request):
    deleted = clear_all_data()
    return JsonResponse({
        'ok': True,
        'message': f'{deleted["total"]} features deleted',
        'deleted': deleted,
    })


@csrf_exempt
@require_POST
def import_geojson_view(request):
    try:
        if request.content_type and 'application/json' in request.content_type:
            data = json.loads(request.body)
        elif request.FILES.get('file'):
            data = json.loads(request.FILES['file'].read().decode('utf-8'))
        else:
            return JsonResponse({'ok': False, 'error': 'No JSON file provided'}, status=400)

        saved = import_geojson(data)
        total = saved['points'] + saved['lines'] + saved['polygons']

        return JsonResponse({
            'ok': True,
            'message': f'{total} features saved',
            'saved': saved,
        })
    except json.JSONDecodeError:
        return JsonResponse({'ok': False, 'error': 'Invalid JSON format'}, status=400)
    except ValueError as exc:
        return JsonResponse({'ok': False, 'error': str(exc)}, status=400)
    except Exception as exc:
        return JsonResponse({'ok': False, 'error': str(exc)}, status=500)