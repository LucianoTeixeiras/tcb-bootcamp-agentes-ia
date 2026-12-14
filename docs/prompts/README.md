# Catálogo de Prompts Canônicos — learning-repository-template (LRT)

Este catálogo documenta e versiona formalmente todos os **Prompts de Arquitetura (Épicos)** e **Ordens de Serviço (Tasks-as-a-Prompt)** do repositório privado [LucianoTeixeiras/learning-repository-template](https://github.com/LucianoTeixeiras/learning-repository-template), reconstruídos por engenharia reversa do histórico (38 commits na `main`, de 2026-10-24 a 2026-12-07, e 39 PRs, dos quais 4 abertos), sob a governança de **Luciano Teixeira**.

Cada documento espelha fielmente a respectiva issue do Jira Cloud no projeto **`LRT`** (criado em 2026-12-10), garantindo paridade total entre o board de governança e os arquivos físicos no Git.

---

## 🏛️ Épicos (Prompts de Arquitetura & Visão de Negócio)

| Chave | Status | Arquivo Canônico | Resumo |
|---|---|---|---|
| **LRT-1** | To Do | [`epicos/LRT-1_epic-1-template-canonico-estrutura-e-documentacao.md`](epicos/LRT-1_epic-1-template-canonico-estrutura-e-documentacao.md) | EPIC 1: Template canônico, estrutura e documentação |
| **LRT-2** | To Do | [`epicos/LRT-2_epic-2-knowledge-extractor-extracao-multimodal-audio-video.md`](epicos/LRT-2_epic-2-knowledge-extractor-extracao-multimodal-audio-video.md) | EPIC 2: knowledge-extractor: extração multimodal (áudio, vídeo, PDF) |
| **LRT-3** | To Do | [`epicos/LRT-3_epic-3-orquestrador-e-pipeline-normalizacao-ordenacao-e.md`](epicos/LRT-3_epic-3-orquestrador-e-pipeline-normalizacao-ordenacao-e.md) | EPIC 3: Orquestrador e pipeline: normalização, ordenação e ciclo de módulos |
| **LRT-4** | Done | [`epicos/LRT-4_epic-4-roteamento-de-modelos-de-sintese-lrt.md`](epicos/LRT-4_epic-4-roteamento-de-modelos-de-sintese-lrt.md) | EPIC 4: Roteamento de modelos de síntese (LRT-07) |
| **LRT-5** | To Do | [`epicos/LRT-5_epic-5-qualidade-das-notas-diagramas-e-ci.md`](epicos/LRT-5_epic-5-qualidade-das-notas-diagramas-e-ci.md) | EPIC 5: Qualidade das notas, diagramas e CI |
| **LRT-6** | To Do | [`epicos/LRT-6_epic-6-pacote-versionado-e-propagacao-para-os.md`](epicos/LRT-6_epic-6-pacote-versionado-e-propagacao-para-os.md) | EPIC 6: Pacote versionado e propagação para os repos derivados |
| **LRT-7** | To Do | [`epicos/LRT-7_epic-7-centralizacao-da-configuracao-de-modelos.md`](epicos/LRT-7_epic-7-centralizacao-da-configuracao-de-modelos.md) | EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env) |

---

## 📋 Tasks & Histórias (Tasks-as-a-Prompt & Ordens de Execução)

