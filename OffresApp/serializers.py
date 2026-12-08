from rest_framework import serializers

from myproject.permissions import get_entreprise
from .models import Offre


class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offre
        fields = '__all__'
        # entreprise : déduite de l'utilisateur ; statut : l'acceptation n'est
        # pas exposée ici (un transporteur ne doit pas pouvoir s'auto-accepter).
        read_only_fields = ('entreprise', 'statut', 'date_proposition',
                            'created_at', 'updated_at')

    def _entreprise_de_l_offre(self):
        """Création : entreprise de l'utilisateur. Modification : celle de l'offre."""
        if self.instance is not None:
            return self.instance.entreprise
        return get_entreprise(self.context['request'].user)

    def validate_vehicule(self, vehicule):
        entreprise = self._entreprise_de_l_offre()
        if entreprise is None or vehicule.entreprise_id != entreprise.pk:
            raise serializers.ValidationError(
                "Ce véhicule n'appartient pas à votre entreprise.")
        return vehicule

    def validate_expedition(self, expedition):
        if self.instance is not None and expedition != self.instance.expedition:
            raise serializers.ValidationError(
                "L'expédition d'une offre ne peut pas être modifiée.")
        return expedition
