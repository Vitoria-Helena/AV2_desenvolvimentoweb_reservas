from django.shortcuts import render

from .models import Reserva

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
