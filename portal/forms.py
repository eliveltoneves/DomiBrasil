from django import forms
from django.contrib.auth.forms import UserCreationForm


class CadastroForm(UserCreationForm):
    email = forms.EmailField(label="E-mail de recuperação")

    class Meta(UserCreationForm.Meta):
        fields = ("username", "email")

