from rest_framework import serializers
from .models import Entreprise


class EntrepriseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Entreprise
        # 'gerant' n'est pas exposé (donnée personnelle de l'utilisateur)
        fields = ('id', 'raison_sociale', 'matricule_fiscale', 'type_entreprise',
                  'adresse', 'created_at', 'updated_at')
        read_only_fields = fields
