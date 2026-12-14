# LRT-6 — EPIC 6: Pacote versionado e propagação para os repos derivados

**Tipo:** Epic  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)

---

## Conteúdo do Prompt Canônico

## 🏛️ \[PROMPT DE ARQUITETURA\] — EPIC 6: Pacote versionado e propagação para os repos derivados

**Liderança:** Luciano Teixeira | Suporte de Execução: frota de bots Agents2AI

### 1. Visão do Domínio & Caso de Negócio

Publicar o knowledge-extractor como pacote versionado (dependência git com tag) e propagar versões e ferramentas do template para os repos derivados listados em .github/derived-repos.txt.

### 2. Diretrizes Arquiteturais & Não-Funcionais

* Sem auto-merge nos derivados; merge manual após CI do derivado.
* Secret DERIVED_REPOS_TOKEN configurado à mão (docs/PROPAGACAO.md).
* **Evidência no repositório:** PR #18; commits de propagação #25–#27, #29, #31–#34, #38; PRs abertos #35 e #39.

### 3. Metas de Entrega do Épico

* LRT-47: Extractor versionado (1.0.0) + workflow de propagação (B-01, B-15) — Done
* LRT-48: Registrar repos derivados em .github/derived-repos.txt — Done
* LRT-49: PRs abertos de propagação: udemy-microsoft-fabric e suajornada-powerbi — To Do
* LRT-50: Migrar derivados da cópia em tools/ para dependência git com tag (B-15) — To Do
