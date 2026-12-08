from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views
from django.contrib.auth.decorators import login_required
from portal.forms import CadastroForm
from portal.saude import prontidao
from django.shortcuts import redirect, render
from django.urls import include, path
from editorial.views import inicio
from django.views.generic import RedirectView, TemplateView


def cadastro(request):
    form = CadastroForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("login")
    return render(request, "cadastro.html", {"form": form})


urlpatterns = [
    path("saude/", prontidao, name="prontidao"),
    path("recuperar/", views.PasswordResetView.as_view(template_name="recuperar.html",
         email_template_name="email_senha.txt", subject_template_name="assunto_senha.txt"), name="password_reset"),
    path("recuperar/enviado/", views.PasswordResetDoneView.as_view(template_name="enviado.html"), name="password_reset_done"),
    path("senha/<uidb64>/<token>/", views.PasswordResetConfirmView.as_view(template_name="nova_senha.html"), name="password_reset_confirm"),
    path("senha/atualizada/", views.PasswordResetCompleteView.as_view(template_name="concluido.html"), name="password_reset_complete"),
    path("", inicio),
    path("blog/", include("editorial.urls")),
    path("wiki/", include("wiki.urls")),
    path("layouts/", include("galeria.urls")),
    path("admin/", admin.site.urls),
    path("cadastro/", cadastro, name="cadastro"),
    path("entrar/", views.LoginView.as_view(template_name="login.html"), name="login"),
    path("sair/", views.LogoutView.as_view(), name="logout"),
    path("conta/", login_required(TemplateView.as_view(template_name="conta.html"), login_url="login")),
]
for asset in ("style.css", "app.mjs", "tempo.mjs"):
    urlpatterns.append(path(asset, RedirectView.as_view(url=settings.STATIC_URL + asset)))






