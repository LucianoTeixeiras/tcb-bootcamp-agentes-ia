# SPEC-LRT-06 — PDF → nota pt-BR

**Status:** Implementada (PR aberto) · **Branch:** `feat/lrt-06-pdf-para-nota` · **Base:** `feat/lrt-01-idioma-ptbr` (#12) · Substitui o **B-07** do BACKLOG.

## Problema
A etapa 2 extrai o PDF para `materiais/transcricoes/<stem>.md`, mas a etapa 3 só sintetiza `.txt`. Por isso, o PDF nunca virava nota.

## Fluxo
1. **Extração** (`pdf_parser.extract_pdf`)
   - Gera `## Página N` por página e grava `<stem>.meta.json`:
     ```json
     {"source_kind": "pdf", "source": "X.pdf", "language": "en", "language_probability": 0.97,
      "language_mode": "offline-heuristic", "pages": 12, "pages_without_text": [3],
      "scanned": false, "images": ["../figuras/<slug>/p004-01.png"], "output_language": "pt-BR"}
     ```
   - **Idioma offline:** usa `language.detect_text_language`, a mesma heurística de palavras funcionais (pt/en/es) do `check_ptbr`. Não adiciona dependência e não chama rede. `langdetect` e `lingua` foram avaliados, mas um pacote novo não se justificava para os três idiomas que os cursos usam. Se o texto for curto, o resultado é `null`, e a diretiva cai no genérico "detecte e escreva em pt-BR".
   - **Figuras:** `page.images` do pypdf são salvas em `materiais/figuras/<slug-da-nota>/pNNN-MM.ext`. O limite vem de `PDF_MAX_IMAGES` (padrão 8). Imagens com menos de 2 KB, como ícones, são descartadas. Se o pypdf precisar do Pillow para algum filtro, só aparece um aviso.
   - **PDF escaneado** (nenhuma página com texto): o log avisa, `scanned` fica `true` e a síntese pula o arquivo. O OCR vai para o backlog como **B-13**.
2. **Síntese** (`synthesizer.process_file`, quando `source_kind == "pdf"`)
   - Antes do texto entra o cabeçalho `[FONTE: DOCUMENTO PDF]`, que pede para preservar a estrutura, citar como `(p. N)` e ignorar cabeçalhos e rodapés.
   - Se o texto passar de `PDF_PART_CHARS` (padrão 60000), é dividido por páginas inteiras (`split_pdf_markdown`). Cada parte gera uma nota parcial, que recebe só as figuras das suas páginas. Por fim, uma **síntese final** unifica as notas parciais.
   - As figuras vão como imagens multimodais, com rótulo `[Frame N — página P]` e mime pelo sufixo. Não há curadoria WebP, porque as figuras já estão em `materiais/figuras/`.
   - O resto vem das specs anteriores: diretiva pt-BR, `keep_terms` (LRT-01), paleta mermaid e pós-processador (LRT-02) e `check_ptbr` pós-síntese.
3. **Nome:** `note_filename_for` (fix/nota-existente-nome). Por exemplo, `Module 06 01 Resources.pdf` → `aula-module-06-01-resources.md`.
4. **Etapa 3 e `synthesize <pasta>`:** `pdf_parser.synthesis_sources` lista os `.txt` e os `.md` que têm meta de PDF. Um `.md` solto, sem meta, é ignorado.
5. **Status:** o comando `status` da LRT-05 **ainda não existe** em nenhuma branch. Por enquanto, quem reconhece o PDF é `audit_notes`/`check-notes`: o PDF em `raw/` e o `.md` dele mapeiam para a mesma nota. Quando a LRT-05 for implementada, ela deve usar `audit_notes` e `meta.scanned`.

## Testes
`tests/test_pdf_note.py` usa um PDF sintético gerado no teste e o LLM mockado. Cobre:
- páginas e meta;
- idioma;
- página sem texto;
- PDF escaneado (aviso e nenhuma nota);
- limite de imagens;
- pasta de figuras;
- split por páginas;
- nota pequena (uma chamada, figuras anexadas, prompt pt-BR com a paleta);
- PDF grande (partes e síntese final);
- fontes da etapa 3 e auditoria.

## Fora do escopo
OCR (B-13) e a política de versionar PDFs de terceiros (B-06).
