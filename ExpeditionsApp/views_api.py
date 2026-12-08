from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from myproject.permissions import (
    IsChargeur, IsOwnerEntrepriseOrAdmin, get_entreprise_or_403,
)
from OffresApp.serializers import OffreSerializer
from .models import Expedition
from .serializers import ExpeditionSerializer


class ExpeditionViewSet(viewsets.ModelViewSet):
    queryset = Expedition.objects.all()
    serializer_class = ExpeditionSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsChargeur()]
        if self.action in ('update', 'partial_update', 'destroy', 'offres'):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(entreprise=get_entreprise_or_403(self.request.user))

    @action(detail=True, methods=['get'])
    def offres(self, request, pk=None):
        """Offres reçues : chargeur propriétaire de l'expédition ou admin."""
        expedition = self.get_object()   # déclenche has_object_permission
        offres = expedition.offres.select_related(
            'expedition', 'entreprise', 'vehicule').order_by('-created_at')
        serializer = OffreSerializer(
            offres, many=True, context=self.get_serializer_context())
        return Response(serializer.data)
