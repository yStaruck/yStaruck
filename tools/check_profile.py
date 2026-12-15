"""Confere o perfil gerado sem executar o gerador nem baixar fontes."""
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1]
assets = root / "assets"


class Profile(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = set()

    def handle_starttag(self, tag, attrs):
        if tag not in ("img", "source"):
            return
        fields = dict(attrs)
        if tag == "img" and not (fields.get("alt") or "").strip():
            raise ValueError("Imagem sem texto alternativo")
        name = fields["src" if tag == "img" else "srcset"]
        path = (root / name).resolve()
        if not path.is_relative_to(assets) or path.suffix != ".svg" or not path.is_file():
            raise ValueError("Referência local inválida")
        self.refs.add(path)


profile = Profile()
profile.feed((root / "README.md").read_text(encoding="utf8"))
profile.close()
for folder in ("", "m", "en", "en/m"):
    if assets / folder / "header.svg" not in profile.refs:
        raise ValueError("Cabeçalho ausente em assets/" + folder)
for file in assets.rglob("*.svg"):
    if ElementTree.parse(file).getroot().tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("Raiz SVG inválida")
print(len(profile.refs), "referências distintas verificadas")
