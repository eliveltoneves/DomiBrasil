from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST
from .forms import Envio
from .models import Layout


def galeria(request):
    publicados = Layout.objects.defer("imagem").filter(estado="aprovado")
    eras = publicados.order_by("era").values_list("era", flat=True).distinct()
    era, objetivo = request.GET.get("era", ""), request.GET.get("objetivo", "")
    itens = publicados
    if era:
        itens = itens.filter(era=era)
    if objetivo:
        itens = itens.filter(objetivo=objetivo)
    return render(request, "galeria.html", {"itens": itens.order_by("-decidido_em", "-pk"), "eras": eras,
                  "objetivos": Layout.OBJETIVOS, "era": era, "objetivo": objetivo})


@login_required(login_url="login")
def enviar(request):
    form = Envio(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        layout = form.save(commit=False)
        layout.autor = request.user
        layout.imagem = form.cleaned_data["arquivo"]
        layout.save()
        return redirect("enviar_layout")
    meus = Layout.objects.filter(autor=request.user).defer("imagem").order_by("-pk")
    return render(request, "enviar_layout.html", {"form": form, "meus": meus})


@never_cache
def imagem(request, pk):
    acesso = Q(estado="aprovado")
    if request.user.is_authenticated:
        acesso |= Q(autor=request.user)
        if request.user.has_perm("portal.moderar_layout"):
            acesso |= Q(estado="pendente")
    layout = get_object_or_404(Layout.objects.filter(acesso).only("imagem"), pk=pk)
    return HttpResponse(bytes(layout.imagem), content_type="image/jpeg")


@permission_required("portal.moderar_layout", raise_exception=True)
def moderar(request):
    fila = Layout.objects.filter(estado="pendente").exclude(autor=request.user).defer("imagem").order_by("pk")
    return render(request, "moderar_layout.html", {"itens": fila})


@require_POST
@permission_required("portal.moderar_layout", raise_exception=True)
def decidir(request, pk):
    acao = request.POST.get("acao")
    motivo = request.POST.get("motivo", "").strip()
    if acao not in ("aprovado", "devolvido") or len(motivo) > 400 or (acao == "devolvido" and not motivo):
        return HttpResponse("Para devolver, descreva o motivo em até 400 caracteres.", status=400)
    fila = Layout.objects.filter(pk=pk, estado="pendente").exclude(autor=request.user)
    if not fila.update(estado=acao, motivo=motivo, moderador=request.user, decidido_em=timezone.now()):
        return HttpResponse("Layout indisponível para esta decisão.", status=409)
    return redirect("moderar_layout")

