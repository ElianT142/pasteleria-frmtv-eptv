from django.shortcuts import redirect, render
from catalogo.models import linea, producto, encargo
from catalogo.forms import EncargoForm, RegistroForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from catalogo.servicios import crear_encargo
# Create your views here.

from django.shortcuts import render, redirect, get_object_or_404

def detalle(request, id):
    prod = get_object_or_404(producto, id=id, disponibilidad=True)
    return render(request, 'detalle.html', {'producto': prod})

def index(request):
    productos = producto.objects.filter(disponibilidad=True).select_related('linea')
    q = request.GET.get('q', '').strip()
    linea_id = request.GET.get('linea', '')
    if q:
        productos = productos.filter(nombre__icontains=q)
    if linea_id.isdigit():
        productos = productos.filter(linea_id=linea_id)
    return render(request, 'index.html', {
        'productos': productos,
        'lineas': linea.objects.all(),
        'q': q,
        'linea_sel': linea_id,
    })

@login_required
def boleta(request, codigo):
    venta = get_object_or_404(encargo, codigo=codigo, usuario=request.user)
    return render(request, 'boleta.html', {'venta': venta})


@login_required
def mis_encargos(request):
    encargos = encargo.objects.filter(usuario=request.user).select_related('producto')
    return render(request, 'mis_encargos.html', {'encargos': encargos})


@login_required
def encargar(request, id):
    prod = get_object_or_404(producto, id=id, disponibilidad=True)
    if prod.agotado:
        return render(request, 'encargar.html', {'producto': prod, 'agotado': True})

    form = EncargoForm(request.POST or None, producto=prod)
    if request.method == 'POST' and form.is_valid():
        try:
            enc = crear_encargo(request.user, prod,
                                form.cleaned_data['cantidad'],
                                form.cleaned_data['fecha_retiro'])
        except ValidationError as error:
            form.add_error('cantidad', error)
        else:
            messages.success(request, f'Encargo registrado. Tu código es {enc.codigo}.')
            return redirect('boleta', codigo=enc.codigo)

    return render(request, 'encargar.html', {'producto': prod, 'form': form})
def registro(request):
    form = RegistroForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Cuenta creada. Ya puedes iniciar sesión.')
        return redirect('login')
    return render(request, 'registro.html', {'form': form})