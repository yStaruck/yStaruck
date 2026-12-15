# Como atualizar o perfil

O README mostra imagens SVG animadas, geradas por `tools/build_profile.py` (estilo "B · terminal-pro"). Não edite os SVGs de `assets/` à mão: mude o gerador e gere de novo.

## Passo a passo

1. **Uma vez só**: `py -m pip install fonttools brotli` (o brotli é necessário para embutir as fontes em woff2).
2. **Edite os textos** no dicionário `T` de `tools/build_profile.py` (`'pt'` e `'en'`, sempre os dois) e na lista `CARDS` (título, ícone, cor, link, chips). Cargos, pílulas (`pills_m` é a versão curta do celular), rótulos, impacto, trajetória e stack ficam em `T`.
3. **Gere**: na raiz do repositório, `py tools/build_profile.py`. Se uma descrição passar de 2 linhas, o script para e diz qual; encurte o texto.
4. **Confira** abrindo `tools/preview.html` no navegador (a partir da pasta do repo): sem nada no endereço, mostra o desktop (830 px); com `#358` no fim do endereço, mostra o celular.
5. **O README.md também é gerado** (português + seção English com o mesmo layout). Não edite à mão: o alt text e os links vêm de `T` e `CARDS`.
6. **Publique**: branch `perfil/<assunto>` → commit → PR → merge. O GitHub pode levar alguns minutos para trocar as imagens em cache.

## Como o celular funciona

O Safari do iPhone **ignora media query dentro de um SVG em `<img>`**: ele usa o tamanho original da imagem e encolhe o desenho. Por isso, o header, os rótulos, o impacto e os botões têm uma segunda versão em `assets/m/` (e `assets/en/m/`), desenhada em 390 de largura com letras no tamanho real. O README escolhe a versão pela largura da página com `<picture><source media="(max-width: 600px)" …>`. Nunca aumente texto com `transform: scale` dentro do SVG, porque o WebKit borra. Os cartões, a trajetória e a stack já nascem com 390 de largura e servem aos dois tamanhos.

Teste sempre no Playwright **WebKit** com `deviceScaleFactor: 3` (390 e 430) e no Chromium (360 e 1280).

Fontes: Inter e JetBrains Mono (licença OFL) em `tools/fonts/`, embutidas só com os caracteres usados.
