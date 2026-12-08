from io import BytesIO
from django import forms
from PIL import Image, ImageOps, UnidentifiedImageError
from .models import Layout


class Envio(forms.ModelForm):
    arquivo = forms.FileField(label="Imagem PNG ou JPEG (até 5 MB e 12 megapixels)")
    autorizado = forms.BooleanField(label="Tenho autorização para publicar esta imagem.")

    class Meta:
        model = Layout
        fields = ("titulo", "era", "objetivo", "descricao", "arquivo", "autorizado")

    def clean_arquivo(self):
        arquivo = self.cleaned_data["arquivo"]
        if arquivo.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Escolha um arquivo de até 5 MB.")
        try:
            with Image.open(arquivo, formats=["PNG", "JPEG"]) as imagem:
                if imagem.width * imagem.height > 12_000_000 or getattr(imagem, "n_frames", 1) != 1:
                    raise forms.ValidationError("Use uma imagem estática de até 12 megapixels.")
                imagem.load()
                limpa = ImageOps.exif_transpose(imagem).convert("RGB")
                limpa.thumbnail((2048, 2048))
                limpa.info.clear()
                saida = BytesIO()
                limpa.save(saida, format="JPEG", quality=85)
                return saida.getvalue()
        except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError) as erro:
            raise forms.ValidationError("Escolha uma imagem PNG ou JPEG válida.") from erro

