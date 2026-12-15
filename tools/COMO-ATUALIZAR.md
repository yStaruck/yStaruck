# Como atualizar o perfil

O README mostra imagens SVG animadas, geradas por `tools/build_profile.py` (estilo "B · terminal-pro"). Não edite os SVGs de `assets/` à mão: mude o gerador e gere de novo.

## Passo a passo

1. **Uma vez só**: `py -m pip install fonttools brotli` (o brotli é necessário para embutir as fontes em woff2).
2. **Edite os textos** no fim de `tools/build_profile.py`, no bloco `if __name__ == '__main__':`:
   - cartões de projeto: `card('card-x.svg', 'Título', 'ícone', ('status', COR, pulsando), 'descrição', [chips], 'link ↗', ordem)`; status `OK` (verde), `DEV` (amarelo) ou `OFF` (cinza);
   - números do impacto: função `stats()`; trajetória: `journey()`; stack: `stack()`; cargos que se digitam no topo e pílulas: `header()`;
   - cada item tem também um **texto curto** (usado no celular). Mantenha os dois.
3. **Gere**: na raiz do repositório, `py tools/build_profile.py`. Se uma descrição passar de 2 linhas, o script para e diz qual; encurte o texto.
4. **Confira** abrindo `tools/preview.html` no navegador (a partir da pasta do repo): sem nada no endereço, mostra o desktop (830 px); com `#358` no fim do endereço, mostra o celular.
5. **Cartão novo ou removido**: ajuste também o `README.md` (a tag `<img>` com `width="49%"`, o link e o `alt`, que é o que leitores de tela e buscadores leem).
6. **Publique**: branch `claude/<assunto>` → commit → PR → merge. O GitHub pode levar alguns minutos para trocar as imagens em cache.

## Como o celular funciona

Cada SVG tem dois desenhos: `.full` (desktop) e `.mini` (celular). Uma media query **dentro do SVG** troca um pelo outro conforme a largura em que a imagem aparece: cartões, trajetória e stack abaixo de 320 px; cabeçalho, impacto e rótulos abaixo de 560 px. Assim o README continua igual e o celular ganha letras grandes (título + status, sem descrição e chips).

Fontes: Inter e JetBrains Mono (licença OFL) em `tools/fonts/`, embutidas só com os caracteres usados.
