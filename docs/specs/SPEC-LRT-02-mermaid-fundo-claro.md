# SPEC-LRT-02 — Mermaid com fundo claro e alto contraste (todos os tipos)

Status: implementada em `feat/lrt-02-mermaid-alto-contraste` (rev. 2, 2026-10-29).
Motivação: o Luciano tem baixa visão com fundos escuros. Requisito: fundo claro, texto escuro,
contraste de texto ≥ 7:1 (WCAG AAA; mínimo aceitável 4.5:1 AA), linhas ≥ 3:1, fonte 18px.

## Problemas da versão anterior
- O tema só era injetado em `flowchart`/`graph`; sequence, class, state etc. ficavam no tema padrão.
- Duas paletas: o prompt usava `#E2E8F0` e o código usava `#F1F5F9`.
- Quando o bloco já tinha um `%%{init}%%` (ex.: `'theme':'dark'`), ele era mantido.
- `style`/`classDef`/`linkStyle` com fill escuro ou texto claro passavam sem tratamento.

## Mecanismo (verificado na doc oficial: mermaid.js.org/config/theming)
- Somente o tema `base` aceita `themeVariables`. As cores precisam ser hex (nomes como `red` são ignorados pelo motor de tema).
- Prioridade: frontmatter/`%%{init}%%` do diagrama > `mermaid.initialize()` > padrão do tipo. Desde a v12 os padrões por tipo são `redux-color` e o look `neo`, então o init explícito é obrigatório.
- Usamos a diretiva `%%{init: {...}}%%` em uma linha, porque também funciona em versões antigas do Mermaid (GitHub e IDEs). O frontmatter `config:` existe desde a v10.5. O pós-processador REMOVE `config:` do frontmatter (preservando `title:` etc.) e injeta o init logo depois do frontmatter.

## Paleta única: `knowledge_extractor/mermaid_theme.py`
Fonte única. O prompt (`prompt_snippet()`) e o pós-processador (`init_directive()`) leem dela.

| Papel | Cor | Contraste |
|---|---|---|
| Texto `#0F172A` sobre fundo `#FFFFFF` | — | 17.85:1 |
| Texto sobre nó/ator `#F1F5F9` | — | 16.30:1 |
| Texto sobre secundário `#E0E7FF` | — | 14.49:1 |
| Texto sobre terciário/cluster `#ECFDF5` | — | 16.95:1 |
| Texto sobre nota `#FEF9C3` | — | 16.62:1 |
| Texto sobre crítico `#FEE2E2` | — | 14.61:1 |
| Texto sobre série (pie/journey/cScale/git, 12 cores) | — | mín. 14.48:1 |
| Linha/borda `#1E3A8A` sobre fundo | — | 10.36:1 |
| Linha sobre nó | — | 9.45:1 |
| Linha sobre série | — | mín. 8.40:1 |
| Grid do gantt `#475569` sobre fundo | — | 7.58:1 |

Fórmula: luminância relativa WCAG 2.x; razão = (L1+0.05)/(L2+0.05). Os testes recalculam os valores.

## Variáveis por tipo (nomes da doc oficial e de `theme-base.js`)
- Gerais: darkMode, background, fontFamily, fontSize, primary/secondary/tertiary Color/TextColor/BorderColor, mainBkg, textColor, lineColor, noteBkgColor/noteTextColor/noteBorderColor, errorBkgColor/errorTextColor.
- flowchart: nodeBorder, nodeTextColor, clusterBkg, clusterBorder, defaultLinkColor, titleColor, edgeLabelBackground.
- sequence: actorBkg, actorBorder, actorTextColor, actorLineColor, signalColor, signalTextColor, labelBoxBkgColor, labelBoxBorderColor, labelTextColor, loopTextColor, activationBkgColor, activationBorderColor, sequenceNumberColor.
- state: labelColor, altBackground. class: classText. er: attributeBackgroundColorOdd/Even.
- gantt: sectionBkgColor(2), altSectionBkgColor, taskBkgColor, taskBorderColor, taskText{,Light,Dark,Outside,Clickable}Color, activeTask*, doneTask*, crit*, gridColor, todayLineColor, excludeBkgColor.
- pie: pie1..pie12, pie{Title,Section,Legend}Text{Color,Size}, pieStrokeColor, pieOuterStrokeColor, pieOpacity=1.
- journey: fillType0..7. mindmap/timeline: cScale0..11, cScaleLabel0..11, cScalePeer0..11.
- gitGraph: git0..7, gitBranchLabel0..7, gitInv0..7, commitLabelColor/Background, tagLabelColor/Background/Border.

