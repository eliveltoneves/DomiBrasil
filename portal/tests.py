from django.contrib.auth import get_user_model
from django.test import TestCase


class ContaTests(TestCase):
    def test_ciclo_de_conta(self):
        senha = "Muralha-Teste-093!"
        dados = {"username": "jogador", "email": "jogador@example.org", "password1": senha, "password2": senha}
        self.assertRedirects(self.client.post("/cadastro/", dados), "/entrar/")
        self.assertEqual(self.client.post("/cadastro/", dados).status_code, 200)
        self.assertEqual(get_user_model().objects.count(), 1)
        self.assertRedirects(self.client.post("/entrar/", {"username": "jogador", "password": senha}), "/conta/")
        self.assertContains(self.client.get("/conta/"), "jogador")
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        self.client.post("/sair/")
        self.assertEqual(self.client.get("/conta/").status_code, 302)



    def test_recuperacao(self):
        import re
        from django.core import mail
        from urllib.parse import urlsplit

        usuario = get_user_model().objects.create_user("maria", "maria@example.org", "Antiga-923!")
        resposta = self.client.post("/recuperar/", {"email": "ausente@example.org"})
        self.assertRedirects(resposta, "/recuperar/enviado/")
        self.assertEqual(len(mail.outbox), 0)
        self.assertRedirects(self.client.post("/recuperar/", {"email": usuario.email}), resposta.url)
        link = urlsplit(re.search(r"https?://\S+", mail.outbox[0].body).group()).path
        destino = self.client.get(link).url
        self.assertContains(self.client.get(destino), "Definir nova senha")
        senha = "Nova-Senha-8432!"
        self.assertRedirects(self.client.post(destino, {"new_password1": senha, "new_password2": senha}),
                             "/senha/atualizada/")
        self.assertContains(self.client.get(link), "Link indisponível")
        self.assertTrue(self.client.login(username="maria", password=senha))
        self.assertFalse(self.client.login(username="maria", password="Antiga-923!"))

    def test_separacao_dos_papeis(self):
        from django.contrib.auth.models import Group

        papeis = {"Editor": "propor_conteudo", "Revisor": "revisar_conteudo", "Moderador": "moderar_layout"}
        for nome, codigo in papeis.items():
            with self.subTest(nome=nome):
                usuario = get_user_model().objects.create_user(nome)
                usuario.groups.add(Group.objects.get(name=nome))
                self.assertEqual(usuario.get_all_permissions(), {"portal." + codigo})
                self.client.force_login(usuario)
                self.assertEqual(self.client.get("/admin/auth/group/").status_code, 302)


class SaudeTests(TestCase):
    def test_prontidao(self):
        from unittest.mock import patch
        from django.db import OperationalError
        self.assertEqual(self.client.get("/saude/").status_code, 200)
        with patch("portal.saude.connection.cursor", side_effect=OperationalError("detalhe interno")):
            resposta = self.client.get("/saude/")
            self.assertEqual(resposta.status_code, 503)
            self.assertEqual(resposta.json(), {"banco": "indisponivel"})
