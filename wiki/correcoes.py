from django import forms
from django.contrib.auth.decorators import permission_required
from django.core.validators import URLValidator
from django.db import IntegrityError
from django.db.models import Max
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Correcao, Valor


class PropostaForm(forms.ModelForm):
    fonte = forms.URLField(label="Fonte da correção", validators=[URLValidator(schemes=["https", "http"])])
    base = forms.IntegerField(min_value=0, widget=forms.HiddenInput)

    class Meta:
        model = Correcao
        fields = ("quantidade", "fonte", "motivo")
        labels = {"quantidade": "Valor corrigido", "motivo": "Justificativa e evidência para este patch"}


def ultima_base(valor):
    ultima = valor.correcoes.filter(publicada_em__isnull=False).aggregate(numero=Max("base"))["numero"]
    return 0 if ultima is None else ultima + 1


@permission_required("portal.propor_conteudo", raise_exception=True)
def propor(request, pk):
    valor = get_object_or_404(Valor.objects.select_related("ficha"), pk=pk)
    base = ultima_base(valor)
    form = PropostaForm(request.POST if request.method == "POST" else None, initial={"base": base})
    if request.method == "POST" and form.is_valid():
        if form.cleaned_data["base"] != base:
            return HttpResponse("A ficha mudou. Reabra a proposta para consultar a versão atual.", status=409)
        proposta = form.save(commit=False)
        proposta.valor, proposta.autor, proposta.base = valor, request.user, base
        proposta.save()
        return render(request, "proposta_enviada.html", {"ficha": valor.ficha})
    return render(request, "propor.html", {"valor": valor, "form": form})


@permission_required("portal.revisar_conteudo", raise_exception=True)
def fila(request):
    pendentes = Correcao.objects.filter(publicada_em__isnull=True, descartada=False).exclude(autor=request.user)
    return render(request, "fila_wiki.html", {"propostas": pendentes.select_related("autor", "valor__ficha").order_by("pk")})


@require_POST
@permission_required("portal.revisar_conteudo", raise_exception=True)
def decidir(request, pk):
    proposta = get_object_or_404(Correcao, pk=pk)
    if proposta.autor_id == request.user.pk:
        return HttpResponse("A revisão exige outra pessoa.", status=403)
    pendente = Correcao.objects.filter(pk=pk, publicada_em__isnull=True, descartada=False)
    acao = request.POST.get("acao")
    if acao == "descartar":
        alteradas = pendente.update(descartada=True, revisor=request.user)
    elif acao == "publicar":
        if proposta.base != ultima_base(proposta.valor):
            return HttpResponse("Outra correção desta versão já foi publicada.", status=409)
        try:
            alteradas = pendente.update(publicada_em=timezone.now(), revisor=request.user)
        except IntegrityError:
            return HttpResponse("Esta versão já recebeu outra correção.", status=409)
    else:
        return HttpResponse("Ação inválida.", status=400)
    if not alteradas:
        return HttpResponse("A proposta já foi decidida.", status=409)
    return redirect("fila_wiki")


