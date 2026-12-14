# LRT-4 — EPIC 4: Roteamento de modelos de síntese (LRT-07)

**Tipo:** Epic  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)

---

## Conteúdo do Prompt Canônico

## 🏛️ \[PROMPT DE ARQUITETURA\] — EPIC 4: Roteamento de modelos de síntese (LRT-07)

**Liderança:** Luciano Teixeira | Suporte de Execução: frota de bots Agents2AI

### 1. Visão do Domínio & Caso de Negócio

Substituir a dependência de um único Gemini por um rodízio ponderado Gemini + OpenRouter com circuit breaker, privacidade (data_collection deny) e teto de gasto para modelos pagos (SPEC-LRT-07). A evolução para roteamento por função está no EPIC 7.

### 2. Diretrizes Arquiteturais & Não-Funcionais

* Chave de API nunca em log.
* Modelos pagos limitados por SYNTH_MAX_COST_USD.
* **Evidência no repositório:** PRs #15, #16, #20; docs/specs/SPEC-LRT-07-rodizio-modelos.md.

### 3. Metas de Entrega do Épico

* LRT-38: Rodízio ponderado de modelos Gemini + OpenRouter (LRT-07) — Done
* LRT-39: glm-5.3-flash como 2ª linha paga e teto SYNTH_MAX_COST_USD — Done
* LRT-40: dots-3-note-preview:free como reserva gratuita (peso 5) — Done
