from django.contrib import admin
from .models import Hospede, TipoQuarto, Reserva

admin.site.register(Hospede)
admin.site.register(TipoQuarto)
admin.site.register(Reserva)