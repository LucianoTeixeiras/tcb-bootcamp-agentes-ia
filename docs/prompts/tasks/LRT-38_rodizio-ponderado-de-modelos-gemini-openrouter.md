# LRT-38 — Rodízio ponderado de modelos Gemini + OpenRouter (LRT-07)

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-4 (EPIC 4: Roteamento de modelos de síntese (LRT-07))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-38: Rodízio ponderado de modelos Gemini + OpenRouter (LRT-07)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

model_router com sorteio ponderado, circuit breaker persistido em <KE_HOME>/.cache/model_health.json, privacidade data_collection deny e meta por nota. Também corrigiu o NameError de %%{init}%% no build_system_prompt (via #10).

### 2. Escopo Técnico & Arquivos

* model_router.py
* synthesizer.py
* .env.example

### 3. Passos de Execução do Agente

1. Implementar SPEC-LRT-07.

### 4. Definition of Done (DoD)

* test_model_router verde.

**Evidências (repositório learning-repository-template):**

* 47ee49d
* [PR #15](https://github.com/LucianoTeixeiras/learning-repository-template/pull/15)
* docs/specs/SPEC-LRT-07-rodizio-modelos.md
