from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied


class TypeEntrepriseRequisMixin(LoginRequiredMixin, UserPassesTestMixin):
    type_requis = None
    message_refus = "Accès refusé."

    def test_func(self):
        entreprise = getattr(self.request.user, "entreprise", None)
        return entreprise is not None and entreprise.type_entreprise == self.type_requis

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            entreprise = getattr(self.request.user, "entreprise", None)
            if entreprise is None:
                raise PermissionDenied("Votre compte n'est lié à aucune entreprise.")
            raise PermissionDenied(self.message_refus)
        return super().handle_no_permission()


class ChargeurRequisMixin(TypeEntrepriseRequisMixin):
    type_requis = "chargeur"
    message_refus = "Réservé aux entreprises de type chargeur."


class TransporteurRequisMixin(TypeEntrepriseRequisMixin):
    type_requis = "transporteur"
    message_refus = "Réservé aux entreprises de type transporteur."