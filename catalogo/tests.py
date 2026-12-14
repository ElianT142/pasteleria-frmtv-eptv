import datetime

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from catalogo.models import encargo, linea, producto


def crear_datos():
    lin = linea.objects.create(nombre='Tortas')
    disponible = producto.objects.create(
        nombre='Torta Tres Leches', linea=lin, precio=18990,
        cantidad=12, disponibilidad=True, stock_dia=3)
    agotado = producto.objects.create(
        nombre='Kuchen de Nuez', linea=lin, precio=9500,
        cantidad=8, disponibilidad=True, stock_dia=0)
    oculto = producto.objects.create(
        nombre='Torta Oculta', linea=lin, precio=15000,
        cantidad=10, disponibilidad=False, stock_dia=5)
    return disponible, agotado, oculto


class SitioTests(TestCase):
    def setUp(self):
        self.torta, self.agotado, self.oculto = crear_datos()
        self.ana = User.objects.create_user('ana', password='Inacap.2026', email='ana@correo.cl')
        self.beto = User.objects.create_user('beto', password='Inacap.2026', email='beto@correo.cl')
        self.manana = timezone.localdate() + datetime.timedelta(days=1)

    def test_registro_exige_correo_unico(self):
        datos = {'username': 'nueva', 'first_name': 'Nueva', 'email': 'ANA@correo.cl',
                 'password1': 'Inacap.2026', 'password2': 'Inacap.2026'}
        r = self.client.post(reverse('registro'), datos)
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username='nueva').exists())

    def test_registro_valida_contrasena(self):
        datos = {'username': 'nueva', 'first_name': 'Nueva', 'email': 'nueva@correo.cl',
                 'password1': '12345678', 'password2': '12345678'}
        self.client.post(reverse('registro'), datos)
        self.assertFalse(User.objects.filter(username='nueva').exists())

    def test_encargar_sin_sesion_lleva_al_login(self):
        url = reverse('encargar', args=[self.torta.id])
        r = self.client.get(url)
        self.assertRedirects(r, f"{reverse('login')}?next={url}")

    def test_encargo_queda_a_nombre_de_la_cuenta_y_descuenta_stock(self):
        self.client.login(username='ana', password='Inacap.2026')
        r = self.client.post(reverse('encargar', args=[self.torta.id]),
                             {'cantidad': 2, 'fecha_retiro': self.manana})
        enc = encargo.objects.get()
        self.assertEqual(enc.usuario, self.ana)
        self.assertRedirects(r, reverse('boleta', args=[enc.codigo]))
        self.torta.refresh_from_db()
        self.assertEqual(self.torta.stock_dia, 1)

    def test_no_permite_superar_el_stock(self):
        self.client.login(username='ana', password='Inacap.2026')
        r = self.client.post(reverse('encargar', args=[self.torta.id]),
                             {'cantidad': 4, 'fecha_retiro': self.manana})
        self.assertEqual(encargo.objects.count(), 0)
        self.assertContains(r, 'La cantidad debe estar entre 1 y 3.')

    def test_comprobante_ajeno_responde_404(self):
        enc = encargo.objects.create(usuario=self.ana, producto=self.torta,
                                     cantidad=1, fecha_retiro=self.manana)
        self.client.login(username='beto', password='Inacap.2026')
        r = self.client.get(reverse('boleta', args=[enc.codigo]))
        self.assertEqual(r.status_code, 404)

    def test_mis_encargos_muestra_solo_los_propios(self):
        encargo.objects.create(usuario=self.ana, producto=self.torta, cantidad=1, fecha_retiro=self.manana)
        otro = encargo.objects.create(usuario=self.beto, producto=self.torta, cantidad=1, fecha_retiro=self.manana)
        self.client.login(username='ana', password='Inacap.2026')
        r = self.client.get(reverse('mis_encargos'))
        self.assertNotContains(r, otro.codigo)


class ApiTests(APITestCase):
    def setUp(self):
        self.torta, self.agotado, self.oculto = crear_datos()
        self.ana = User.objects.create_user('ana', password='Inacap.2026', email='ana@correo.cl')
        self.beto = User.objects.create_user('beto', password='Inacap.2026', email='beto@correo.cl')
        self.staff = User.objects.create_user('cocina', password='Inacap.2026', is_staff=True)
        self.manana = str(timezone.localdate() + datetime.timedelta(days=1))

    def autenticar(self, usuario):
        token = self.client.post(
            '/api/token/', {'username': usuario, 'password': 'Inacap.2026'}).data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_catalogo_publico_solo_muestra_disponibles(self):
        r = self.client.get('/api/productos/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data), 2)
        self.assertEqual(self.client.get(f'/api/productos/{self.oculto.id}/').status_code, 404)

    def test_filtro_y_busqueda_combinados(self):
        r = self.client.get(f'/api/productos/?linea={self.torta.linea_id}&buscar=tres')
        self.assertEqual([p['nombre'] for p in r.data], ['Torta Tres Leches'])

    def test_api_publica_rechaza_escritura_sin_token(self):
        self.assertEqual(self.client.patch(f'/api/productos/{self.torta.id}/', {'precio': 1}).status_code, 401)

    def test_encargos_piden_token(self):
        self.assertEqual(self.client.get('/api/encargos/').status_code, 401)

    def test_encargo_queda_a_nombre_del_token_y_descuenta_stock(self):
        self.autenticar('ana')
        r = self.client.post('/api/encargos/', {
            'producto': self.torta.id, 'cantidad': 2,
            'fecha_retiro': self.manana, 'usuario': 'beto'})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data['usuario'], 'ana')
        self.torta.refresh_from_db()
        self.assertEqual(self.torta.stock_dia, 1)

    def test_encargo_invalido_responde_400(self):
        self.autenticar('ana')
        for datos in [
            {'producto': self.torta.id, 'cantidad': 4, 'fecha_retiro': self.manana},
            {'producto': self.agotado.id, 'cantidad': 1, 'fecha_retiro': self.manana},
            {'producto': self.torta.id, 'cantidad': 1, 'fecha_retiro': '2020-01-01'},
        ]:
            self.assertEqual(self.client.post('/api/encargos/', datos).status_code, 400)
        self.assertEqual(encargo.objects.count(), 0)

    def test_no_ve_encargos_ajenos(self):
        enc = encargo.objects.create(usuario=self.beto, producto=self.torta,
                                     cantidad=1, fecha_retiro=self.manana)
        self.autenticar('ana')
        self.assertEqual(len(self.client.get('/api/encargos/').data), 0)
        self.assertEqual(self.client.get(f'/api/encargos/{enc.id}/').status_code, 404)

    def test_solo_staff_modifica_productos(self):
        self.autenticar('ana')
        r = self.client.patch(f'/api/productos/{self.torta.id}/', {'stock': 9})
        self.assertEqual(r.status_code, 403)
        self.autenticar('cocina')
        r = self.client.patch(f'/api/productos/{self.torta.id}/', {'stock': 9})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(self.client.get('/api/productos/').data), 3)

    def test_eliminar_responde_405(self):
        self.autenticar('cocina')
        self.assertEqual(self.client.delete(f'/api/productos/{self.torta.id}/').status_code, 405)
        self.assertEqual(self.client.delete('/api/lineas/1/').status_code, 405)