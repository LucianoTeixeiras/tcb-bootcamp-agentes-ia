# LRT-3 — EPIC 3: Orquestrador e pipeline: normalização, ordenação e ciclo de módulos

**Tipo:** Epic  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)

---

## Conteúdo do Prompt Canônico

## 🏛️ \[PROMPT DE ARQUITETURA\] — EPIC 3: Orquestrador e pipeline: normalização, ordenação e ciclo de módulos

**Liderança:** Luciano Teixeira | Suporte de Execução: frota de bots Agents2AI

### 1. Visão do Domínio & Caso de Negócio

Orquestrar o ciclo fim a fim por módulo (run-pipeline.ps1 e menu interativo) e manter nomes e ordem dos arquivos coerentes com o catálogo/ementa do curso.

### 2. Diretrizes Arquiteturais & Não-Funcionais

* Normalização e ordenação determinísticas, com auditoria De-Para.
* **Evidência no repositório:** 581a54d; PRs #4, #5, #6, #11, #28, #30; PR aberto #36.

### 3. Metas de Entrega do Épico

* LRT-29: run-pipeline.ps1 em ASCII com BOM UTF-8 e módulo padrão auto-detectado — Done
* LRT-30: catalog-sync: unificar pareamento de prefixos eliminando duplicatas — Done
* LRT-31: Esteira contínua por ciclo de módulos com navegação interativa e lote global — Done
* LRT-32: Nome canônico único para gravar e checar 'nota já existe'; check-notes — Done
* LRT-33: order-files: ordenação automática por catálogo/ementa — Done
* LRT-34: Revisão determinística de nomes nível 1 (kebab-case, aula_NN, catálogo) — Done
* LRT-35: orderer: sugerir nomes via metadados (ffprobe/PDF), duração da ementa e transcrição — To Do
* LRT-36: Comando status por módulo (SPEC-LRT-05) — To Do
* LRT-37: Corrigir bloco de ajuda do run-pipeline.ps1 e oferecer equivalente bash (B-11) — To Do
