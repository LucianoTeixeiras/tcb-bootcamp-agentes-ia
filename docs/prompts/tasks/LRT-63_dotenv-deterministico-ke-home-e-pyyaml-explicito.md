# LRT-63 — Carregamento determinístico de <KE_HOME>/.env na CLI, pyyaml explícito e higiene de uv.lock

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização da configuração de modelos)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-63: Carregamento determinístico de <KE_HOME>/.env na CLI, pyyaml explícito e higiene de uv.lock

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Na `main` (`v1.2.0`), `load_dotenv()` é chamado apenas sem argumentos no import de `synthesizer.py:32`, dependendo da posição geográfica do `.venv` dentro do repositório derivado para subir pastas e achar o `.env` da raiz (fragilidade registrada em `docs/PROPAGACAO.md:84`). Além disso, `course_config.py:14` importa `yaml` (`PyYAML`) apenas como dependência transitiva (não declarada em `pyproject.toml`), e `tools/youtube-downloader/uv.lock` encontra-se não rastreado na árvore.

### 2. Escopo Técnico & Arquivos

* `tools/knowledge-extractor/src/knowledge_extractor/cli.py`
* `tools/knowledge-extractor/src/knowledge_extractor/paths.py`
* `tools/knowledge-extractor/src/knowledge_extractor/synthesizer.py`
* `tools/knowledge-extractor/pyproject.toml`
* `tools/knowledge-extractor/uv.lock`
* `tools/youtube-downloader/uv.lock`
* `tools/knowledge-extractor/tests/test_paths.py`

### 3. Passos de Execução do Agente

1. Criar helper `load_repo_dotenv()` em `paths.py` resolvendo deterministicamente `ke_home() / '.env'` com `override=False` e invocá-lo logo na entrada da CLI (`cli.py`) e construtores diretos.
2. Declarar `pyyaml>=6.0` explicitamente em `tools/knowledge-extractor/pyproject.toml` e atualizar `uv.lock` via `uv lock`.
3. Versionar ou ignorar canonicamente `tools/youtube-downloader/uv.lock` para manter `working tree clean`.
4. Adicionar testes unitários offline comprovando a leitura de `<KE_HOME>/.env` mesmo quando o `cwd` ou o `.venv` estão fora da árvore do repositório.

### 4. Definition of Done (DoD)

* `uv run pytest -q` e `uv run ruff check .` 100% verdes em `tools/knowledge-extractor`.
* `pyyaml` declarado explicitamente em `tools/knowledge-extractor/pyproject.toml`.
* `git status` limpo na raiz do `learning-repository-template`.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-63@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `tools/knowledge-extractor/src/knowledge_extractor/synthesizer.py:32`
* `tools/knowledge-extractor/src/knowledge_extractor/course_config.py:14`
* `docs/PROPAGACAO.md:84`
