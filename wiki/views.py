from django.shortcuts import get_object_or_404, render
from django.db.models import Prefetch
from .models import Ficha, Correcao


def catalogo(request):
    fichas = Ficha.objects.all()
    filtros = []
    for campo, titulo in (("tipo", "Tipo"), ("era", "Era"), ("patch", "Patch")):
        selecionado = request.GET.get(campo, "")
        valores = Ficha.objects.order_by(campo).values_list(campo, flat=True).distinct()
        rotulos = dict(Ficha._meta.get_field("tipo").choices) if campo == "tipo" else {}
        filtros.append((campo, titulo, selecionado, [(v, rotulos.get(v, v)) for v in valores]))
        if selecionado:
            fichas = fichas.filter(**{campo: selecionado})
    return render(request, "wiki.html", {"fichas": fichas, "filtros": filtros})


def detalhe(request, slug, patch, nivel):
    ficha = get_object_or_404(Ficha, slug=slug, patch=patch, nivel=nivel)
    publicadas = Correcao.objects.filter(publicada_em__isnull=False).select_related("autor", "revisor").order_by("-base")
    valores = ficha.valores.prefetch_related(Prefetch("correcoes", queryset=publicadas, to_attr="historico"))
    return render(request, "ficha.html", {"ficha": ficha, "valores": valores})


