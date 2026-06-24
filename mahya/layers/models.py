from django.contrib.gis.db import models


class Point(models.Model):
    properties = models.JSONField(default=dict, blank=True, verbose_name='Properties')
    geom = models.PointField(srid=4326, spatial_index=True, verbose_name='Point')

    class Meta:
        verbose_name = 'Point'
        verbose_name_plural = 'Points'


class Line(models.Model):
    properties = models.JSONField(default=dict, blank=True, verbose_name='Properties')
    geom = models.LineStringField(srid=4326, spatial_index=True, verbose_name='Line')

    class Meta:
        verbose_name = 'Line'
        verbose_name_plural = 'Lines'


class Polygon(models.Model):
    properties = models.JSONField(default=dict, blank=True, verbose_name='Properties')
    geom = models.PolygonField(srid=4326, spatial_index=True, verbose_name='Polygon')

    class Meta:
        verbose_name = 'Polygon'
        verbose_name_plural = 'Polygons'