from django.urls import path
from . import views

urlpatterns = [
    path("", views.blog, name="blog"),
    path("escrever/", views.escrever, name="escrever"),
    path("rascunho/<int:pk>/", views.escrever, name="editar"),
    path("revisar/", views.revisar, name="revisar"),
    path("revisar/<int:pk>/", views.decidir, name="decidir"),
    path("<int:pk>/", views.detalhe, name="guia"),
]

