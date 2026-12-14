# SPEC-LRT-03 — Repositórios derivados privados por padrão

**Status:** Proposta · **Branch:** `feat/lrt-03-repos-privados` · **Depende de:** LRT-04 (o mesmo README; aplicar depois para evitar conflito)

## Contexto

Os repositórios derivados versionam transcrições `.txt`/`.srt` completas, notas e figuras de cursos e livros de terceiros, muitas vezes pagos. O `academy-langchain` nasceu **público** e só foi tornado privado em 29/10/2026. O README atual (Passo 1, linha 73) manda usar "Use this template" sem falar de visibilidade, e não há nenhum aviso de direitos autorais.

O GitHub **não** permite que um template force a visibilidade do repo criado a partir dele. Por isso, a proteção é feita com documentação mais uma checagem opcional.

## Mudanças por arquivo

### 1. `README.md` (raiz)

- **Logo abaixo do título**, um bloco de alerta:
  ```markdown
  > [!WARNING]
  > **Crie o repositório do seu curso como _Private_.** Ele vai conter transcrições, notas e figuras
  > derivadas de material de terceiros (cursos pagos, livros, palestras). Publicar isso pode violar
  > direitos autorais e os termos da plataforma. Veja [Direitos autorais e privacidade](#direitos-autorais-e-privacidade).
  ```
- **Passo 1 — Criar o Repositório**: troque pelas duas opções:
  1. Web: "Use this template" → "Create a new repository" → em **Visibility**, marque **Private** → Create.
  2. CLI:
     ```bash
     gh repo create <seu-usuario>/<nome-do-curso> --template LucianoTeixeiras/learning-repository-template --private --clone
     ```
  Depois, rode a checagem (item 2):
  `powershell -ExecutionPolicy Bypass -File .\tools\check-visibility.ps1` ou `bash tools/check-visibility.sh`.
- Nova seção `## Direitos autorais e privacidade`, depois de "Regras de Governança", com estes 5 pontos:
  1. O conteúdo processado é para estudo pessoal. Mantenha o repo privado e não o compartilhe sem autorização do autor.
  2. Não torne público um repo com `materiais/transcricoes/`, `aulas/` ou figuras de cursos de terceiros.
  3. Só publique o que for seu ou tiver licença compatível. Cite a fonte em `course.yaml` (`platform`, `institution`).
  4. Mídias brutas (`.mp4`, `.pdf` de terceiros em `raw/`) nunca vão para o Git. O `.gitignore` já bloqueia vídeo e áudio.
  5. Se o repo já foi público: deixe-o privado (`gh repo edit <owner>/<repo> --visibility private --accept-visibility-change-consequences`) e lembre que forks e clones feitos antes continuam existindo.
- Esta spec **não** trata de PDF em `raw/`. O `.gitignore` não bloqueia `*.pdf` hoje, e a decisão está no BACKLOG (B-06).

### 2. `tools/check-visibility.sh` (novo, bash, executável `chmod +x`) e `tools/check-visibility.ps1` (novo, PowerShell 5.1+, ASCII com BOM UTF-8, como o `run-pipeline.ps1`)

Mesmo comportamento nos dois:

0. O binário é `${GH_BIN:-gh}` (PowerShell: `$env:GH_BIN` ou `gh`), para permitir teste.
1. Se esse binário não for encontrado: imprime `AVISO: gh não encontrado; confira manualmente em Settings > General > Danger Zone que o repositório é Private.` e sai com **0**.
2. Se `git remote get-url origin` falhar: imprime `AVISO: sem remote origin; nada a checar.` e sai com 0.
3. Roda `gh repo view --json visibility,nameWithOwner,isTemplate -q '.visibility + " " + .nameWithOwner + " " + (.isTemplate|tostring)'`. Se o comando falhar (sem login ou sem rede): imprime `AVISO: não foi possível consultar a visibilidade (gh auth status?).` e sai com 0.
4. Se `isTemplate` for `true`: imprime `OK: este é o próprio template.` e sai com 0.
5. Se `visibility` for `PUBLIC`: imprime em destaque `ALERTA: <owner/repo> é PÚBLICO. Transcrições e notas de cursos de terceiros ficarão expostas. Para corrigir: gh repo edit <owner/repo> --visibility private --accept-visibility-change-consequences` e sai com **1**.
6. Se for `PRIVATE` ou `INTERNAL`: imprime `OK: <owner/repo> é <visibility>.` e sai com 0.

Os scripts **nunca** alteram a visibilidade, só informam.

### 3. Integração opcional, sem bloquear

`tools/run-pipeline.ps1`: no início, se `tools/check-visibility.ps1` existir, execute-o. Se ele retornar 1, mostre o alerta e **continue** o pipeline (não aborte). Não altere mais nada no `.ps1`.

## Testes

Em Python, `tools/knowledge-extractor/tests/test_check_visibility.py` (offline); caminho do script: `Path(__file__).resolve().parents[3] / "tools" / "check-visibility.sh"`. Use `subprocess.run(["bash", script], env=env, cwd=tmp_path)` com `GH_BIN` apontando para um `gh` falso (script shell em `tmp_path/bin/gh`, executável, que ecoa uma saída fixa). Se `bash` não existir (Windows sem Git Bash), aplique `pytest.skip`.
1. `GH_BIN=/nao/existe` (repo git com origin) → rc 0 e "AVISO".
2. `gh` falso imprimindo `PUBLIC dono/repo false` → rc 1 e "ALERTA".
3. `PRIVATE dono/repo false` → rc 0 e "OK".
4. `PUBLIC dono/learning-repository-template true` → rc 0 e "próprio template".
Prepare cada caso com `git init` e `git remote add origin https://example.invalid/x.git` em `tmp_path`.

O `.ps1` não tem teste automatizado. Teste manual no Windows (ver aceite).

## Critérios de aceite

- [ ] `uv run pytest -q` passa (≥ 13 + 4, ou skips documentados no Windows).
- [ ] O README mostra o alerta antes do sumário, e o Passo 1 tem `--private`.
- [ ] Manual no Windows: `.\tools\check-visibility.ps1` no `academy-langchain` (privado) imprime OK. Num clone sem `gh`, imprime AVISO e sai com 0.

## NÃO fazer

- Não chamar `gh repo edit` nos scripts.
- Não fazer o pipeline falhar por causa da visibilidade.
- Não adicionar GitHub Actions (BACKLOG B-03).
- Não exigir `gh` como pré-requisito do template.
