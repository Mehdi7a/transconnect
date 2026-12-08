from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    """
    Les modèles appellent full_clean() dans save() : une règle métier violée
    lève une ValidationError Django, que DRF ne traduit pas (réponse 500).
    On la convertit ici en 400 avec le détail des erreurs.
    """
    if isinstance(exc, DjangoValidationError):
        detail = exc.message_dict if hasattr(exc, "error_dict") else exc.messages
        return Response(detail, status=400)
    return exception_handler(exc, context)
