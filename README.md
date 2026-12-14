# Template Canônico de Repositório de Estudos e Formação Técnica (AI-First)

<div align="center">

![Formato](https://img.shields.io/badge/Formato-Template%20Can%C3%B4nico-blue?style=for-the-badge)
![Arquitetura](https://img.shields.io/badge/Padr%C3%A3o-AI--First%20Learning-purple?style=for-the-badge)
![Automação](https://img.shields.io/badge/Pipeline-knowledge--extractor%20v1.2-darkgreen?style=for-the-badge)
![Governança](https://img.shields.io/badge/SSOT-course.yaml-orange?style=for-the-badge)

</div>

Repositório modelo para gerenciamento de estudos, pós-graduações, MBAs, certificações e programas de treinamento técnico intensivo. Desenvolvido para transformar o consumo de aulas gravadas e materiais acadêmicos em um **acervo estruturado de engenharia**, com notas técnicas detalhadas, diagramas Mermaid, código prático e rastreabilidade total com portais de ensino (AVAs).

---

## 🎯 Pilares da Arquitetura

1. **Fonte Única de Verdade (`course.yaml`):**
   Toda a estrutura do curso (título, instituição, ementa, competências pedagógicas e ordem no AVA) é declarada em um único YAML na raiz. As ferramentas de pipeline e síntese leem esse arquivo dinamicamente para parametrizar prompts e catálogos.

2. **Scaffolding Determinístico (`scaffold-modules`):**
   A árvore canônica de pastas (`aulas/`, `labs/`, `materiais/raw/`, `transcricoes/`, `portal/`) nasce de um comando único a partir do `course.yaml`.

3. **Pipeline Multimodal Local-First (`knowledge-extractor v1.2`):**
   - Transcrição de áudio acelerada via `faster-whisper` em PT-BR.
   - Extração híbrida de keyframes do vídeo (detecção de cena `> 0.22` + piso temporal de 180 s) com deduplicação perceptual (`dHash`) e ancoragem temporal `[MM:SS]`.
   - Síntese com SLMs locais (Ollama), gateways compatíveis com OpenAI (`OmniRoute`, `NineRouter`, `FreeLLM`), `OpenRouter :free` ou Google AI Studio (`Gemini`), governados pelo catálogo explícito `models.yaml` (`SYNTH_PRIVACY=strict` e custo zero por padrão).
   - Curadoria automática de figuras-chave convertidas em `.webp` ultra-leve (~40 KB) salvas em `materiais/figuras/` e anexadas à nota.
   - Validador e sanitizador determinístico de diagramas Mermaid.
   - Auditoria De-Para persistente em `docs/logs/` e telemetria em `pipeline-metrics.csv`.

---

## 📂 Anatomia de Pastas do Repositório

```text
meu-curso/
├── .env                              # Segredos locais (GEMINI_API_KEY, etc.) — GITIGNORED
├── .env.example                      # Template de variáveis de ambiente
├── .gitignore                        # Blindagem de mídias pesadas e frames temporários
├── course.yaml                       # SSOT pedagógica: ementa, módulos e competências
├── README.md                         # Visão geral do curso
├── docs/                             # Documentação perene e governança
│   ├── ementa-disciplinas.md         # Ementa detalhada oficial (opcional)
│   ├── logs/                         # Auditoria persistente De-Para de arquivos renomeados
│   │   ├── file-renaming-audit.json
│   │   └── file-renaming-audit.md
│   └── adrs/                         # Architecture Decision Records do repositório
├── modules/                          # Disciplinas/módulos do curso
│   └── XX-slug-do-modulo/
│       ├── README.md                 # Gerado pelo scaffold a partir do course.yaml
│       ├── aulas/                    # Notas de aula sintetizadas (.md) — VERSIONADO
│       ├── labs/                     # Laboratórios, scripts e notebooks práticos — VERSIONADO
│       ├── portal/
│       │   └── catalogo.md           # Espelho do AVA com status de cada aula — VERSIONADO
│       └── materiais/
│           ├── raw/                  # Mídias brutas baixadas (.mp4, .pdf) — GITIGNORED (só .gitkeep)
│           ├── transcricoes/         # .txt e .srt gerados pelo Whisper — VERSIONADO
│           ├── frames/               # Keyframes JPEG temporários da aula — GITIGNORED
│           └── figuras/              # 1 a 3 figuras .webp curadas pelo VLM — VERSIONADO
└── tools/
    ├── run-pipeline.ps1              # Orquestrador PowerShell facilitado
    ├── knowledge-extractor/          # Ferramenta CLI interna (Python + uv)
    └── youtube-downloader/           # Download de vídeos/playlists do YouTube (yt-dlp, requer WSL2)
```

---

## 🚀 Guia Passo a Passo: Do Clone à Primeira Aula

Siga rigorosamente estas etapas ao iniciar um novo curso a partir deste template:

### Passo 1 — Criar o Repositório

#### Opção A: Via GitHub CLI (`gh`) — recomendado
```bash
gh repo create LucianoTeixeiras/meu-novo-curso \
  --template LucianoTeixeiras/learning-repository-template \
  --private \
  --clone
cd meu-novo-curso
git switch -c feat/setup-inicial
```

#### Opção B: Via interface web do GitHub
Clique em **"Use this template"** no repositório `learning-repository-template`, crie o repositório do seu curso e clone-o na sua máquina:
```bash
git clone https://github.com/SEU_USUARIO/meu-novo-curso.git
cd meu-novo-curso
git switch -c feat/setup-inicial
```

> **Checklist pós-criação (opcional, para governança da frota):**
> - Atualize este `README.md` com o título, instituição e objetivos do seu curso.
> - Se desejar receber atualizações automáticas de versão do `knowledge-extractor` (`propagate.yml`), adicione o nome do novo repositório em `.github/derived-repos.txt` no template e inclua-o no escopo do fine-grained PAT `DERIVED_REPOS_TOKEN` (ver [`docs/PROPAGACAO.md`](docs/PROPAGACAO.md)).

### Passo 2 — Pré-requisitos e Credenciais (`.env`)
Antes de rodar o pipeline, garanta os pré-requisitos básicos instalados:
- **`uv`** e **`ffmpeg`** (necessários para o `knowledge-extractor`; ver [`tools/knowledge-extractor/README.md`](tools/knowledge-extractor/README.md)).
- **WSL2** *(apenas se for baixar aulas do YouTube via [`tools/youtube-downloader/`](tools/youtube-downloader/README.md), que não depende de `.env` nem de API keys de LLM)*.

Copie o template de variáveis de ambiente e preencha sua(s) chave(s) de LLM (necessárias para a síntese multimodal e curadoria de figuras):
```powershell
# PowerShell (Windows)
Copy-Item .env.example .env
```
```bash
# Bash / WSL2 / Linux / macOS
cp .env.example .env
```
Edite o `.env` e defina ao menos:
```ini
GEMINI_API_KEY="AQ.Ab8... ou AIzaSy..."
# GEMINI_API_KEYS="chave_conta_1,chave_conta_2"   # pool opcional multi-conta apenas no .env
SYNTHESIS_PROVIDER="auto"
WHISPER_MODEL_SIZE=""   # vazio = large-v3 (GPU) / small (CPU); ver .env.example
```
*(Consulte o [`.env.example`](.env.example) para opções Multi-Gateway `FREELLM_*`, `NINEROUTER_*`, `OMNIROUTE_*`, `OPENROUTER_API_KEY`, Ollama local e políticas `SYNTH_PRIVACY` / `SYNTH_ALLOW_PAID`. Os IDs de modelos padrão residem em `models.yaml`.)*

### Passo 3 — Declarar a Ementa no `course.yaml`
Abra o `course.yaml` na raiz do repositório e substitua os dados de exemplo pelas informações reais do seu curso. Declare a lista exata dos módulos com seus slugs, títulos e competências esperadas:
```yaml
course:
  id: "curso-ia-para-devs"
  title: "Curso de IA para Devs"
  institution: "Programador BR"
  track_role: "AI Software Engineer"
  description: "Formação prática em agentes, LLMs, MCP e engenharia de contexto."

modules:
  01-fundamentos-de-llms:
    id: "01"
    name: "Fundamentos de LLMs"
    summary: "Tokens, system prompts e modelos open-source locais."
    portal_order: 1
    competencies:
      - "Compreender o funcionamento de LLMs e amostragem de tokens"
      - "Configurar modelos locais com Ollama"

  02-opencode:
    id: "02"
    name: "OpenCode e Ferramentas"
    summary: "Uso de ferramentas e extensões para desenvolvimento assistido por IA."
    portal_order: 2
    competencies:
      - "Integrar ferramentas de automação ao fluxo de código"
```

### Passo 4 — Gerar a Estrutura de Pastas (Scaffold)
**Atenção:** o menu do pipeline (`run-pipeline.ps1`) NÃO cria pastas de módulos — ele apenas processa módulos existentes. A criação da árvore de pastas é feita pelo comando `scaffold-modules`:

```bash
# 1. Simulação prévia: veja a lista de pastas que serão criadas
uv run --project tools/knowledge-extractor knowledge-extractor scaffold-modules --dry-run

# 2. Execução real: cria todas as pastas canônicas e o README.md de cada módulo
#    (use --prune-examples para remover automaticamente as 2 pastas de exemplo do template)
uv run --project tools/knowledge-extractor knowledge-extractor scaffold-modules --prune-examples
```

> **Dica de Limpeza:** A flag `--prune-examples` remove `01-fundamentos-e-introducao` e `02-arquitetura-e-padroes` somente se não constarem no `course.yaml` e não tiverem arquivos reais (notas, labs ou mídias).

### Passo 5 — Depositar as Mídias Brutas da Aula
Copie os arquivos de vídeo (`.mp4`, `.mkv`) ou apostilas (`.pdf`) baixados do portal do curso diretamente para a pasta `materiais/raw/` do módulo correspondente:
```text
modules/01-fundamentos-de-llms/materiais/raw/
├── 01-Introducao aos LLMs.mp4
└── 02-Configurando Ollama.mp4
```
*(Não se preocupe com espaços ou nomes despadronizados — o pipeline cuida disso no próximo passo.)*

> **Padrão para trilhas multi-nível (Trilha → Nível → Módulo → Capítulos → Vídeos):**
> - **Nível + Módulo:** como o pipeline opera em 1 nível plano sob `modules/`, agrupe vários módulos do mesmo nível usando prefixo composto (ex.: `03a-rag-documentos-pdf`, `03b-rag-code-review`, `03c-rag-avancado`, `03d-deploy-rag`).
> - **Capítulos + Vídeos:** dentro de `materiais/raw/`, prefixe os arquivos com `CC-AA - Título.mp4` (ex.: `01-01 - O que sao LLMs.mp4`, `06-02 - Recapitulando.mp4`). O normalizador gera `aula-01-01-...` até `aula-06-02-...` de forma ordenada, idempotente e sem colisão de títulos repetidos entre capítulos.
> - **Desafios e catálogo:** projetos/desafios práticos vão em `labs/` do módulo correspondente, e o catálogo/ementa completa da trilha fica em `docs/ementa-disciplinas.md`.

> 💡 **Aulas no YouTube (requer WSL2):** para baixar vídeos ou playlists do YouTube antes desta etapa, use a ferramenta em [`tools/youtube-downloader/`](tools/youtube-downloader/README.md) (executada exclusivamente no **WSL2**, sem necessidade de `.env` ou API keys de LLM).

### Passo 6 — Executar o Pipeline de Processamento

#### Opção A: Menu Interativo (recomendado para acompanhar passo a passo)
```powershell
# Executa no primeiro módulo de modules/ (ou passe -Module modules/01-fundamentos-de-llms):
.\tools\run-pipeline.ps1 -Module modules/01-fundamentos-de-llms
```
No menu que abrir, digite:
- `6` para rodar o **Pipeline Completo (1 → 5)** em sequência:
  1. *Normalização e auditoria De-Para* (renomeia `01-Introducao...mp4` para `aula-01-introducao-aos-llms.mp4` e grava log).
  2. *Extração e Transcrição* (Whisper gera `.txt`/`.srt` e extrai keyframes do vídeo).
  3. *Síntese Multimodal* (Gemini cruza áudio + telas, gera diagramas Mermaid e anexa figuras WebP).
  4. *Sincronização do Catálogo* (atualiza `portal/catalogo.md` com status ✅ Concluído).
  5. *Auditoria de Governança* (garante que nenhum `.mp4` vazou para o Git).
- Ou digite `1`, `2`, `3`, `4` ou `5` para rodar apenas uma etapa individual.

#### Opção B: Em Lote (sem confirmações / modo headless)
```powershell
.\tools\run-pipeline.ps1 -Module modules/01-fundamentos-de-llms -All
```

#### Opção C: Diretamente via CLI do `uv` (multiplataforma)
```bash
uv run --project tools/knowledge-extractor knowledge-extractor pipeline modules/01-fundamentos-de-llms --all --vision
```

---

## 🛠️ Comandos Úteis do `knowledge-extractor`

Todos os comandos devem ser executados a partir da **raiz do repositório**:

| Ação | Comando |
| :--- | :--- |
| **Simular criação de módulos** | `uv run --project tools/knowledge-extractor knowledge-extractor scaffold-modules --dry-run` |
| **Criar/atualizar módulos** | `uv run --project tools/knowledge-extractor knowledge-extractor scaffold-modules` |
| **Simular ordenação por catálogo** | `uv run --project tools/knowledge-extractor knowledge-extractor order-files modules/<slug>` |
| **Aplicar ordenação por catálogo** | `uv run --project tools/knowledge-extractor knowledge-extractor order-files modules/<slug> --apply` |
| **Simular normalização De-Para** | `uv run --project tools/knowledge-extractor knowledge-extractor normalize-files modules/<slug>` |
| **Aplicar normalização De-Para** | `uv run --project tools/knowledge-extractor knowledge-extractor normalize-files modules/<slug> --apply` |
| **Consultar histórico De-Para** | `uv run --project tools/knowledge-extractor knowledge-extractor audit-log [--search termo]` |
| **Transcrever vídeo avulso** | `uv run --project tools/knowledge-extractor knowledge-extractor transcribe video.mp4 -o saida/` |
| **Extrair texto de PDF avulso** | `uv run --project tools/knowledge-extractor knowledge-extractor extract-pdf doc.pdf -o saida/` |
| **Sintetizar notas de um módulo** | `uv run --project tools/knowledge-extractor knowledge-extractor synthesize modules/<slug> [--vision]` |
| **Curar e anexar figuras WebP** | `uv run --project tools/knowledge-extractor knowledge-extractor attach-figures modules/<slug> [--max-figures 3]` |
| **Corrigir diagramas Mermaid** | `uv run --project tools/knowledge-extractor knowledge-extractor fix-mermaid modules/<slug> --apply` |
| **Sincronizar catálogo AVA** | `uv run --project tools/knowledge-extractor knowledge-extractor sync-catalog modules/<slug>` |
| **Rodar testes unitários** | `uv run --project tools/knowledge-extractor --group dev pytest tools/knowledge-extractor/tests/ -q` |

---

## 🛡️ Regras de Governança e Boas Práticas

1. **Blindagem de Mídias Binárias:**
   - Vídeos (`.mp4`, `.mkv`), áudios (`.mp3`, `.wav`) e frames intermediários (`materiais/frames/`) **nunca entram no Git**. O `.gitignore` incluído bloqueia essas extensões automaticamente.
   - O repositório armazena apenas **transcrições (`.txt`/`.srt`), notas estruturadas (`.md`), código de laboratório e até 3 figuras leves (`.webp` ~40 KB) por aula em `materiais/figuras/`.
2. **Segredos e Tokens:**
   - O arquivo `.env` está no `.gitignore`. Nunca faça commit de chaves de API (`AIza...`, tokens do HuggingFace ou do Git).
3. **Branching e Commits:**
   - Nunca faça commits diretos na branch `main`. Crie branches de feature para novas disciplinas (`feat/modulo-XX`) e consolide via Pull Request aprovado.
4. **Propagação e Manutenção em Repos Derivados:**
   - Para propagar versões do `knowledge-extractor` ou levar ferramentas do template (como `tools/youtube-downloader/`) sob demanda via `gh` para repositórios já criados, consulte [`docs/PROPAGACAO.md`](docs/PROPAGACAO.md).
