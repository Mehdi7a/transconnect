from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView, DeleteView
from EntreprisesApp.mixins import TransporteurRequisMixin
from .forms import VehiculeForm
from .models import Vehicule


class VehiculesDeMonEntrepriseMixin:
    def get_queryset(self):
        return Vehicule.objects.filter(entreprise=self.request.user.entreprise)


class VehiculeListView(TransporteurRequisMixin, ListView):
    model = Vehicule
    template_name = "vehicules/list.html"
    context_object_name = "vehicules"

    def get_queryset(self):
        return Vehicule.objects.filter(entreprise=self.request.user.entreprise)


class VehiculeCreateView(TransporteurRequisMixin, CreateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = "vehicules/form.html"
    success_url = reverse_lazy("vehicules:list")

    def form_valid(self, form):
        form.instance.entreprise = self.request.user.entreprise
        return super().form_valid(form)


class VehiculeUpdateView(TransporteurRequisMixin,
                         VehiculesDeMonEntrepriseMixin,
                         UpdateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = "vehicules/form.html"
    success_url = reverse_lazy("vehicules:list")


class VehiculeDeleteView(TransporteurRequisMixin,
                         VehiculesDeMonEntrepriseMixin,
                         DeleteView):
    model = Vehicule
    template_name = "vehicules/confirm_delete.html"
    context_object_name = "vehicule"
    success_url = reverse_lazy("vehicules:list")
