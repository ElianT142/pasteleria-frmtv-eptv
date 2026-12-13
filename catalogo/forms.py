from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from catalogo.models import encargo
from catalogo.servicios import validar_cantidad, validar_fecha_retiro

class EncargoForm(forms.ModelForm):
    class Meta:
        model = encargo
        fields = ['fecha_retiro', 'cantidad']
        widgets = {'fecha_retiro': forms.DateInput(attrs={'type': 'date'})}

    def __init__(self, *args, producto=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.producto = producto
        for campo in self.fields.values():
            campo.widget.attrs['class'] = 'form-control'

    def clean_fecha_retiro(self):
        fecha = self.cleaned_data['fecha_retiro']
        validar_fecha_retiro(fecha)
        return fecha

    def clean_cantidad(self):
        cantidad = self.cleaned_data['cantidad']
        validar_cantidad(self.producto, cantidad)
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