from django import forms

from .models import Reserva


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