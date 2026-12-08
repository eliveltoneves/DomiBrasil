from django.core.management.base import BaseCommand
from wiki.lote_12_0 import carregar
from wiki.models import Ficha, Valor


class Command(BaseCommand):
    help = "Carrega o lote histórico revisado do patch 12.0."

    def handle(self, *args, **options):
        carregar(Ficha, Valor)
        self.stdout.write("Carga do patch 12.0 concluída.")

