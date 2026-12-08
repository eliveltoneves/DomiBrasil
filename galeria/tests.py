from io import BytesIO
from django.contrib.auth.models import Group, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image, PngImagePlugin
from .models import Layout


class GaleriaTests(TestCase):
    def setUp(self):
        self.autor = User.objects.create_user("autor")
        self.mod = User.objects.create_user("moderador")
        self.mod.groups.add(Group.objects.get(name="Moderador"))
        self.dados = {"titulo": "Base sintética", "era": "Era de teste", "objetivo": "guerra",
                      "descricao": "Diagrama sintético de teste", "autorizado": "on"}

    def enviar(self):
        buf = BytesIO()
        meta = PngImagePlugin.PngInfo()
        meta.add_text("comentario", "metadado privado")
        Image.new("RGB", (64, 64)).save(buf, format="PNG", pnginfo=meta)
        self.client.force_login(self.autor)
        resposta = self.client.post("/layouts/enviar/", {**self.dados, "arquivo":
            SimpleUploadedFile("teste.png", buf.getvalue(), content_type="image/png")})
        self.assertEqual(resposta.status_code, 302)
        return Layout.objects.get()

    def test_publicacao(self):
        layout = self.enviar()
        imagem = f"/layouts/imagem/{layout.pk}/"
        decisao = f"/layouts/moderar/{layout.pk}/"
        self.assertEqual(self.client.post(decisao, {"acao": "aprovado"}).status_code, 403)
        self.client.logout()
        self.assertNotContains(self.client.get("/layouts/"), layout.titulo)
        self.assertEqual(self.client.get(imagem).status_code, 404)
        self.client.force_login(User.objects.create_user("outro"))
        self.assertEqual(self.client.get(imagem).status_code, 404)
        self.client.force_login(self.mod)
        self.assertContains(self.client.get("/layouts/moderar/"), layout.titulo)
        self.assertEqual(self.client.get(imagem).status_code, 200)
        self.assertEqual(self.client.post(decisao, {"acao": "aprovado"}).status_code, 302)
        self.assertEqual(self.client.post(decisao, {"acao": "aprovado"}).status_code, 409)
        self.client.logout()
        resposta = self.client.get(imagem)
        self.assertEqual(resposta["Content-Type"], "image/jpeg")
        self.assertEqual(Image.open(BytesIO(resposta.content)).format, "JPEG")
        self.assertNotIn(b"metadado privado", resposta.content)
        self.assertContains(self.client.get("/layouts/", {"objetivo": "guerra", "era": layout.era}), layout.titulo)
        self.assertNotContains(self.client.get("/layouts/", {"objetivo": "recursos"}), layout.titulo)

    def test_devolucao(self):
        layout = self.enviar()
        self.client.force_login(self.mod)
        url = f"/layouts/moderar/{layout.pk}/"
        self.assertEqual(self.client.post(url, {"acao": "devolvido"}).status_code, 400)
        self.assertEqual(self.client.post(url, {"acao": "devolvido", "motivo": "Imagem ilegível"}).status_code, 302)
        self.client.logout()
        self.assertEqual(self.client.get(f"/layouts/imagem/{layout.pk}/").status_code, 404)
        self.client.force_login(self.autor)
        self.assertContains(self.client.get("/layouts/enviar/"), "Imagem ilegível")

    def test_recusa_arquivo_invalido(self):
        self.client.force_login(self.autor)
        resposta = self.client.post("/layouts/enviar/", {**self.dados, "arquivo":
            SimpleUploadedFile("base.png", b"arquivo invalido", content_type="image/png")})
        self.assertContains(resposta, "Escolha uma imagem PNG ou JPEG válida")
        self.assertFalse(Layout.objects.exists())
