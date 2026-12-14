from rest_framework import mixins, viewsets

from catalogo.models import linea, producto
from catalogo.serializers import LineaSerializer, ProductoSerializer


class LineaViewSet(mixins.ListModelMixin,
                   mixins.RetrieveModelMixin,
                   viewsets.GenericViewSet):
    queryset = linea.objects.all()
    serializer_class = LineaSerializer


class ProductoViewSet(mixins.ListModelMixin,
                      mixins.RetrieveModelMixin,
                      viewsets.GenericViewSet):
    queryset = producto.objects.filter(disponibilidad=True).select_related('linea')
    serializer_class = ProductoSerializer