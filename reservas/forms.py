from django import forms
from django.core.exceptions import ValidationError

from .models import Reserva
from .services import validar_reserva


class ReservaForm(forms.ModelForm):
    """Só recebe e confere o formato dos dados; as regras ficam em services.py."""

    class Meta:
        model = Reserva
        fields = ["hospede", "tipo_quarto", "num_hospedes", "data_entrada",
                  "data_saida", "valor_diaria", "observacoes"]
        widgets = {
            "data_entrada": forms.DateInput(attrs={"type": "date"}),
            "data_saida": forms.DateInput(attrs={"type": "date"}),
        }

    def clean(self):
        dados = super().clean()

        tipo_quarto = dados.get("tipo_quarto")
        num_hospedes = dados.get("num_hospedes")
        data_entrada = dados.get("data_entrada")
        data_saida = dados.get("data_saida")

        if tipo_quarto and num_hospedes and data_entrada and data_saida:
            try:
                validar_reserva(tipo_quarto, num_hospedes, data_entrada, data_saida)
            except ValidationError as erro:
                raise erro

        return dados