from rest_framework import status

from myproject.api_test_base import TransConnectAPITestCase, creer_utilisateur
from .models import Expedition

URL = "/api/expeditions/"


class ExpeditionSecurityTests(TransConnectAPITestCase):
    """Matrice 401 / 403 de l'étape A5 (cas 1 à 10), plus cas limites."""

    def payload(self, **extra):
        data = {
            "ville_depart": "Sousse",
            "ville_arrivee": "Tunis",
            "poids_kg": "100.00",
            "date_souhaitee": "2026-11-25",
            "description": "Expédition de test",
        }
        data.update(extra)
        return data

    def detail(self, expedition):
        return f"{URL}{expedition.pk}/"

    # --- Matrice A5 ---------------------------------------------------------
    def test_01_anonyme_get_401(self):
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_02_token_invalide_401(self):
        self.client.credentials(HTTP_AUTHORIZATION="Token abc")
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_03_chargeur_get_200(self):
        self.se_connecter(self.chargeur_a)
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_200_OK)

    def test_04_transporteur_post_403(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.post(URL, self.payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_05_chargeur_post_201_entreprise_deduite_de_l_utilisateur(self):
        self.se_connecter(self.chargeur_a)
        # Tentative de publier au nom de l'entreprise B : le corps est ignoré.
        response = self.client.post(
            URL, self.payload(entreprise=self.entreprise_chargeur_b.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        creee = Expedition.objects.get(pk=response.data["id"])
        self.assertEqual(creee.entreprise, self.entreprise_chargeur_a)

    def test_06_chargeur_patch_expedition_d_un_autre_403(self):
        self.se_connecter(self.chargeur_a)
        response = self.client.patch(
            self.detail(self.expedition_b), {"description": "piratée"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.expedition_b.refresh_from_db()
        self.assertEqual(self.expedition_b.description, "Expédition de test")

    def test_07_chargeur_patch_sa_propre_expedition_200(self):
        self.se_connecter(self.chargeur_a)
        response = self.client.patch(
            self.detail(self.expedition_a), {"description": "modifiée"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.expedition_a.refresh_from_db()
        self.assertEqual(self.expedition_a.description, "modifiée")

    def test_08_chargeur_delete_sa_propre_expedition_204(self):
        self.se_connecter(self.chargeur_a)
        response = self.client.delete(self.detail(self.expedition_a))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Expedition.objects.filter(pk=self.expedition_a.pk).exists())

    def test_09_admin_delete_expedition_d_un_chargeur_204(self):
        self.se_connecter(self.admin_a)
        response = self.client.delete(self.detail(self.expedition_b))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Expedition.objects.filter(pk=self.expedition_b.pk).exists())

    def test_10_transporteur_delete_403(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.delete(self.detail(self.expedition_a))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Expedition.objects.filter(pk=self.expedition_a.pk).exists())

    # --- Cas limites --------------------------------------------------------
    def test_chargeur_sans_entreprise_post_403_et_non_500(self):
        orphelin = creer_utilisateur("chargeur_orphelin", "chargeur")
        self.se_connecter(orphelin)
        response = self.client.post(URL, self.payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_reference_non_modifiable_par_le_client(self):
        self.se_connecter(self.chargeur_a)
        response = self.client.post(
            URL, self.payload(reference="EXP-1999-00001"), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotEqual(response.data["reference"], "EXP-1999-00001")

    def test_plusieurs_creations_successives_references_distinctes(self):
        self.se_connecter(self.chargeur_a)
        references = set()
        for _ in range(3):
            response = self.client.post(URL, self.payload(), format="json")
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            references.add(response.data["reference"])
        self.assertEqual(len(references), 3)
