# Architecture Decision Records (ADRs) — learning-repository-template

Este diretório registra as decisões arquiteturais estruturantes do `learning-repository-template` e do pacote `knowledge-extractor`, materializando a anatomia canônica prevista no `README.md` e na `SPEC-LRT-04` (item A5).

## Convenções

1. **Template canônico:** todo novo ADR deve seguir `.agent-kit/content/templates/adr.md` (Contexto factual → Decisão verificável → Alternativas consideradas → Consequências → Conformidade → Rastreabilidade Jira/Spec/PR).
2. **Numeração sequencial imutável:** `ADR-NNN-<slug-kebab-case>.md`. ADRs substituídos permanecem no histórico com status `Substituída por ADR-MMM` (nunca são apagados ou renumerados).
3. **Isolamento de segredos:** nenhum ADR pode conter chaves reais, tokens, IPs privados de produção ou credenciais.

## Índice de Decisões

| ADR | Título | Status | Data | Jira | Specs Relacionadas |
|---|---|---|---|---|---|
| [ADR-001](ADR-001-catalogo-estrategico-e-roteamento-de-modelos.md) | Catálogo estratégico declarativo (`models.yaml`), roteamento Multi-Gateway e pool de chaves no `.env` | Aceita (Luciano Teixeira) | 2026-12-12 | `LRT-51` (`LRT-7`) | [SPEC-LRT-10](../specs/SPEC-LRT-10-catalogo-estrategico-modelos.md), [SPEC-LRT-07](../specs/SPEC-LRT-07-rodizio-modelos.md) |
