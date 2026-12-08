from django.urls import path
from . import views, correcoes
from .comparador import comparar

urlpatterns = [
    path("comparar/", comparar, name="comparar_wiki"),
    path("propor/<int:pk>/", correcoes.propor, name="propor_wiki"),
    path("revisar/", correcoes.fila, name="fila_wiki"),
    path("revisar/<int:pk>/", correcoes.decidir, name="decidir_wiki"),
    path("", views.catalogo, name="wiki"),
    path("<slug:slug>/<str:patch>/<int:nivel>/", views.detalhe, name="ficha"),
]


