# LRT-5 — EPIC 5: Qualidade das notas, diagramas e CI

**Tipo:** Epic  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)

---

## Conteúdo do Prompt Canônico

## 🏛️ \[PROMPT DE ARQUITETURA\] — EPIC 5: Qualidade das notas, diagramas e CI

**Liderança:** Luciano Teixeira | Suporte de Execução: frota de bots Agents2AI

### 1. Visão do Domínio & Caso de Negócio

Garantir notas legíveis (diagramas Mermaid em fundo claro e alto contraste), métricas automáticas de qualidade (SPEC-LRT-09) e verificação automática no GitHub Actions.

### 2. Diretrizes Arquiteturais & Não-Funcionais

* Preferência do Luciano: fundo claro, alto contraste e fonte maior.
* Métricas de qualidade offline e sem LLM nas camadas 1 e 2.
* **Evidência no repositório:** PRs #8, #10, #17, #19; PR aberto #37.

### 3. Metas de Entrega do Épico

* LRT-41: Mermaid: fundo claro e alto contraste em todos os diagramas (SPEC-LRT-02) — Done
* LRT-42: CI: pytest + ruff + gitleaks no GitHub Actions — Done
* LRT-43: Métricas de qualidade das notas, camadas 1 e 2 (SPEC-LRT-09) — To Do
* LRT-44: Camada 3 de qualidade: LLM-judge por amostragem (B-16) — To Do
* LRT-45: Testes para catalog_sync, file_normalizer e figures (B-12) — To Do
* LRT-46: Atualizar Python para 3.14 nos projetos e no CI — To Do
