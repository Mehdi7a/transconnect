from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from myproject.permissions import (
    IsOwnerEntrepriseOrAdmin, IsTransporteur, get_entreprise_or_403,
)
from .models import Vehicule
from .serializers import VehiculeSerializer


class VehiculeViewSet(viewsets.ModelViewSet):
    queryset = Vehicule.objects.all()
    serializer_class = VehiculeSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsTransporteur()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(entreprise=get_entreprise_or_403(self.request.user))
