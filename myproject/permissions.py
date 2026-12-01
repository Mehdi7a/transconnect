from rest_framework import permissions

ADMIN_ROLES = ("admin", "administrateur")


def is_admin(user):
    return bool(user and user.is_authenticated and user.role in ADMIN_ROLES)


def get_entreprise(user):
    """Entreprise de l'utilisateur, ou None (ex. admin sans entreprise)."""
    return getattr(user, "entreprise", None)


class IsChargeur(permissions.BasePermission):
    message = "Réservé aux chargeurs."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.role == "chargeur")


class IsTransporteur(permissions.BasePermission):
    message = "Réservé aux transporteurs."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.role == "transporteur")


class IsOwnerEntrepriseOrAdmin(permissions.BasePermission):
    """
    Accès à un objet réservé à l'entreprise propriétaire ou à un admin.
    Le nom du champ propriétaire se règle avec `owner_field` sur la vue
    (par défaut 'entreprise', 'transporteur' pour Offre).
    """
    message = "Vous n'êtes pas propriétaire de cette ressource."

    def has_object_permission(self, request, view, obj):
        if is_admin(request.user):
            return True
        owner_field = getattr(view, "owner_field", "entreprise")
        owner = getattr(obj, owner_field, None)
        entreprise = get_entreprise(request.user)
        return entreprise is not None and owner == entreprise