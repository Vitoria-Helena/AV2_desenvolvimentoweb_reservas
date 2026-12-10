from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("reservas/", views.listar_reservas, name="listar_reservas"),
    path("reservas/nova/", views.nova_reserva, name="nova_reserva"),
]