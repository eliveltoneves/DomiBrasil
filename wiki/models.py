from django.db import models


class Ficha(models.Model):
    slug = models.SlugField()
    nome = models.CharField(max_length=120)
    tipo = models.CharField(max_length=16, choices=[("tropa", "Tropa"), ("construcao", "Construção")])
    era = models.CharField(max_length=80)
    patch = models.CharField(max_length=32)
    nivel = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.nome} · patch {self.patch} · nível {self.nivel}"

    class Meta:
        constraints = [models.UniqueConstraint(fields=("slug", "patch", "nivel"), name="wiki_ficha_versao")]
        ordering = ("nome", "patch", "nivel")


class Valor(models.Model):
    ficha = models.ForeignKey(Ficha, related_name="valores", on_delete=models.CASCADE)
    atributo = models.CharField(max_length=80)
    quantidade = models.DecimalField(max_digits=15, decimal_places=3)
    unidade = models.CharField(max_length=32)
    fonte = models.URLField()
    conferencia = models.URLField()
    confianca = models.CharField(max_length=32)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("ficha", "atributo"), name="wiki_valor_unico")]



class Correcao(models.Model):
    valor = models.ForeignKey(Valor, related_name="correcoes", on_delete=models.PROTECT)
    base = models.PositiveIntegerField()
    quantidade = models.DecimalField(max_digits=15, decimal_places=3)
    fonte = models.URLField()
    motivo = models.TextField()
    autor = models.ForeignKey("auth.User", related_name="propostas_wiki", on_delete=models.PROTECT)
    revisor = models.ForeignKey("auth.User", related_name="revisoes_wiki", null=True, on_delete=models.PROTECT)
    publicada_em = models.DateTimeField(null=True)
    descartada = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("valor", "base"),
                       condition=models.Q(publicada_em__isnull=False), name="wiki_correcao_publicada_unica")]

