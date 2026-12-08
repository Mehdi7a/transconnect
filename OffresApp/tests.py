from rest_framework import status

from myproject.api_test_base import (
    TransConnectAPITestCase, creer_expedition, creer_utilisateur,
)
from .models import Offre

URL = "/api/offres/"


class OffreSecurityTests(TransConnectAPITestCase):

    def payload(self, **extra):
        # Par défaut : transporteur_a propose sur l'expédition de chargeur_b
        data = {"expedition": self.expedition_b.pk, "vehicule": self.vehicule_a.pk,
                "prix": "450.00", "delai_jours": 3}
        data.update(extra)
        return data

    def detail(self, offre):
        return f"{URL}{offre.pk}/"

    def ids(self, response):
        return {offre["id"] for offre in self.elements(response)}

    # --- Authentification ---------------------------------------------------
    def test_anonyme_401(self):
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_401_UNAUTHORIZED)

    # --- Lecture : chacun ne voit que ce que la matrice autorise ------------
    def test_transporteur_voit_uniquement_ses_offres(self):
        self.se_connecter(self.transporteur_a)
        self.assertEqual(self.ids(self.client.get(URL)), {self.offre_a.pk})

    def test_autre_transporteur_voit_uniquement_ses_offres(self):
        self.se_connecter(self.transporteur_b)
        self.assertEqual(
            self.ids(self.client.get(URL)), {self.offre_b.pk, self.offre_c.pk})

    def test_chargeur_voit_les_offres_recues_sur_ses_expeditions(self):
        self.se_connecter(self.chargeur_a)
        self.assertEqual(
            self.ids(self.client.get(URL)), {self.offre_a.pk, self.offre_b.pk})
        self.se_connecter(self.chargeur_b)
        self.assertEqual(self.ids(self.client.get(URL)), {self.offre_c.pk})

    def test_admin_voit_tout(self):
        self.se_connecter(self.admin_a)
        self.assertEqual(
            self.ids(self.client.get(URL)),
            {self.offre_a.pk, self.offre_b.pk, self.offre_c.pk})

    def test_offre_d_un_concurrent_introuvable_404(self):
        self.se_connecter(self.transporteur_a)
        self.assertEqual(
            self.client.get(self.detail(self.offre_b)).status_code,
            status.HTTP_404_NOT_FOUND)

    def test_chargeur_sans_lien_avec_l_expedition_ne_voit_pas_l_offre(self):
        self.se_connecter(self.chargeur_b)
        self.assertEqual(
            self.client.get(self.detail(self.offre_a)).status_code,
            status.HTTP_404_NOT_FOUND)

    def test_utilisateur_sans_entreprise_ne_voit_rien(self):
        self.se_connecter(creer_utilisateur("transporteur_orphelin", "transporteur"))
        self.assertEqual(self.ids(self.client.get(URL)), set())

    # --- Création -----------------------------------------------------------
    def test_chargeur_post_403(self):
        self.se_connecter(self.chargeur_a)
        response = self.client.post(URL, self.payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_transporteur_post_201_champs_sensibles_deduits_du_serveur(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.post(
            URL,
            self.payload(entreprise=self.entreprise_transporteur_b.pk, statut="acceptee"),
            format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        creee = Offre.objects.get(pk=response.data["id"])
        self.assertEqual(creee.entreprise, self.entreprise_transporteur_a)
        self.assertEqual(creee.statut, "proposee")
        self.expedition_b.refresh_from_db()
        self.assertEqual(self.expedition_b.statut, "publiee")   # pas de cascade

    def test_vehicule_d_un_autre_transporteur_400(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.post(
            URL, self.payload(vehicule=self.vehicule_b.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("vehicule", response.data)

    def test_vehicule_incompatible_avec_le_poids_400_et_non_500(self):
        lourde = creer_expedition(self.entreprise_chargeur_b, poids_kg="2000")
        self.se_connecter(self.transporteur_a)
        response = self.client.post(
            URL, self.payload(expedition=lourde.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_offre_proposee_en_double_400(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.post(
            URL, self.payload(expedition=self.expedition_a.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_expedition_deja_attribuee_400(self):
        self.expedition_b.statut = "attribuee"
        self.expedition_b.save()
        self.se_connecter(self.transporteur_a)
        response = self.client.post(URL, self.payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # --- Modification / suppression ----------------------------------------
    def test_proprietaire_patch_prix_200(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.patch(
            self.detail(self.offre_a), {"prix": "420.00"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.offre_a.refresh_from_db()
        self.assertEqual(str(self.offre_a.prix), "420.00")

    def test_transporteur_ne_peut_pas_s_auto_accepter_son_offre(self):
        self.se_connecter(self.transporteur_a)
        self.client.patch(
            self.detail(self.offre_a), {"statut": "acceptee"}, format="json")
        self.offre_a.refresh_from_db()
        self.expedition_a.refresh_from_db()
        self.assertEqual(self.offre_a.statut, "proposee")
        self.assertEqual(self.expedition_a.statut, "publiee")

    def test_patch_vehicule_d_un_autre_transporteur_400(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.patch(
            self.detail(self.offre_a), {"vehicule": self.vehicule_b.pk}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_offre_d_un_concurrent_404(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.patch(
            self.detail(self.offre_b), {"prix": "1.00"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_chargeur_patch_ou_delete_offre_recue_403(self):
        self.se_connecter(self.chargeur_a)   # voit l'offre, n'en est pas propriétaire
        patch = self.client.patch(
            self.detail(self.offre_a), {"prix": "1.00"}, format="json")
        delete = self.client.delete(self.detail(self.offre_a))
        self.assertEqual(patch.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(delete.status_code, status.HTTP_403_FORBIDDEN)

    def test_proprietaire_delete_204(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.delete(self.detail(self.offre_a))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_admin_patch_et_delete_204_200(self):
        self.se_connecter(self.admin_a)
        patch = self.client.patch(
            self.detail(self.offre_c), {"prix": "399.00"}, format="json")
        delete = self.client.delete(self.detail(self.offre_c))
        self.assertEqual(patch.status_code, status.HTTP_200_OK)
        self.assertEqual(delete.status_code, status.HTTP_204_NO_CONTENT)


class ExpeditionOffresActionTests(TransConnectAPITestCase):
    """/api/expeditions/{id}/offres/ : ne doit pas révéler les prix des concurrents."""

    def url(self, expedition):
        return f"/api/expeditions/{expedition.pk}/offres/"

    def test_anonyme_401(self):
        self.assertEqual(
            self.client.get(self.url(self.expedition_a)).status_code,
            status.HTTP_401_UNAUTHORIZED)

    def test_chargeur_proprietaire_200_avec_toutes_les_offres(self):
        self.se_connecter(self.chargeur_a)
        response = self.client.get(self.url(self.expedition_a))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            {o["id"] for o in response.data}, {self.offre_a.pk, self.offre_b.pk})

    def test_autre_chargeur_403(self):
        self.se_connecter(self.chargeur_b)
        response = self.client.get(self.url(self.expedition_a))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_transporteur_403(self):
        self.se_connecter(self.transporteur_a)
        response = self.client.get(self.url(self.expedition_a))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_200(self):
        self.se_connecter(self.admin_a)
        response = self.client.get(self.url(self.expedition_a))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
