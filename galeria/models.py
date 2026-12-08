from django.conf import settings
from django.db import models


class Layout(models.Model):
    OBJETIVOS = [("defesa", "Defesa"), ("guerra", "Guerra"), ("recursos", "Proteção de recursos")]
    titulo = models.CharField("título", max_length=100)
    era = models.CharField(max_length=80)
    objetivo = models.CharField(max_length=12, choices=OBJETIVOS)
    descricao = models.CharField("descrição da imagem", max_length=500)
    imagem = models.BinaryField()
    autorizado = models.BooleanField()
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="layouts")
    estado = models.CharField(max_length=12, default="pendente", choices=[
        ("pendente", "Em análise"), ("aprovado", "Publicado"), ("devolvido", "Devolvido")])
    moderador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, related_name="decisoes_layout")
    motivo = models.CharField(max_length=400, blank=True)
    decidido_em = models.DateTimeField(null=True)

