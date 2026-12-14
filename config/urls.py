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
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from catalogo.api import EncargoViewSet, LineaViewSet, ProductoViewSet

router = DefaultRouter()
router.register('lineas', LineaViewSet)
router.register('productos', ProductoViewSet, basename='producto')
router.register('encargos', EncargoViewSet, basename='encargo')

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
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtener'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_renovar'),
]

if settings.DEBUG:
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve, {
            'document_root': settings.MEDIA_ROOT,
        }),
    ]