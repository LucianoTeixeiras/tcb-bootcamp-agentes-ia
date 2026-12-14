# LRT-14 — Repos derivados privados por padrão (SPEC-LRT-03)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-1 (EPIC 1: Template canônico, estrutura e documentação)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-14: Repos derivados privados por padrão (SPEC-LRT-03)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

A SPEC-LRT-03 está com status 'Proposta'. O README já oferece gh repo create ... --private (PR #23), mas não há o bloco [!WARNING] no topo, a seção 'Direitos autorais e privacidade' nem os scripts tools/check-visibility.sh/.ps1 previstos na spec.

### 2. Escopo Técnico & Arquivos

* README.md
* tools/check-visibility.sh (novo)
* tools/check-visibility.ps1 (novo)
* tools/run-pipeline.ps1 (integração opcional)

### 3. Passos de Execução do Agente

1. Adicionar o alerta de repo privado no topo do README.
2. Criar a seção Direitos autorais e privacidade.
3. Criar os scripts de checagem de visibilidade (só informam).
4. Escrever test_check_visibility.py offline.

### 4. Definition of Done (DoD)

* README com alerta antes do sumário.
* Scripts imprimem OK/AVISO/ALERTA conforme a spec.
* pytest verde.

**Evidências (repositório learning-repository-template):**

* docs/specs/SPEC-LRT-03-repos-privados.md (Status: Proposta)
* [PR #23](https://github.com/LucianoTeixeiras/learning-repository-template/pull/23)
