from django.db import migrations


def criar_papeis(apps, schema_editor):
    db = schema_editor.connection.alias
    tipos = apps.get_model("contenttypes", "ContentType").objects.using(db)
    tipo, _ = tipos.get_or_create(app_label="portal", model="fluxoeditorial")
    permissoes = apps.get_model("auth", "Permission").objects.using(db)
    grupos = apps.get_model("auth", "Group").objects.using(db)
    for grupo, codigo, nome in (
        ("Editor", "propor_conteudo", "Pode propor conteúdo editorial"),
        ("Revisor", "revisar_conteudo", "Pode revisar conteúdo editorial"),
        ("Moderador", "moderar_layout", "Pode moderar layouts"),
    ):
        permissao, _ = permissoes.get_or_create(content_type=tipo, codename=codigo, defaults={"name": nome})
        papel, _ = grupos.get_or_create(name=grupo)
        papel.permissions.add(permissao)


class Migration(migrations.Migration):
    dependencies = [("portal", "0001_initial"), ("auth", "0012_alter_user_first_name_max_length")]
    operations = [migrations.RunPython(criar_papeis, migrations.RunPython.noop)]

