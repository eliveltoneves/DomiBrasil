from django.db import models


class FluxoEditorial(models.Model):
    class Meta:
        managed = False
        default_permissions = ()
        permissions = (
            ("propor_conteudo", "Pode propor conteúdo editorial"),
            ("revisar_conteudo", "Pode revisar conteúdo editorial"),
            ("moderar_layout", "Pode moderar layouts"),
        )

