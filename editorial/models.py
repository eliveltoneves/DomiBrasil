from django.conf import settings
from django.db import models


class Guia(models.Model):
    titulo = models.CharField("título", max_length=160)
    era = models.CharField("era", max_length=80)
    texto = models.TextField("texto do guia")
    fonte = models.URLField("referência (URL HTTP ou HTTPS)")
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="guias")
    revisor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT, related_name="revisoes")
    estado = models.CharField(max_length=12, choices=[("rascunho", "Rascunho"), ("revisao", "Em revisão"), ("publicado", "Publicado")], default="rascunho")
    publicado_em = models.DateTimeField(null=True)

    ficha = models.ForeignKey("wiki.Ficha", verbose_name="ficha relacionada", blank=True, null=True, on_delete=models.PROTECT)
