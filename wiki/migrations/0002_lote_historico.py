from django.db import migrations
from wiki.lote_12_0 import carregar


def importar(apps, schema_editor):
    carregar(apps.get_model("wiki", "Ficha"), apps.get_model("wiki", "Valor"),
             schema_editor.connection.alias)


class Migration(migrations.Migration):
    dependencies = [("wiki", "0001_initial")]
    operations = [migrations.RunPython(importar, migrations.RunPython.noop)]
