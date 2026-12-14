from django.contrib import admin
from django.urls import path
from django.urls import re_path
from catalogo import views
from django.conf import settings
from django.views.static import serve
from django.contrib.auth import views as auth_views
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from catalogo.api import LineaViewSet, ProductoViewSet

router = DefaultRouter()
router.register('lineas', LineaViewSet)
router.register('productos', ProductoViewSet, basename='producto')


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('registro/', views.registro, name='registro'),
    path('encargar/<int:id>/', views.encargar, name='encargar'),
    path('boleta/<str:codigo>/', views.boleta, name='boleta'),
    path('producto/<int:id>/', views.detalle, name='detalle'),
    path('mis-encargos/', views.mis_encargos, name='mis_encargos'),path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('api/', include(router.urls)),
]

if settings.DEBUG:
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve, {
            'document_root': settings.MEDIA_ROOT,
        }),
    ]