| Chave | Status | Precedência / Vínculo | Arquivo Canônico | Resumo |
|---|---|---|---|---|
| **LRT-8** | Done | Filho do EPIC 1 | [`tasks/LRT-8_template-canonico-de-repositorio-de-estudos.md`](tasks/LRT-8_template-canonico-de-repositorio-de-estudos.md) | Template canônico de repositório de estudos com knowledge-extractor e course.yaml |
| **LRT-9** | Done | Filho do EPIC 1 | [`tasks/LRT-9_guia-de-execucao-completo-do-template.md`](tasks/LRT-9_guia-de-execucao-completo-do-template.md) | Guia de execução completo do template e manual da ferramenta |
| **LRT-10** | Done | Filho do EPIC 1 | [`tasks/LRT-10_specs-lrt-01-a-lrt-05.md`](tasks/LRT-10_specs-lrt-01-a-lrt-05.md) | Specs LRT-01 a LRT-05, backlog e SPEC-LRT-09 |
| **LRT-11** | Done | Filho do EPIC 1 | [`tasks/LRT-11_migrar-youtube-downloader-yt-dlp-com.md`](tasks/LRT-11_migrar-youtube-downloader-yt-dlp-com.md) | Migrar youtube-downloader (yt-dlp) com blindagem WSL2 |
| **LRT-12** | Done | Filho do EPIC 1 | [`tasks/LRT-12_readme-criacao-via-gh-cli-e.md`](tasks/LRT-12_readme-criacao-via-gh-cli-e.md) | README: criação via gh CLI e checklist de onboarding |
| **LRT-13** | Done | Filho do EPIC 1 | [`tasks/LRT-13_padrao-de-trilhas-multi-nivel-e.md`](tasks/LRT-13_padrao-de-trilhas-multi-nivel-e.md) | Padrão de trilhas multi-nível e --prune-examples (B-09) |
| **LRT-14** | To Do | Parcial: gh CLI com --private já documentado (#23) · Filho do EPIC 1 | [`tasks/LRT-14_repos-derivados-privados-por-padrao-spec.md`](tasks/LRT-14_repos-derivados-privados-por-padrao-spec.md) | Repos derivados privados por padrão (SPEC-LRT-03) |
| **LRT-15** | To Do | Filho do EPIC 1 | [`tasks/LRT-15_agents-md-no-padrao-agent-kit.md`](tasks/LRT-15_agents-md-no-padrao-agent-kit.md) | AGENTS.md no padrão agent-kit + regras para agentes (B-02) |
| **LRT-16** | To Do | Filho do EPIC 1 | [`tasks/LRT-16_protecoes-de-conteudo-de-terceiros-wallet.md`](tasks/LRT-16_protecoes-de-conteudo-de-terceiros-wallet.md) | Proteções de conteúdo de terceiros: wallet Oracle e PDFs em raw/ (B-04, B-06) |
| **LRT-17** | To Do | Filho do EPIC 1 | [`tasks/LRT-17_aviso-sobre-dados-enviados-ao-gemini.md`](tasks/LRT-17_aviso-sobre-dados-enviados-ao-gemini.md) | Aviso sobre dados enviados ao Gemini no modo auto (B-05) |
| **LRT-18** | To Do | Filho do EPIC 1 | [`tasks/LRT-18_modelo-de-fonte-generico-no-course.md`](tasks/LRT-18_modelo-de-fonte-generico-no-course.md) | Modelo de 'fonte' genérico no course.yaml (B-10) |
| **LRT-19** | Done | Filho do EPIC 2 | [`tasks/LRT-19_sincronizar-knowledge-extractor-v1-2-multimodal.md`](tasks/LRT-19_sincronizar-knowledge-extractor-v1-2-multimodal.md) | Sincronizar knowledge-extractor v1.2 multimodal |
| **LRT-20** | Done | Filho do EPIC 2 | [`tasks/LRT-20_chunking-automatico-para-midias-longas-1h.md`](tasks/LRT-20_chunking-automatico-para-midias-longas-1h.md) | Chunking automático para mídias longas (>1h) |
| **LRT-21** | Done | Filho do EPIC 2 | [`tasks/LRT-21_suporte-a-cursos-internacionais-com-deteccao.md`](tasks/LRT-21_suporte-a-cursos-internacionais-com-deteccao.md) | Suporte a cursos internacionais com detecção de audio_language |
| **LRT-22** | Done | Filho do EPIC 2 | [`tasks/LRT-22_idioma-deteccao-real-por-chunk-e.md`](tasks/LRT-22_idioma-deteccao-real-por-chunk-e.md) | Idioma: detecção real por chunk e nota sempre em pt-BR (LRT-01) |
| **LRT-23** | Done | Filho do EPIC 2 | [`tasks/LRT-23_whisper-configuracao-unica-e-padroes-por.md`](tasks/LRT-23_whisper-configuracao-unica-e-padroes-por.md) | Whisper: configuração única e padrões por GPU/CPU (LRT-04) |
| **LRT-24** | Done | Substitui B-07 · Filho do EPIC 2 | [`tasks/LRT-24_pdf-nota-pt-br-lrt-06.md`](tasks/LRT-24_pdf-nota-pt-br-lrt-06.md) | PDF → nota pt-BR (LRT-06) |
| **LRT-25** | Done | Filho do EPIC 2 | [`tasks/LRT-25_extractor-v1-3-fatiador-de-videos.md`](tasks/LRT-25_extractor-v1-3-fatiador-de-videos.md) | Extractor v1.3: fatiador de vídeos, captura de código, issues-as-a-prompt e vínculo Jira |
| **LRT-26** | Done | Filho do EPIC 2 | [`tasks/LRT-26_validar-presenca-de-ffmpeg-e-ffprobe.md`](tasks/LRT-26_validar-presenca-de-ffmpeg-e-ffprobe.md) | Validar presença de ffmpeg e ffprobe no PATH antes da transcrição |
| **LRT-27** | To Do | Vem da LRT-06 · Filho do EPIC 2 | [`tasks/LRT-27_ocr-para-pdf-escaneado-b-13.md`](tasks/LRT-27_ocr-para-pdf-escaneado-b-13.md) | OCR para PDF escaneado (B-13) |
| **LRT-28** | To Do | Filho do EPIC 2 | [`tasks/LRT-28_modulo-text-to-speech-audiobook-pt.md`](tasks/LRT-28_modulo-text-to-speech-audiobook-pt.md) | Módulo text-to-speech: audiobook pt-BR das notas (B-14, spec LRT-08) |
| **LRT-29** | Done | Filho do EPIC 3 | [`tasks/LRT-29_run-pipeline-ps1-em-ascii-com.md`](tasks/LRT-29_run-pipeline-ps1-em-ascii-com.md) | run-pipeline.ps1 em ASCII com BOM UTF-8 e módulo padrão auto-detectado |
| **LRT-30** | Done | Filho do EPIC 3 | [`tasks/LRT-30_catalog-sync-unificar-pareamento-de-prefixos.md`](tasks/LRT-30_catalog-sync-unificar-pareamento-de-prefixos.md) | catalog-sync: unificar pareamento de prefixos eliminando duplicatas |
| **LRT-31** | Done | Filho do EPIC 3 | [`tasks/LRT-31_esteira-continua-por-ciclo-de-modulos.md`](tasks/LRT-31_esteira-continua-por-ciclo-de-modulos.md) | Esteira contínua por ciclo de módulos com navegação interativa e lote global |
| **LRT-32** | Done | Filho do EPIC 3 | [`tasks/LRT-32_nome-canonico-unico-para-gravar-e.md`](tasks/LRT-32_nome-canonico-unico-para-gravar-e.md) | Nome canônico único para gravar e checar 'nota já existe'; check-notes |
| **LRT-33** | Done | Filho do EPIC 3 | [`tasks/LRT-33_order-files-ordenacao-automatica-por-catalogo.md`](tasks/LRT-33_order-files-ordenacao-automatica-por-catalogo.md) | order-files: ordenação automática por catálogo/ementa |
| **LRT-34** | Done | Filho do EPIC 3 | [`tasks/LRT-34_revisao-deterministica-de-nomes-nivel-1.md`](tasks/LRT-34_revisao-deterministica-de-nomes-nivel-1.md) | Revisão determinística de nomes nível 1 (kebab-case, aula_NN, catálogo) |
| **LRT-35** | Done | PR #36 mergeado (`ba94a09`) · Filho do EPIC 3 | [`tasks/LRT-35_orderer-sugerir-nomes-via-metadados-ffprobe.md`](tasks/LRT-35_orderer-sugerir-nomes-via-metadados-ffprobe.md) | orderer: sugerir nomes via metadados (ffprobe/PDF), duração da ementa e transcrição |
| **LRT-36** | To Do | Filho do EPIC 3 | [`tasks/LRT-36_comando-status-por-modulo-spec-lrt.md`](tasks/LRT-36_comando-status-por-modulo-spec-lrt.md) | Comando status por módulo (SPEC-LRT-05) |
| **LRT-37** | To Do | Filho do EPIC 3 | [`tasks/LRT-37_corrigir-bloco-de-ajuda-do-run.md`](tasks/LRT-37_corrigir-bloco-de-ajuda-do-run.md) | Corrigir bloco de ajuda do run-pipeline.ps1 e oferecer equivalente bash (B-11) |
| **LRT-38** | Done | Filho do EPIC 4 | [`tasks/LRT-38_rodizio-ponderado-de-modelos-gemini-openrouter.md`](tasks/LRT-38_rodizio-ponderado-de-modelos-gemini-openrouter.md) | Rodízio ponderado de modelos Gemini + OpenRouter (LRT-07) |
| **LRT-39** | Done | Filho do EPIC 4 | [`tasks/LRT-39_glm-5-3-flash-como-2a.md`](tasks/LRT-39_glm-5-3-flash-como-2a.md) | glm-5.3-flash como 2ª linha paga e teto SYNTH_MAX_COST_USD |
| **LRT-40** | Done | Filho do EPIC 4 | [`tasks/LRT-40_dots-3-note-preview-free-como.md`](tasks/LRT-40_dots-3-note-preview-free-como.md) | dots-3-note-preview:free como reserva gratuita (peso 5) |
| **LRT-41** | Done | Filho do EPIC 5 | [`tasks/LRT-41_mermaid-fundo-claro-e-alto-contraste.md`](tasks/LRT-41_mermaid-fundo-claro-e-alto-contraste.md) | Mermaid: fundo claro e alto contraste em todos os diagramas (SPEC-LRT-02) |
| **LRT-42** | Done | Atende parte do B-03 · Filho do EPIC 5 | [`tasks/LRT-42_ci-pytest-ruff-gitleaks-no-github.md`](tasks/LRT-42_ci-pytest-ruff-gitleaks-no-github.md) | CI: pytest + ruff + gitleaks no GitHub Actions |
| **LRT-43** | To Do | Spec aprovada por Luciano em 2026-10-29 · Filho do EPIC 5 | [`tasks/LRT-43_metricas-de-qualidade-das-notas-camadas.md`](tasks/LRT-43_metricas-de-qualidade-das-notas-camadas.md) | Métricas de qualidade das notas, camadas 1 e 2 (SPEC-LRT-09) |
| **LRT-44** | To Do | Depende de LRT-43 · Filho do EPIC 5 | [`tasks/LRT-44_camada-3-de-qualidade-llm-judge.md`](tasks/LRT-44_camada-3-de-qualidade-llm-judge.md) | Camada 3 de qualidade: LLM-judge por amostragem (B-16) |
| **LRT-45** | To Do | Filho do EPIC 5 | [`tasks/LRT-45_testes-para-catalog-sync-file-normalizer.md`](tasks/LRT-45_testes-para-catalog-sync-file-normalizer.md) | Testes para catalog_sync, file_normalizer e figures (B-12) |
| **LRT-46** | Done | PR #37 mergeado (`f20e166`) · Filho do EPIC 5 | [`tasks/LRT-46_atualizar-python-para-3-14-nos.md`](tasks/LRT-46_atualizar-python-para-3-14-nos.md) | Atualizar Python para 3.14 nos projetos e no CI |
| **LRT-47** | Done | Parcial: sem tag v1.0.0 · Filho do EPIC 6 | [`tasks/LRT-47_extractor-versionado-1-0-0-workflow.md`](tasks/LRT-47_extractor-versionado-1-0-0-workflow.md) | Extractor versionado (1.0.0) + workflow de propagação (B-01, B-15) |
| **LRT-48** | Done | Filho do EPIC 6 | [`tasks/LRT-48_registrar-repos-derivados-em-github-derived.md`](tasks/LRT-48_registrar-repos-derivados-em-github-derived.md) | Registrar repos derivados em .github/derived-repos.txt |
| **LRT-49** | Done | PRs #35 (`206c484`) e #39 (`205da4d`) mergeados · Filho do EPIC 6 | [`tasks/LRT-49_prs-abertos-de-propagacao-udemy-microsoft.md`](tasks/LRT-49_prs-abertos-de-propagacao-udemy-microsoft.md) | PRs abertos de propagação: udemy-microsoft-fabric e suajornada-powerbi |
| **LRT-50** | To Do | Depende de tag v1.0.0 (LRT-47) · Filho do EPIC 6 | [`tasks/LRT-50_migrar-derivados-da-copia-em-tools.md`](tasks/LRT-50_migrar-derivados-da-copia-em-tools.md) | Migrar derivados da cópia em tools/ para dependência git com tag (B-15) |
| **LRT-51** | To Do | Gate 1 · Absorve LRT-54 · Filho do EPIC 7 | [`tasks/LRT-51_adr-001-adotar-a-politica-de.md`](tasks/LRT-51_adr-001-adotar-a-politica-de.md) | ADR-001 e SPEC-LRT-10: catálogo explícito models.yaml, multi-gateway e pool de chaves no .env |
| **LRT-52** | To Do | Gate 4 · Depende de LRT-61 e LRT-57 · Filho do EPIC 7 | [`tasks/LRT-52_resolvedor-unico-de-modelos-por-papel.md`](tasks/LRT-52_resolvedor-unico-de-modelos-por-papel.md) | Resolvedor único Multi-Gateway consumindo models.yaml (síntese, figuras e Whisper, zero IDs em .py) |
| **LRT-53** | To Do | Gate 6 · Depende de LRT-55 e LRT-60 · Filho do EPIC 7 | [`tasks/LRT-53_limpar-e-unificar-o-env-example.md`](tasks/LRT-53_limpar-e-unificar-o-env-example.md) | Consolidar e sanear .env.example (Multi-Gateway, pool GEMINI_API_KEYS no .env, zero duplicatas e guia operacional) |
| **LRT-54** | To Do | Absorvida pela LRT-51 · Filho do EPIC 7 | [`tasks/LRT-54_atualizar-spec-lrt-07-e-backlog.md`](tasks/LRT-54_atualizar-spec-lrt-07-e-backlog.md) | Atualizar SPEC-LRT-07 e BACKLOG B-08 (absorvida pela LRT-51) |
| **LRT-55** | To Do | Gate 5 · Depende de LRT-52 e LRT-59 · Filho do EPIC 7 | [`tasks/LRT-55_pular-o-provedor-quando-a-chave.md`](tasks/LRT-55_pular-o-provedor-quando-a-chave.md) | Pool Gemini no .env (GEMINI_API_KEYS AQ.* + AIza*) e circuit breaker 401 por slot/provedor |
| **LRT-56** | To Do | Sob Demanda (fora do ciclo atual) · Filho do EPIC 7 | [`tasks/LRT-56_propagar-a-centralizacao-de-modelos-para.md`](tasks/LRT-56_propagar-a-centralizacao-de-modelos-para.md) | Propagar release do catálogo estratégico de modelos aos derivados (SOB DEMANDA / FORA DO CICLO ATUAL) |
| **LRT-57** | To Do | Gate 3 · Depende de LRT-51 e LRT-61 · Filho do EPIC 7 | [`tasks/LRT-57_trava-de-privacidade-do-template-negar.md`](tasks/LRT-57_trava-de-privacidade-do-template-negar.md) | Trava de privacidade e custo zero por padrão (privacy=strict e allow_paid=false) |
| **LRT-58** | To Do | Gate 6 · Filho do EPIC 7 | [`tasks/LRT-58_run-pipeline-ps1-remover-o-m.md`](tasks/LRT-58_run-pipeline-ps1-remover-o-m.md) | run-pipeline.ps1: remover -m base forçado, suportar novos provedores e corrigir bloco de ajuda |
| **LRT-59** | To Do | Gate 4 · Depende de LRT-61 · Filho do EPIC 7 | [`tasks/LRT-59_deepseek-remover-synthesize-with-deepseek-codigo.md`](tasks/LRT-59_deepseek-remover-synthesize-with-deepseek-codigo.md) | Substituir código morto synthesize_with_deepseek por driver OpenAI-compatible para OmniRoute, NineRouter e FreeLLM |
| **LRT-60** | To Do | Gate 5 · Depende de LRT-52 e LRT-55 · Filho do EPIC 7 | [`tasks/LRT-60_pre-flight-plano-efetivo-de-modelos.md`](tasks/LRT-60_pre-flight-plano-efetivo-de-modelos.md) | Pré-flight 'Plano Efetivo de Modelos' com healthcheck rápido dos gateways locais antes da síntese |
| **LRT-61** | To Do | Gate 3 · Depende de LRT-51 e LRT-63 · Filho do EPIC 7 | [`tasks/LRT-61_models-yaml-catalogo-estrategico-de-modelos.md`](tasks/LRT-61_models-yaml-catalogo-estrategico-de-modelos.md) | models.yaml: catálogo estratégico explícito de modelos, provedores e tarefas |
| **LRT-62** | Done | PRs #41, #43 e #44 mergeados (`v1.2.0`) · Filho do EPIC 2 | [`tasks/LRT-62_office-parser-vtt-docx-xlsx-e-releases-v1-1-v1-2.md`](tasks/LRT-62_office-parser-vtt-docx-xlsx-e-releases-v1-1-v1-2.md) | Extractor v1.2.0: office_parser nativo (.vtt/.docx/.xlsx) e migração para runner nos derivados |
| **LRT-63** | To Do | Gate 2 · Filho do EPIC 7 | [`tasks/LRT-63_dotenv-deterministico-ke-home-e-pyyaml-explicito.md`](tasks/LRT-63_dotenv-deterministico-ke-home-e-pyyaml-explicito.md) | Carregamento determinístico de <KE_HOME>/.env na CLI, pyyaml explícito e higiene de uv.lock |
| **LRT-64** | To Do | Gate 7 · Filho do EPIC 6 | [`tasks/LRT-64_guia-e-template-ci-derivados-consumidores-propagacao.md`](tasks/LRT-64_guia-e-template-ci-derivados-consumidores-propagacao.md) | Documentar template de CI para derivados consumidores e remoção de propagate.yml em PROPAGACAO.md |
| **LRT-65** | To Do | Gate 8 · SPEC-LRT-11 aprovada · Filho do EPIC 3 | [`tasks/LRT-65_orderer-empates-duracao-prefixos-ocupados-colisoes-spec-lrt-11.md`](tasks/LRT-65_orderer-empates-duracao-prefixos-ocupados-colisoes-spec-lrt-11.md) | Implementar SPEC-LRT-11 no file_orderer.py: empates de duração, prefixos ocupados e colisão de grupo |

---

## 🕒 Linha do tempo do repositório (horário de Brasília)

* **24–28/10/2026 — Fundação:** template canônico (4a0f167), extractor v1.2 multimodal (#1), run-pipeline.ps1 (581a54d, sem PR), guia de execução (#2), chunking de mídias longas (#3), catalog-sync (#4), esteira contínua (#5, #6).
* **29/10/2026 — Specs e LRT-01..07:** cursos internacionais (#7), Mermaid acessível (#8, #10), specs LRT-01..05 + backlog (#9), nome de nota (#11), idioma pt-BR (#12), Whisper (#13), PDF → nota (#14), rodízio de modelos (#15, #16, #20), CI (#17), pacote 1.0.0 + propagação (#18), SPEC-LRT-09 (#19).
* **06/11/2026 — v1.3:** fatiador de vídeos, captura de código, issues-as-a-prompt e vínculo Jira (#21).
* **19/11/2026 — Ferramentas e docs:** youtube-downloader com blindagem WSL2 (#22), README via gh CLI (#23).
* **30/11–02/12/2026 — Organização e derivados:** checagem ffmpeg (#24), trilhas multi-nível e --prune-examples (#25), order-files (#28), normalizer nível 1 (#30) e registros de derivados (#26, #27, #29, #31–#34).
* **05–10/12/2026 — Pendências abertas:** PRs abertos #35 e #39 (derivados), #36 (orderer por metadados), #37 (Python 3.14); #38 (dsa-formacao-ai-data-engineer-4) mergeado em 07/12.
* **10/12/2026 — Catálogo:** engenharia reversa gerou LRT-1 a LRT-56. Às 13:50 (horário de Brasília) o Luciano aprovou as tasks novas do EPIC 7 (LRT-57 a LRT-61: trava de privacidade negando treino por padrão, run-pipeline.ps1, DeepSeek, pré-flight e models.yaml); a LRT-54 foi absorvida pela LRT-51. Verificação na main 88686d2.
* **11–12/12/2026 — Releases v1.1.0/v1.2.0 e Auditoria Arquitetural EPIC 7:** PRs #35, #36, #37, #39, #41 (`v1.1.0`), #42 (`SPEC-LRT-11`), #43 (`office_parser` `.vtt/.docx/.xlsx` + runner nos derivados) e #44 (`v1.2.0`) integrados na `main` (`LRT-62`). Em 12/12/2026, auditoria arquitetural conduzida com o Luciano redefiniu o EPIC 7 para `models.yaml` explícito, suporte Multi-Gateway (`gemini` AI Studio, `omniroute`, `ninerouter`, `freellm`, `openrouter` `:free`, `ollama`), pool `GEMINI_API_KEYS` (`AQ.*` + `AIza*`) restrito ao `.env`, `privacy: strict` e `allow_paid: false`, além das novas tasks `LRT-63`, `LRT-64` e `LRT-65`.

---

## 🛡️ Padrão de Engenharia Agêntica (Core Rules Embarcadas)

1. **Uma spec por branch e por PR**; não fazer merge sem aprovação do Luciano.
2. **Testes offline** (`uv run pytest -q` em tools/knowledge-extractor/); ruff e gitleaks no CI.
3. **Roteamento por função** conforme a política da frota model-routing-finops.md (agent-kit): indicar o `routing_tier` de cada ordem de serviço.
4. **Nunca commitar `.env`, mídias, transcrições de cursos reais nem chaves.**
