from django import forms
from django.db.models import Prefetch
from django.shortcuts import render

from .models import Correcao, Ficha, Valor


class Selecao(forms.Form):
    primeira = forms.ModelChoiceField(queryset=Ficha.objects.all(), label="Primeira ficha")
    segunda = forms.ModelChoiceField(queryset=Ficha.objects.all(), label="Segunda ficha")

    def clean(self):
        dados = super().clean()
        if dados.get("primeira") and dados["primeira"] == dados.get("segunda"):
            raise forms.ValidationError("Escolha duas fichas diferentes.")
        return dados


def comparar(request):
    form = Selecao(request.GET or None)
    linhas = []
    fichas = []
    if form.is_valid():
        fichas = [form.cleaned_data["primeira"], form.cleaned_data["segunda"]]
        publicadas = Correcao.objects.filter(publicada_em__isnull=False).order_by("-base")
        valores = Valor.objects.filter(ficha__in=fichas).prefetch_related(
            Prefetch("correcoes", queryset=publicadas, to_attr="publicadas"))
        por_atributo = {}
        for valor in valores:
            vigente = valor.publicadas[0] if valor.publicadas else valor
            chave = (valor.atributo, valor.unidade)
            por_atributo.setdefault(chave, {})[valor.ficha_id] = vigente
        for (atributo, unidade), por_ficha in sorted(por_atributo.items()):
            linhas.append((atributo, unidade, [por_ficha.get(f.pk) for f in fichas]))
    return render(request, "comparador.html", {"form": form, "fichas": fichas, "linhas": linhas})

