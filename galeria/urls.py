from django.urls import path
from . import views

urlpatterns = [
    path("", views.galeria, name="galeria"),
    path("enviar/", views.enviar, name="enviar_layout"),
    path("moderar/", views.moderar, name="moderar_layout"),
    path("moderar/<int:pk>/", views.decidir, name="decidir_layout"),
    path("imagem/<int:pk>/", views.imagem, name="imagem_layout"),
]

