# SPEC-LRT-01 — Idioma do áudio (detecção real) e saída sempre em pt-BR · rev.2

**Status:** Implementada (PR aberto) · **Branch:** `feat/lrt-01-idioma-ptbr` · **Base:** `fix/nota-existente-nome` + merge de `feat/lrt-02-mermaid-alto-contraste`

## Regra central
A nota final sai **sempre em português do Brasil**, qualquer que seja o idioma de origem. Não existe `output_language`.
- Origem ≠ pt → o LLM **traduz** para pt-BR técnico.
- Origem = pt → o LLM **não traduz**, só normaliza para pt-BR (evita pt-PT: "utilizador", "ficheiro", "ecrã", "está a fazer").

## Defeitos corrigidos (estado da `main` em `e01e512`)
D1 não havia auto-detecção (tudo caía em `"pt"`). D2 `WHISPER_LANGUAGE` era ignorada no pipeline. D3 a derivação só conhecia inglês. D4 a diretiva usava o idioma do curso inteiro. D5 a lista de termos era fixa em LangChain. D6 `load_course_config()` dependia do `cwd`.

## Configuração e precedência
`--language` (CLI) > `WHISPER_LANGUAGE` > `course.audio_language` > **auto** (`None` → faster-whisper detecta).
`auto` ou vazio em qualquer nível significa detecção. Um `auto` explícito no `.env` vence o `course.yaml`.

```yaml
course:
  audio_language: "auto"   # ou pt, en, es, ...
  keep_terms: ["LangGraph", "checkpointer", "RAG"]
```

**Mudança em relação à rev.1:** o idioma **não** é mais derivado de `course.language`. O template traz `language: "pt-BR"` por padrão, e derivar dele fixaria `pt` em todo curso, anulando a detecção real.

## Detecção por chunk (decisão)
Mídias acima de 1 h são fatiadas em blocos de 30 min. Em modo auto, **cada bloco é detectado de forma independente** (`language=None` em cada `transcribe`). Assim, uma aula que troca de idioma não herda o idioma do primeiro bloco. O idioma predominante é calculado **ponderando cada bloco pela duração** (`dominant_language`). Se houver mais de um idioma, o log avisa e o `.meta.json` marca `mixed_languages: true`.

## `.meta.json` (ao lado do `.txt`)
```json
{"source": "aula.mp4", "language": "en", "language_probability": 0.91, "language_mode": "auto",
 "mixed_languages": false, "languages_detected": ["en"], "whisper_model": "small",
 "chunks": [{"chunk": 1, "language": "en", "probability": 0.91, "duration_s": 1800.0}],
 "output_language": "pt-BR"}
```
A síntese lê `language` desse arquivo. Sem `.meta.json` (transcrições antigas), usa `course.audio_language`. Sem nenhum dos dois, a diretiva é genérica: "detecte e escreva em pt-BR".

## Prompt
`language.language_directive(source_language, keep_terms)` substitui o bloco fixo do synthesizer. Os termos vêm de `course.keep_terms`, sem lista embutida. Também instrui a manter código, comandos e APIs no original.

## Validação pós-síntese (offline)
`language.check_ptbr(md)` conta stopwords de pt, en e es fora de blocos de código e procura marcas de pt-PT. Se houver alerta, o log mostra `⚠ A nota pode não estar em pt-BR: …` e o resumo registra `alerta_idioma`. É uma heurística: não bloqueia a escrita e não chama API.

## Arquivos
`language.py` (novo) · `audio_transcriber.py` (detecção por chunk, meta) · `course_config.py` (`audio_language=None`, `keep_terms`) · `synthesizer.py` · `cli.py` · `pipeline.py` · `tests/test_language.py`.

## Testes
Whisper e LLM são mockados: precedência, normalização, detecção por chunk com troca de idioma, idioma fixo, ponderação, diretiva (tradução × normalização), keep_terms no prompt, heurística pt-BR/en/pt-PT e síntese que lê o meta e emite alerta.

## Fora do escopo
PDF → nota (LRT-06) · configuração de modelo e dispositivo do Whisper (LRT-04).
