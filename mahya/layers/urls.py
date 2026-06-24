from django.urls import path

from layers import views

urlpatterns = [
    path('', views.map_page, name='map'),
    path('api/health/', views.health_check, name='health_check'),
    path('api/stats/', views.layer_stats, name='layer_stats'),
    path('api/layers/', views.layers_geojson, name='layers_geojson'),
    path('api/clear/', views.clear_data_view, name='clear_data'),
    path('api/import/', views.import_geojson_view, name='import_geojson'),
]