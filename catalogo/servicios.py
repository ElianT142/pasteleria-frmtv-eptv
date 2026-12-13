from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from catalogo.models import encargo, producto

CANTIDAD_MAXIMA = 3


def validar_cantidad(prod, cantidad):
    """Regla de negocio: entre 1 y 3 unidades y sin superar el stock."""
    if not 1 <= cantidad <= CANTIDAD_MAXIMA:
        raise ValidationError('La cantidad debe estar entre 1 y 3.')
    if prod is not None and cantidad > prod.stock_dia:
        raise ValidationError(f'Solo quedan {prod.stock_dia} unidades disponibles.')


def validar_fecha_retiro(fecha):
    """Regla de negocio: la fecha de retiro no puede ser anterior a hoy."""
    if fecha < timezone.localdate():
        raise ValidationError('La fecha de retiro no puede ser anterior a hoy.')


def crear_encargo(usuario, prod, cantidad, fecha_retiro):
    """Crea el encargo y descuenta el stock en una sola transacción."""
    with transaction.atomic():
        prod = producto.objects.select_for_update().get(pk=prod.pk)
        validar_cantidad(prod, cantidad)
        enc = encargo.objects.create(
            usuario=usuario, producto=prod,
            cantidad=cantidad, fecha_retiro=fecha_retiro)
        prod.stock_dia -= cantidad
        prod.save(update_fields=['stock_dia'])
    return enc