from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from myproject.permissions import (
    IsOwnerEntrepriseOrAdmin, IsTransporteur, get_entreprise,
    get_entreprise_or_403, is_admin,
)
from .models import Offre
from .serializers import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    queryset = Offre.objects.all()
    serializer_class = OffreSerializer
    owner_field = 'entreprise'   # lu par IsOwnerEntrepriseOrAdmin

    def get_queryset(self):
        user = self.request.user
        queryset = Offre.objects.select_related(
            'expedition', 'entreprise', 'vehicule').order_by('-created_at')
        if is_admin(user):
            return queryset
        entreprise = get_entreprise(user)
        if entreprise is None:
            return queryset.none()
        if user.role == 'transporteur':
            return queryset.filter(entreprise=entreprise)
        if user.role == 'chargeur':
            return queryset.filter(expedition__entreprise=entreprise)
        return queryset.none()

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsTransporteur()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(entreprise=get_entreprise_or_403(self.request.user))
