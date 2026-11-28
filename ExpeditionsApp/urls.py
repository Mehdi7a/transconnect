from django.urls import path
from .views import (
    ListeViewExpeditions, ExpeditionDetailView,
    ExpeditionCreateView, ExpeditionUpdateView, ExpeditionDeleteView,
)

app_name = 'expeditions'

urlpatterns = [
    path('', ListeViewExpeditions.as_view(), name='liste'),
    path('ajouter/', ExpeditionCreateView.as_view(), name='ajouter'),
    path('<str:reference>/modifier/', ExpeditionUpdateView.as_view(), name='update'),
    path('<str:reference>/supprimer/', ExpeditionDeleteView.as_view(), name='delete'),
    path('<str:reference>/', ExpeditionDetailView.as_view(), name='details_expedition'),
]
