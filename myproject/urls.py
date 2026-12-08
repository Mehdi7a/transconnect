"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from EntreprisesApp.views import RegistrationView
from EntreprisesApp.views_api import EntrepriseViewSet
from ExpeditionsApp.views_api import ExpeditionViewSet
from OffresApp.views_api import OffreViewSet
from VehiculesApp.views_api import VehiculeViewSet
from .views import home, homeWithName

# API REST (DRF)
router = DefaultRouter()
router.register(r"expeditions", ExpeditionViewSet, basename="expedition")
router.register(r"vehicules", VehiculeViewSet, basename="vehicule")
router.register(r"offres", OffreViewSet, basename="offre")
router.register(r"entreprises", EntrepriseViewSet, basename="entreprise")

urlpatterns = [
    path("", home, name="home"),
    path("comptes/register/", RegistrationView.as_view(), name="register"),
    path("comptes/", include("django.contrib.auth.urls")),
    path("home/<str:nom>/", homeWithName, name="home_with_name"),
    path("admin/", admin.site.urls),
    path("expeditions/", include("ExpeditionsApp.urls")),
    path("vehicules/", include("VehiculesApp.urls")),
    path("offres/", include("OffresApp.urls")),
    path("entreprises/", include("EntreprisesApp.urls")),

    # Authentification de l'API (avant le router)
    path("api-auth/", include("rest_framework.urls")),
    path("api/auth/token/", obtain_auth_token),
    path("api/auth/jwt/", TokenObtainPairView.as_view()),
    path("api/auth/jwt/refresh/", TokenRefreshView.as_view()),

    # API REST
    path("api/", include(router.urls)),
]