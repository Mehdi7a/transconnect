from rest_framework import status

from myproject.api_test_base import TransConnectAPITestCase

URL = "/api/entreprises/"


class EntrepriseReadOnlyTests(TransConnectAPITestCase):

    def test_anonyme_401(self):
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_tout_utilisateur_authentifie_peut_lire(self):
        for utilisateur in (self.chargeur_a, self.transporteur_a, self.admin_a):
            self.se_connecter(utilisateur)
            response = self.client.get(URL)
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertEqual(len(self.elements(response)), 4)

    def test_detail_200_sans_exposer_le_gerant(self):
        self.se_connecter(self.chargeur_a)
        response = self.client.get(f"{URL}{self.entreprise_transporteur_a.pk}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotIn("gerant", response.data)

    def test_ecriture_non_exposee_405(self):
        self.se_connecter(self.admin_a)   # même un admin : lecture seule
        detail = f"{URL}{self.entreprise_chargeur_a.pk}/"
        self.assertEqual(
            self.client.post(URL, {"raison_sociale": "X"}, format="json").status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertEqual(
            self.client.patch(detail, {"raison_sociale": "X"}, format="json").status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertEqual(
            self.client.delete(detail).status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
