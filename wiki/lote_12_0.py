"""Lote histórico imutável. Novas versões do jogo entram em outro lote."""
from django.db import transaction

FONTE = "https://dominations.fandom.com/wiki/Update:October_17_2023"
REGISTROS = (
    ("quartel", "Quartel", "construcao", 15, 15700, "Barracks"),
    ("infantaria-pesada", "Infantaria pesada · Captain’s Infantry", "tropa", 17, 2780, "Heavy_Infantry"),
)


def carregar(Ficha, Valor, banco="default"):
    with transaction.atomic(using=banco):
        for slug, nome, tipo, nivel, pontos, pagina in REGISTROS:
            ficha, _ = Ficha.objects.using(banco).get_or_create(
                slug=slug, patch="12.0", nivel=nivel,
                defaults={"nome": nome, "tipo": tipo, "era": "Era da Automação"})
            Valor.objects.using(banco).get_or_create(
                ficha=ficha, atributo="Pontos de vida",
                defaults={"quantidade": pontos, "unidade": "PV", "fonte": FONTE,
                          "conferencia": "https://dominations.fandom.com/wiki/" + pagina,
                          "confianca": "Média"})

