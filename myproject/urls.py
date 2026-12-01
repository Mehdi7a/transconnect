"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from EntreprisesApp.views import RegistrationView
from ExpeditionsApp.views_api import ExpeditionViewSet
from .views import home, homeWithName

# API REST (DRF)
router = DefaultRouter()
router.register(r"expeditions", ExpeditionViewSet, basename="expedition")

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
    path("api/", include(router.urls)),
]