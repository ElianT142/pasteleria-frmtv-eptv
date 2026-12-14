from rest_framework import mixins, permissions, viewsets

from catalogo.models import encargo, linea, producto
from catalogo.serializers import EncargoSerializer, LineaSerializer, ProductoSerializer


class LineaViewSet(mixins.ListModelMixin,
                   mixins.RetrieveModelMixin,
                   viewsets.GenericViewSet):
    queryset = linea.objects.all()
    serializer_class = LineaSerializer


class ProductoViewSet(mixins.ListModelMixin,
                      mixins.RetrieveModelMixin,
                      viewsets.GenericViewSet):
    serializer_class = ProductoSerializer

    def get_queryset(self):
        productos = producto.objects.filter(disponibilidad=True).select_related('linea')
        if self.action == 'list':
            linea_id = self.request.query_params.get('linea', '')
            if linea_id.isdigit():
                productos = productos.filter(linea_id=linea_id)
            buscar = self.request.query_params.get('buscar', '').strip()
            if buscar:
                productos = productos.filter(nombre__icontains=buscar)
        return productos

class EncargoViewSet(mixins.ListModelMixin,
                     mixins.CreateModelMixin,
                     mixins.RetrieveModelMixin,
                     viewsets.GenericViewSet):
    serializer_class = EncargoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return encargo.objects.filter(usuario=self.request.user).select_related('producto')

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)