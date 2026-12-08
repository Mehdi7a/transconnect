import base64
from datetime import timedelta

from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken

from .api_test_base import PASSWORD, TransConnectAPITestCase

URL = "/api/expeditions/"
CREDENTIALS = {"username": "chargeur_a", "password": PASSWORD}


class AuthentificationAPITests(TransConnectAPITestCase):

    def jwt(self):
        response = self.client.post("/api/auth/jwt/", CREDENTIALS, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return response.data

    # --- Basic --------------------------------------------------------------
    def test_basic_valide_200(self):
        brut = base64.b64encode(f"chargeur_a:{PASSWORD}".encode()).decode()
        self.client.credentials(HTTP_AUTHORIZATION=f"Basic {brut}")
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_200_OK)

    def test_basic_mauvais_mot_de_passe_401(self):
        brut = base64.b64encode(b"chargeur_a:mauvais").decode()
        self.client.credentials(HTTP_AUTHORIZATION=f"Basic {brut}")
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_401_UNAUTHORIZED)

    # --- Token DRF ----------------------------------------------------------
    def test_token_drf_obtenu_puis_utilisable(self):
        response = self.client.post("/api/auth/token/", CREDENTIALS, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {response.data['token']}")
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_200_OK)

    def test_token_drf_mauvais_mot_de_passe_400(self):
        response = self.client.post(
            "/api/auth/token/",
            {"username": "chargeur_a", "password": "mauvais"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # --- JWT ----------------------------------------------------------------
    def test_jwt_renvoie_une_paire_de_jetons(self):
        paire = self.jwt()
        self.assertIn("access", paire)
        self.assertIn("refresh", paire)

    def test_jwt_mauvais_mot_de_passe_401(self):
        response = self.client.post(
            "/api/auth/jwt/",
            {"username": "chargeur_a", "password": "mauvais"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_jwt_bearer_200(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.jwt()['access']}")
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_200_OK)

    def test_jwt_contient_user_id_et_aucun_secret(self):
        payload = AccessToken(self.jwt()["access"]).payload
        self.assertEqual(payload["user_id"], self.chargeur_a.pk)
        self.assertEqual(payload["token_type"], "access")
        self.assertIn("exp", payload)
        self.assertNotIn("password", payload)

    def test_jwt_falsifie_401(self):
        entete, contenu, signature = self.jwt()["access"].split(".")
        premier = "A" if signature[0] != "A" else "B"
        falsifie = ".".join([entete, contenu, premier + signature[1:]])
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {falsifie}")
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_jwt_expire_401(self):
        jeton = AccessToken.for_user(self.chargeur_a)
        jeton.set_exp(lifetime=-timedelta(seconds=1))
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jeton}")
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_jwt_refresh_donne_un_nouvel_access_utilisable(self):
        refresh = self.jwt()["refresh"]
        response = self.client.post(
            "/api/auth/jwt/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_200_OK)

    def test_jwt_refresh_ne_sert_pas_a_appeler_l_api(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.jwt()['refresh']}")
        self.assertEqual(self.client.get(URL).status_code, status.HTTP_401_UNAUTHORIZED)
