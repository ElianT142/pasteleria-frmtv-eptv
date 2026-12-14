from rest_framework import serializers

from catalogo.models import linea, producto


class LineaSerializer(serializers.ModelSerializer):
    class Meta:
        model = linea
        fields = ['id', 'nombre']


class ProductoSerializer(serializers.ModelSerializer):
    linea = serializers.StringRelatedField()
    porciones = serializers.IntegerField(source='cantidad', read_only=True)
    stock = serializers.IntegerField(source='stock_dia', min_value=0)
    agotado = serializers.ReadOnlyField()
    imagen = serializers.ImageField(read_only=True)

    class Meta:
        model = producto
        fields = ['id', 'nombre', 'linea', 'precio', 'porciones', 'apto_celiacos',
                  'stock', 'agotado', 'disponibilidad', 'imagen']
        read_only_fields = ['nombre', 'apto_celiacos']