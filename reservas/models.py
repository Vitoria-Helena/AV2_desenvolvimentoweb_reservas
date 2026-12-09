from django.db import models


class Hospede(models.Model):
    nome = models.CharField(max_length=100)
    cpf = models.CharField(max_length=14, unique=True)
    email = models.EmailField(blank=True)
    telefone = models.CharField(max_length=20)

    class Meta:
        verbose_name = "hóspede"
        ordering = ["nome"]

    def __str__(self):
        return f"{self.nome} ({self.cpf})"


class TipoQuarto(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    capacidade = models.PositiveSmallIntegerField()
    diaria_base = models.DecimalField(max_digits=10, decimal_places=2)
    quantidade_quartos = models.PositiveSmallIntegerField()

    class Meta:
        verbose_name = "tipo de quarto"
        verbose_name_plural = "tipos de quarto"

    def __str__(self):
        return self.nome


class Reserva(models.Model):
    class Status(models.TextChoices):
        CONFIRMADA = "confirmada", "Confirmada"
        CHECKIN = "checkin", "Check-in realizado"
        CHECKOUT = "checkout", "Check-out realizado"
        CANCELADA = "cancelada", "Cancelada"
        NO_SHOW = "no_show", "No-show"

    hospede = models.ForeignKey(Hospede, on_delete=models.PROTECT, related_name="reservas")
    tipo_quarto = models.ForeignKey(TipoQuarto, on_delete=models.PROTECT, related_name="reservas")
    num_hospedes = models.PositiveSmallIntegerField(default=1)
    data_entrada = models.DateField()
    data_saida = models.DateField()
    valor_diaria = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True,
        help_text="Deixe em branco para usar a diária base do tipo de quarto",
    )
    observacoes = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.CONFIRMADA)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data_entrada"]

    def __str__(self):
        return f"Reserva #{self.pk} - {self.hospede.nome} ({self.data_entrada:%d/%m/%Y})"

    @property
    def noites(self):
        return (self.data_saida - self.data_entrada).days

    @property
    def valor_total(self):
        return self.noites * self.valor_diaria