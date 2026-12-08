"""
Base commune des tests de l'API : les 5 comptes du sujet et leurs données.

Le mot de passe est généré aléatoirement à chaque exécution : rien n'est écrit
en dur dans le dépôt.
"""
import secrets
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace

from django.test import override_settings
from rest_framework.test import APITestCase

from EntreprisesApp.models import Entreprise, Utilisateur
from ExpeditionsApp.models import Expedition
from OffresApp.models import Offre
from VehiculesApp.models import Vehicule

PASSWORD = secrets.token_urlsafe(16)
ADRESSE = "12 avenue de la République, Tunis"   # le modèle exige 20 caractères min.


def creer_utilisateur(username, role):
    return Utilisateur.objects.create_user(
        username=username,
        email=f"{username}@gmail.com",   # email_validate n'accepte que gmail.com
        password=PASSWORD,
        role=role,
        telephone="12345678",
    )


def creer_entreprise(raison_sociale, matricule, type_entreprise, gerant):
    return Entreprise.objects.create(
        raison_sociale=raison_sociale,
        matricule_fiscale=matricule,
        type_entreprise=type_entreprise,
        adresse=ADRESSE,
        gerant=gerant,
    )


def creer_expedition(entreprise, poids_kg="100"):
    return Expedition.objects.create(
        ville_depart="Sousse",
        ville_arrivee="Tunis",
        date_souhaitee=date.today() + timedelta(days=7),
        poids_kg=Decimal(poids_kg),
        description="Expédition de test",
        entreprise=entreprise,
    )


def creer_vehicule(entreprise, immatriculation, capacite_kg=1000):
    return Vehicule.objects.create(
        immatriculation=immatriculation,
        type_vehicule="fourgon",
        capacite_kg=capacite_kg,
        entreprise=entreprise,
    )


def creer_offre(expedition, entreprise, vehicule, prix="500"):
    return Offre.objects.create(
        expedition=expedition, entreprise=entreprise, vehicule=vehicule,
        prix=Decimal(prix), delai_jours=2,
    )


def creer_jeu_de_donnees():
    d = SimpleNamespace()

    # Comptes (cf. tableau de l'étape 1 du sujet)
    d.chargeur_a = creer_utilisateur("chargeur_a", "chargeur")
    d.chargeur_b = creer_utilisateur("chargeur_b", "chargeur")
    d.transporteur_a = creer_utilisateur("transporteur_a", "transporteur")
    d.transporteur_b = creer_utilisateur("transporteur_b", "transporteur")
    d.admin_a = creer_utilisateur("admin_a", "admin")

    # Entreprises
    d.entreprise_chargeur_a = creer_entreprise(
        "Chargeur A", "1000001ABM000", "chargeur", d.chargeur_a)
    d.entreprise_chargeur_b = creer_entreprise(
        "Chargeur B", "1000002ABM000", "chargeur", d.chargeur_b)
    d.entreprise_transporteur_a = creer_entreprise(
        "Transporteur A", "1000003ABM000", "transporteur", d.transporteur_a)
    d.entreprise_transporteur_b = creer_entreprise(
        "Transporteur B", "1000004ABM000", "transporteur", d.transporteur_b)

    # Expéditions, véhicules, offres
    d.expedition_a = creer_expedition(d.entreprise_chargeur_a)
    d.expedition_b = creer_expedition(d.entreprise_chargeur_b)
    d.vehicule_a = creer_vehicule(d.entreprise_transporteur_a, "TUN-0001")
    d.vehicule_b = creer_vehicule(d.entreprise_transporteur_b, "TUN-0002")
    d.offre_a = creer_offre(d.expedition_a, d.entreprise_transporteur_a, d.vehicule_a)
    d.offre_b = creer_offre(d.expedition_a, d.entreprise_transporteur_b, d.vehicule_b)
    d.offre_c = creer_offre(d.expedition_b, d.entreprise_transporteur_b, d.vehicule_b)
    return d


@override_settings(
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],  # tests plus rapides
)
class TransConnectAPITestCase(APITestCase):
    """Chaque test démarre avec le jeu de données (attributs self.chargeur_a, ...)."""

    def setUp(self):
        super().setUp()
        for nom, valeur in vars(creer_jeu_de_donnees()).items():
            setattr(self, nom, valeur)

    def se_connecter(self, utilisateur):
        self.client.force_authenticate(user=utilisateur)

    @staticmethod
    def elements(response):
        """Liste des résultats, avec ou sans pagination."""
        data = response.data
        return data["results"] if isinstance(data, dict) and "results" in data else data
