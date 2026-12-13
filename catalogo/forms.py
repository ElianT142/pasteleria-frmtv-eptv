from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone
from catalogo.models import encargo

class EncargoForm(forms.ModelForm):
    class Meta:
        model = encargo
        fields = ['nombre', 'correo', 'fecha_retiro', 'cantidad']
        widgets = {'fecha_retiro': forms.DateInput(attrs={'type': 'date'})}

    def __init__(self, *args, producto=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.producto = producto
        for campo in self.fields.values():
            campo.widget.attrs['class'] = 'form-control'

    def clean_fecha_retiro(self):
        fecha = self.cleaned_data['fecha_retiro']
        if fecha < timezone.localdate():
            raise forms.ValidationError('La fecha de retiro no puede ser anterior a hoy.')
        return fecha

    def clean_cantidad(self):
        cantidad = self.cleaned_data['cantidad']
        if not 1 <= cantidad <= 3:
            raise forms.ValidationError('La cantidad debe estar entre 1 y 3.')
        if self.producto and cantidad > self.producto.stock_dia:
            raise forms.ValidationError(
                f'Solo quedan {self.producto.stock_dia} unidades disponibles.')
        return cantidad

class RegistroForm(UserCreationForm):
    first_name = forms.CharField(label='Nombre', max_length=150)
    email = forms.EmailField(label='Correo')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.widget.attrs['class'] = 'form-control'

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Ya existe una cuenta con este correo.')
        return email