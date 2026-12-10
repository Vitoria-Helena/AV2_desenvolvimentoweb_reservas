from django.shortcuts import render, redirect
from django.core.exceptions import ValidationError

from .models import Reserva
from .forms import ReservaForm
from .services import criar_reserva

def home(request):
    contexto = {
        "total_reservas": Reserva.objects.count(),
        "confirmadas": Reserva.objects.filter(status=Reserva.Status.CONFIRMADA).count(),
        "checkins": Reserva.objects.filter(status=Reserva.Status.CHECKIN).count(),
        "checkouts": Reserva.objects.filter(status=Reserva.Status.CHECKOUT).count(),
        "canceladas": Reserva.objects.filter(status=Reserva.Status.CANCELADA).count(),
        "no_shows": Reserva.objects.filter(status=Reserva.Status.NO_SHOW).count(),
    }

    return render(request, "reservas/home.html", contexto)

def listar_reservas(request):
    reservas = Reserva.objects.select_related("hospede", "tipo_quarto").all()
    contexto = {
        "reservas": reservas,
    }

    return render(request, "reservas/lista.html", contexto)

def nova_reserva(request):
    form = ReservaForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            dados = form.cleaned_data

            try:
                criar_reserva(
                    hospede = dados["hospede"],
                    tipo_quarto = dados["tipo_quarto"],
                    num_hospedes = dados["num_hospedes"],
                    data_entrada = dados["data_entrada"],
                    data_saida = dados["data_saida"],
                    valor_diaria = dados["valor_diaria"],
                    observacoes = dados["observacoes"],
                )
                return redirect("listar_reservas")

            except ValidationError as erro:
                form.add_error(None, erro)

    contexto = {
        "form": form,
        "titulo": "Nova Reserva",
    }

    return render(request, "reservas/form.html", contexto)