## Pós-processador (`mermaid_fixer.apply_light_theme`, chamado por `sanitize_markdown`)
1. Atua apenas em blocos ```` ```mermaid ````. Os demais blocos ficam intactos.
2. Remove todo `%%{init|initialize: …}%%`, inclusive os de tema dark/forest/neutral/redux-dark, e remove `config:` do frontmatter.
3. Injeta o init canônico, determinístico, gerado da paleta.
4. Em `style`, `classDef` e `linkStyle`, as cores (hex 3/4/6/8, rgb(), nomes CSS básicos) são avaliadas por luminância:
   - `fill`/`background`: se o contraste com TEXT for < 7, o fill vira SURFACE.
   - `color`: se o contraste com o fill efetivo for < 7, vira TEXT.
   - `stroke`: se o contraste com BG for < 3, vira LINE.
5. É idempotente: a 2ª execução não muda nada (`changed == 0`). A sanitização de sintaxe continua restrita a flowchart.
6. CLI: `knowledge-extractor fix-mermaid <arquivo|pasta|módulo>` roda em dry-run por padrão e lista os arquivos que seriam alterados. `--apply` grava.

## GitHub: limitações (registro)
- O GitHub renderiza Mermaid num iframe (viewscreen) com uma versão própria, geralmente atrasada. Ele respeita o `%%{init}%%` com `theme: base` e `themeVariables`, mas a versão pode não conhecer variáveis novas ou tipos novos (ex.: `timeline` e `mindmap` exigem versões recentes). Quando o tipo não é suportado, aparece erro de render.
- `background` não pinta o canvas do iframe. No modo escuro do GitHub o fundo AO REDOR do diagrama pode continuar escuro. Os nós, as notas e os rótulos ficam claros porque têm fill próprio, mas setas e textos soltos ficam sobre o fundo da página. Mitigação: `edgeLabelBackground` branco e linhas azul-escuro; atenção: `#1E3A8A` sobre o fundo escuro `#0d1117` tem contraste baixo (~1.9:1). Recomendação: usar o GitHub em tema claro, ou ler no VS Code/Obsidian em tema claro.
- `fontFamily` depende das fontes do cliente.
- A diretiva fica longa (~4 KB por bloco). É aceitável porque ela é gerada e removível pelo próprio `fix-mermaid`.

## Testes (`tests/test_mermaid_theme.py`)
- Um teste por tipo (11 tipos), com init canônico único.
- Idempotência por tipo.
- Contraste ≥ 7 para todo par texto/fundo e linhas ≥ 4.5 sobre a série.
- Valores de referência da fórmula (21:1 e 4.48:1).
- Init escuro substituído e frontmatter com theme removido, mantendo o title.
- Fill escuro e texto claro neutralizados (inclusive o tom médio `#3B82F6`, por cálculo e não por lista).
- Blocos não-mermaid intocados, e o prompt usa as constantes.

## A verificar
- Render real no GitHub, nos modos claro e escuro, de cada tipo (principalmente timeline, mindmap e gitGraph).
- Opcional: pintar o fundo com `%%{init}%%` não é possível. Avaliar exportar PNG/SVG claro como alternativa.
