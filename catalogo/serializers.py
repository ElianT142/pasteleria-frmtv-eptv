from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from catalogo.models import encargo, linea, producto
from catalogo.models import producto as Producto
from catalogo.servicios import crear_encargo, validar_cantidad, validar_fecha_retiro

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

class EncargoSerializer(serializers.ModelSerializer):
    usuario = serializers.ReadOnlyField(source='usuario.username')
    producto = serializers.PrimaryKeyRelatedField(
        queryset=Producto.objects.filter(disponibilidad=True))
    producto_nombre = serializers.ReadOnlyField(source='producto.nombre')
    total = serializers.ReadOnlyField()

    class Meta:
        model = encargo
        fields = ['id', 'codigo', 'usuario', 'producto', 'producto_nombre',
                  'cantidad', 'fecha_retiro', 'total', 'fecha_encargo']
        read_only_fields = ['codigo', 'fecha_encargo']

    def validate_fecha_retiro(self, fecha):
        validar_fecha_retiro(fecha)
        return fecha

    def validate(self, datos):
        prod = datos['producto']
        if prod.agotado:
            raise serializers.ValidationError(
                {'producto': 'El producto está agotado por hoy.'})
        try:
            validar_cantidad(prod, datos['cantidad'])
        except DjangoValidationError as error:
            raise serializers.ValidationError({'cantidad': error.messages})
        return datos

    def create(self, validated_data):
        return crear_encargo(
            validated_data['usuario'], validated_data['producto'],
            validated_data['cantidad'], validated_data['fecha_retiro'])