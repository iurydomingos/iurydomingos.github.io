# Site pessoal e iuryxiv

O GitHub gera e publica o site a cada envio para `main`. Na primeira vez, em **Settings > Pages > Source**, escolha **GitHub Actions**.

- `site.json`: nome, vínculo, biografia e contatos. Campos vazios não aparecem. Para um link com texto, escreva `texto|https://endereço`. Para o CV, ponha o PDF em `files/cv.pdf` e escreva `CV (PDF)|files/cv.pdf` no campo CV.
- `publications.json`: artigos publicados e preprints do arXiv. Sem `journal`, o artigo aparece como preprint. Use `"status": "Forthcoming"` para um artigo ainda sem arXiv.
- `book.json`: destaque do livro na página inicial e em Publications. A capa é a imagem indicada em `image`.
- `pages.json`: abas Teaching, Invited Talks, Conferences, Arapiraca e Research projects. Cada item é `["título", "detalhe", "link opcional"]`.
- `papers/`: um diretório por artigo do iuryxiv.
- `site.json`, campo `show_archive`: `false` esconde a aba iuryxiv e suas páginas; `true` mostra de novo. Os ângulos das superfícies se ajustam sozinhos ao número de abas.
- `files/cv.pdf`: seu CV. Para trocar, substitua o arquivo.

Para mudar o nome do arquivo, altere `archive` em `site.json`. Faça isso antes de postar o primeiro artigo.
- `static/style.css`: a cor principal é `--accent`.

## Postar um artigo

```
python3 tools/xiv.py new artigo.pdf --title "Título" --subject "Differential geometry" --type Preprint --temporary --pages 12
```

O comando atribui o número, a data e o hash. Depois, complete `meta.json` (resumo, comentários, links, verificação). `true` é ✓, `false` é ✗ e `null` é "não informado". Os tipos são `Preprint`, `Note`, `"Lecture notes"`, `Expository` e `Other`. Em `links`, ponha as versões em outros lugares, como `{"arXiv": "https://..."}`. `--temporary` marca a autoria como provisória (*).

Nova versão:

```
python3 tools/xiv.py revise 2612.0001 artigo-v2.pdf --pages 13
```

Conferir antes de enviar: `python3 tools/xiv.py build` (resultado em `_site/`).

A geração falha se um PDF postado for alterado, se faltar um número na sequência ou se faltar o resumo. Para retirar um artigo, escreva o motivo em `withdrawn`; não apague a pasta.

## Aparência

O cabeçalho é desenhado ao vivo por `static/surface.js`: a família associada que leva o catenoide (primeira aba) ao helicoide (última aba). O ângulo de cada aba é calculado pela ordem do menu, então abas novas entram na sequência sozinhas. A duração está em `DURATION`.

Na aba Arapiraca (`pages.json`), uma seção pode ter, depois da lista de itens, um bloco com `image`, `alt` e `text` (como a do LEG). Seções vazias não aparecem.

## Alunos do LEG

Os alunos estão em `pages.json`, na seção do LEG (`people`). Para a foto aparecer, salve-a em `static/img/students/` com o nome indicado em `photo` (retrato vertical, 4:5, cerca de 416 x 520 px). Enquanto o arquivo não existir, aparecem as iniciais. Ao concluir um projeto, mova o aluno de `people` para `items` em `Previous projects`.

## Espelho na UFAL

O site gerado é HTML puro com caminhos relativos e funciona em qualquer pasta. O GitHub é o original e a UFAL é a cópia.

1. Altere sempre no GitHub, nunca no espelho.
2. Em **Actions**, abra a última execução e baixe `espelho-ufal`. Ou rode `python3 tools/xiv.py build` e use a pasta `_site/`.
3. Envie todo o conteúdo para a pasta do servidor da UFAL, substituindo o anterior.
