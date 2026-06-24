from django.contrib import admin
from django.contrib.gis.admin import GISModelAdmin

from layers.models import Line, Point, Polygon


@admin.register(Point)
class PointAdmin(GISModelAdmin):
    list_display = ('id',)


@admin.register(Line)
class LineAdmin(GISModelAdmin):
    list_display = ('id',)


@admin.register(Polygon)
class PolygonAdmin(GISModelAdmin):
    list_display = ('id',)