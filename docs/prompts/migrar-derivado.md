# Prompt Parametrizável — Migrar / Atualizar Repositório Derivado (`LRT-56`)

Use este prompt para migrar ou atualizar qualquer repositório derivado do `learning-repository-template` passando apenas o caminho local do repositório:

```text
Migre/atualize o repositório derivado em `<REPO_PATH>` para a última tag do `learning-repository-template`:
1. Execute `powershell -ExecutionPolicy Bypass -File .\tools\migrate-derived.ps1 -RepoPath "<REPO_PATH>" -OpenPr` a partir da raiz de `d:\0000-agents2ai.com-mba\learning-repository-template` (detecta automaticamente a última tag do template; use `-DryRun` para simular ou `-Tag vX.Y.Z` para fixar versão).
2. Se houver conflito de branch, `.env` desatualizado ou falha de check no GitHub Actions da PR aberta, diagnostique e corrija na própria branch da PR (sem fazer merge).
3. Nunca altere o `.env` real com segredos nem faça merge automático da PR; ao final, reporte o link da PR e o status da validação (`uv sync`, `--help` e `course.yaml`).
```
