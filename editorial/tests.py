from django.contrib.auth.models import Group, User
from django.test import TestCase
from .models import Guia


class BlogTests(TestCase):
    def test_publicacao_por_revisor_independente(self):
        autor = User.objects.create_user("autor")
        autor.groups.set(Group.objects.filter(name__in=["Editor", "Revisor"]))
        revisora = User.objects.create_user("revisora")
        revisora.groups.add(Group.objects.get(name="Revisor"))
        dados = dict(titulo="Guia de teste", era="Era de teste", texto="Texto de teste", fonte="https://example.org/")
        self.assertEqual(self.client.post("/blog/escrever/", dados).status_code, 403)
        self.client.force_login(autor)
        self.client.post("/blog/escrever/", dados)
        guia = Guia.objects.get()
        detalhe = f"/blog/{guia.pk}/"
        decisao = f"/blog/revisar/{guia.pk}/"
        editar = f"/blog/rascunho/{guia.pk}/"
        self.assertEqual(self.client.get(detalhe).status_code, 404)
        self.assertNotContains(self.client.get("/blog/"), guia.titulo)
        self.client.post(editar, {**dados, "acao": "enviar"})
        self.assertEqual(self.client.post(decisao, {"acao": "publicar"}).status_code, 409)
        self.client.force_login(revisora)
        self.assertContains(self.client.get("/blog/revisar/"), guia.titulo)
        self.client.post(decisao, {"acao": "devolver"})
        self.client.force_login(autor)
        self.client.post(editar, {**dados, "acao": "enviar"})
        self.client.force_login(revisora)
        self.assertRedirects(self.client.post(decisao, {"acao": "publicar"}), "/blog/revisar/")
        self.client.logout()
        self.assertContains(self.client.get(detalhe), dados["fonte"])
        self.assertContains(self.client.get("/"), guia.titulo)
        self.assertContains(self.client.get("/blog/", {"era": guia.era}), guia.titulo)
        self.assertNotContains(self.client.get("/blog/", {"era": "Outra"}), guia.titulo)
