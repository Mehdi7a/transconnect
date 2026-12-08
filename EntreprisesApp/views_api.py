from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Entreprise
from .serializers import EntrepriseSerializer


class EntrepriseViewSet(viewsets.ReadOnlyModelViewSet):
    """Entreprise : lecture seule pour tout utilisateur authentifié."""
    queryset = Entreprise.objects.all().order_by('id')
    serializer_class = EntrepriseSerializer
    permission_classes = [IsAuthenticated]
