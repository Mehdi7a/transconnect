from rest_framework import status

from myproject.api_test_base import TransConnectAPITestCase, creer_utilisateur
from .models import Vehicule

URL = "/api/vehicules/"


class VehiculeSecurityTests(TransConnectAPITestCase):

    def payload(self, **extra):
        data = {"immatriculation": "TUN-9999", "type_vehicule": "fourgon",
                "capacite_kg": 1000}
        data.update(extra)
        return data

    def detail(self, vehicule):
        return f"{URL}{vehicule.pk}/"

    # --- Lecture ------------------------------------------------------------
    def test_anonyme_401(self):
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_tout_utilisateur_authentifie_peut_lire(self):
        for utilisateur in (self.chargeur_a, self.transporteur_b, self.admin_a):
            self.se_connecter(utilisateur)
            response = self.client.get(URL)
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertEqual(len(self.elements(response)), 2)

    # --- Création -----------------------------------------------------------
    def test_chargeur_post_403(self):
        self.se_connecter(self.chargeur_a)
        response = self.client.post(URL, self.payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_transporteur_post_201_entreprise_deduite_de_l_utilisateur(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.post(
            URL, self.payload(entreprise=self.entreprise_transporteur_b.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        cree = Vehicule.objects.get(pk=response.data["id"])
        self.assertEqual(cree.entreprise, self.entreprise_transporteur_a)

    def test_transporteur_sans_entreprise_post_403_et_non_500(self):
        self.se_connecter(creer_utilisateur("transporteur_orphelin", "transporteur"))
        response = self.client.post(URL, self.payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_immatriculation_en_double_400(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.post(
            URL, self.payload(immatriculation=self.vehicule_a.immatriculation),
            format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_capacite_nulle_400(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.post(URL, self.payload(capacite_kg=0), format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # --- Modification / suppression ----------------------------------------
    def test_proprietaire_patch_200(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.patch(
            self.detail(self.vehicule_a), {"capacite_kg": 1200}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.vehicule_a.refresh_from_db()
        self.assertEqual(self.vehicule_a.capacite_kg, 1200)

    def test_autre_transporteur_patch_403(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.patch(
            self.detail(self.vehicule_b), {"capacite_kg": 1}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_changement_d_entreprise_via_patch_ignore(self):
        self.se_connecter(self.transporteur_a)
        self.client.patch(
            self.detail(self.vehicule_a),
            {"entreprise": self.entreprise_transporteur_b.pk}, format="json")
        self.vehicule_a.refresh_from_db()
        self.assertEqual(self.vehicule_a.entreprise, self.entreprise_transporteur_a)

    def test_chargeur_delete_403(self):
        self.se_connecter(self.chargeur_a)
        response = self.client.delete(self.detail(self.vehicule_a))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Vehicule.objects.filter(pk=self.vehicule_a.pk).exists())

    def test_proprietaire_delete_204(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.delete(self.detail(self.vehicule_a))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_admin_delete_204(self):
        self.se_connecter(self.admin_a)
        response = self.client.delete(self.detail(self.vehicule_b))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
