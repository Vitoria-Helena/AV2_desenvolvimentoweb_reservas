"""Regras de negócio das reservas.

Toda criação, edição ou mudança de status de uma reserva deve passar por aqui.
"""
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Reserva, TipoQuarto

STATUS_QUE_OCUPAM = [Reserva.Status.CONFIRMADA, Reserva.Status.CHECKIN]

# Para cada status, as mudanças permitidas
TRANSICOES = {
    Reserva.Status.CONFIRMADA: {Reserva.Status.CHECKIN, Reserva.Status.CANCELADA, Reserva.Status.NO_SHOW},
    Reserva.Status.CHECKIN: {Reserva.Status.CHECKOUT},
    Reserva.Status.CHECKOUT: set(),
    Reserva.Status.CANCELADA: set(),
    Reserva.Status.NO_SHOW: set(),
}




def tem_disponibilidade(tipo_quarto, entrada, saida, excluir_id=None):
    """Verifica, noite a noite, se há quarto livre do tipo no período [entrada, saida)."""
    reservas = Reserva.objects.filter(
        tipo_quarto=tipo_quarto,
        status__in=STATUS_QUE_OCUPAM,
        data_entrada__lt=saida,
        data_saida__gt=entrada,
    )
    if excluir_id:
        reservas = reservas.exclude(pk=excluir_id)
    periodos = list(reservas.values_list("data_entrada", "data_saida"))

    noite = entrada
    while noite < saida:
        ocupados = sum(1 for e, s in periodos if e <= noite < s)
        if ocupados >= tipo_quarto.quantidade_quartos:
            return False
        noite += timedelta(days=1)
    return True


def acoes_permitidas(reserva):
    """Status para os quais a reserva pode ir (usado para decidir quais botões mostrar)."""
    return TRANSICOES[reserva.status]




def validar_reserva(tipo_quarto, num_hospedes, entrada, saida, excluir_id=None):
    erros = {}

    if saida <= entrada:
        erros["data_saida"] = "A data de saída deve ser posterior à data de entrada."

    if excluir_id is None and entrada < timezone.localdate():
        erros["data_entrada"] = "Não é possível criar reserva com entrada no passado."

    if num_hospedes > tipo_quarto.capacidade:
        erros["num_hospedes"] = f"Este tipo de quarto comporta no máximo {tipo_quarto.capacidade} hóspedes."

    if "data_saida" not in erros and not tem_disponibilidade(tipo_quarto, entrada, saida, excluir_id):
        erros["tipo_quarto"] = "Não há quartos deste tipo disponíveis no período."

    if erros:
        raise ValidationError(erros)




@transaction.atomic
def criar_reserva(hospede, tipo_quarto, num_hospedes, data_entrada, data_saida,
                  valor_diaria=None, observacoes=""):
    # Trava o tipo de quarto até o fim da operação, para que duas reservas
    # simultâneas não peguem o último quarto ao mesmo tempo (PostgreSQL/MySQL).
    tipo_quarto = TipoQuarto.objects.select_for_update().get(pk=tipo_quarto.pk)

    validar_reserva(tipo_quarto, num_hospedes, data_entrada, data_saida)

    if valor_diaria is None:
        valor_diaria = tipo_quarto.diaria_base  # diária "congelada" no momento da reserva

    return Reserva.objects.create(
        hospede=hospede,
        tipo_quarto=tipo_quarto,
        num_hospedes=num_hospedes,
        data_entrada=data_entrada,
        data_saida=data_saida,
        valor_diaria=valor_diaria,
        observacoes=observacoes,
    )


@transaction.atomic
def atualizar_reserva(reserva, **dados):
    if reserva.status != Reserva.Status.CONFIRMADA:
        raise ValidationError("Só é possível editar reservas confirmadas.")

    for campo, valor in dados.items():
        setattr(reserva, campo, valor)

    tipo_quarto = TipoQuarto.objects.select_for_update().get(pk=reserva.tipo_quarto_id)
    validar_reserva(tipo_quarto, reserva.num_hospedes, reserva.data_entrada,
                    reserva.data_saida, excluir_id=reserva.pk)

    if reserva.valor_diaria is None:
        reserva.valor_diaria = tipo_quarto.diaria_base
    reserva.save()
    return reserva


def mudar_status(reserva, novo_status):
    if novo_status not in TRANSICOES[reserva.status]:
        raise ValidationError(
            f"Não é possível passar de '{reserva.get_status_display()}' "
            f"para '{Reserva.Status(novo_status).label}'."
        )

    hoje = timezone.localdate()
    if novo_status == Reserva.Status.CHECKIN and not (reserva.data_entrada <= hoje < reserva.data_saida):
        raise ValidationError("O check-in só pode ser feito durante o período da reserva.")
    if novo_status == Reserva.Status.NO_SHOW and hoje <= reserva.data_entrada:
        raise ValidationError("O no-show só pode ser registrado depois do dia de entrada.")

    reserva.status = novo_status
    reserva.save(update_fields=["status"])
    return reserva