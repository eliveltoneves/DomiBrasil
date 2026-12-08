from django.core.management import call_command
from django.test import TestCase
from .models import Ficha, Valor


class WikiTests(TestCase):
    def test_lote_repetido(self):
        for _ in range(2):
            call_command("carregar_wiki")
        self.assertEqual(Ficha.objects.count(), 2)
        self.assertEqual(Valor.objects.count(), 2)
        self.assertEqual(Valor.objects.get(ficha__slug="quartel").quantidade, 15700)

    def test_navegacao(self):
        self.assertContains(self.client.get("/"), 'href="/wiki/"')
        lista = self.client.get("/wiki/", {"tipo": "tropa", "patch": "12.0", "era": "Era da Automação"})
        self.assertContains(lista, "Infantaria pesada")
        self.assertNotContains(lista, "Quartel")
        self.assertContains(self.client.get("/wiki/", {"patch": "inexistente"}), "Nenhuma ficha")
        ficha = self.client.get("/wiki/infantaria-pesada/12.0/17/")
        self.assertContains(ficha, "2.780 PV")
        self.assertContains(ficha, "Heavy_Infantry")
        self.assertContains(ficha, "Confiança média")
        self.assertEqual(self.client.get("/wiki/quartel/12.0/99/").status_code, 404)


class HistoricoTests(TestCase):
    def test_fluxo_de_correcao_e_conflito(self):
        from django.contrib.auth.models import Group, User
        from .models import Correcao

        autor = User.objects.create_user("autor_wiki")
        autor.groups.set(Group.objects.filter(name__in=["Editor", "Revisor"]))
        revisora = User.objects.create_user("revisora_wiki")
        revisora.groups.add(Group.objects.get(name="Revisor"))
        valor = Valor.objects.get(ficha__slug="quartel")
        ficha = "/wiki/quartel/12.0/15/"
        propor = f"/wiki/propor/{valor.pk}/"
        # Valores sintéticos existem somente no banco efêmero deste teste.
        dados = {"base": 0, "quantidade": "123", "motivo": "Dado sintético A", "fonte": "https://example.org/a"}
        self.assertEqual(self.client.post(propor, dados).status_code, 403)
        self.client.force_login(autor)
        self.assertContains(self.client.post(propor, dados), "enviada")
        self.client.post(propor, {**dados, "quantidade": "456", "motivo": "Dado sintético B"})
        primeira, concorrente = Correcao.objects.order_by("pk")
        publicar = f"/wiki/revisar/{primeira.pk}/"
        self.assertEqual(self.client.post(publicar, {"acao": "publicar"}).status_code, 403)
        self.assertNotContains(self.client.get(ficha), "Dado sintético A")
        self.client.force_login(revisora)
        self.assertContains(self.client.get("/wiki/revisar/"), "Dado sintético A")
        self.assertEqual(self.client.post(publicar, {"acao": "publicar"}).status_code, 302)
        self.assertEqual(self.client.post(f"/wiki/revisar/{concorrente.pk}/", {"acao": "publicar"}).status_code, 409)
        self.assertEqual(self.client.post(f"/wiki/revisar/{concorrente.pk}/", {"acao": "descartar"}).status_code, 302)
        self.client.force_login(autor)
        self.assertEqual(self.client.post(propor, dados).status_code, 409)
        self.client.logout()
        pagina = self.client.get(ficha)
        for trecho in ["123 PV", "15.700 PV", "autor_wiki", "revisora_wiki", "Dado sintético A"]:
            self.assertContains(pagina, trecho)
        self.assertNotContains(pagina, "Dado sintético B")


class ComparadorTests(TestCase):
    def test_valor_vigente_e_unidades(self):
        from django.contrib.auth.models import User
        from django.utils import timezone
        from .models import Correcao

        valor = Valor.objects.get(ficha__slug="quartel")
        tropa = Ficha.objects.get(slug="infantaria-pesada")
        autor = User.objects.create_user("autor_teste")
        Correcao.objects.create(valor=valor, autor=autor, quantidade=0, base=0,
                                publicada_em=timezone.now(), motivo="Teste", fonte="https://example.org/revisao")
        Correcao.objects.create(valor=valor, autor=autor, quantidade=99, base=1,
                                motivo="Pendente", fonte="https://example.org/pendente")
        Valor.objects.create(ficha=tropa, atributo="Teste", quantidade=1, unidade="s",
                             fonte="https://example.org/teste", conferencia="https://example.org/b", confianca="Média")
        resposta = self.client.get("/wiki/comparar/", {"primeira": valor.ficha_id, "segunda": tropa.pk})
        self.assertContains(resposta, "0 PV")
        self.assertContains(resposta, "2.780 PV")
        self.assertContains(resposta, "Sem dado")
        self.assertContains(resposta, "https://example.org/revisao")
        self.assertNotContains(resposta, "https://example.org/pendente")
        self.assertContains(self.client.get("/wiki/comparar/", {"primeira": tropa.pk, "segunda": tropa.pk}),
                            "Escolha duas fichas diferentes")
