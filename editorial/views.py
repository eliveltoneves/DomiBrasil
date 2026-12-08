from django.contrib.auth.decorators import permission_required
from django.core.validators import URLValidator
from django.forms import ModelForm, URLField
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Guia


class FormGuia(ModelForm):
    fonte = URLField(label="Referência", validators=[URLValidator(schemes=["https", "http"])])

    class Meta:
        model = Guia
        fields = ("titulo", "era", "texto", "fonte", "ficha")


def publicados():
    return Guia.objects.filter(estado="publicado").select_related("autor", "ficha").order_by("-publicado_em", "-pk")


def inicio(request):
    return render(request, "inicio.html", {"destaque": publicados().first()})


def blog(request):
    guias = publicados()
    era = request.GET.get("era", "").strip()
    eras = guias.order_by("era").values_list("era", flat=True).distinct()
    return render(request, "blog.html", {"guias": guias.filter(era=era) if era else guias, "eras": eras, "era": era})


def detalhe(request, pk):
    return render(request, "guia.html", {"guia": get_object_or_404(publicados(), pk=pk)})


@permission_required("portal.propor_conteudo", raise_exception=True)
def escrever(request, pk=None):
    rascunhos = Guia.objects.filter(autor=request.user, estado="rascunho")
    guia = get_object_or_404(rascunhos, pk=pk) if pk else None
    form = FormGuia(request.POST if request.method == "POST" else None, instance=guia)
    if request.method == "POST" and form.is_valid():
        valores = form.cleaned_data.copy()
        valores["estado"] = "revisao" if request.POST.get("acao") == "enviar" else "rascunho"
        if guia:
            if not rascunhos.filter(pk=pk).update(**valores):
                return HttpResponse("Este guia já saiu do rascunho.", status=409)
        else:
            Guia.objects.create(autor=request.user, **valores)
        return redirect("escrever")
    return render(request, "escrever.html", {"form": form, "rascunhos": rascunhos.order_by("titulo")})


@permission_required("portal.revisar_conteudo", raise_exception=True)
def revisar(request):
    fila = Guia.objects.filter(estado="revisao").exclude(autor=request.user).select_related("autor")
    return render(request, "revisar.html", {"fila": fila.order_by("pk")})


@require_POST
@permission_required("portal.revisar_conteudo", raise_exception=True)
def decidir(request, pk):
    aprovar = request.POST.get("acao") == "publicar"
    if not aprovar and request.POST.get("acao") != "devolver":
        return HttpResponse("Ação inválida.", status=400)
    fila = Guia.objects.filter(pk=pk, estado="revisao").exclude(autor=request.user)
    if not fila.update(estado="publicado" if aprovar else "rascunho", revisor=request.user,
                       publicado_em=timezone.now() if aprovar else None):
        return HttpResponse("Guia indisponível para revisão.", status=409)
    return redirect("revisar")


