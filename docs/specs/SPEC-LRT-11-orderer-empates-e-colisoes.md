# SPEC-LRT-11 — Orderer: empates de duração, prefixos ocupados e colisões de grupo

**Status:** Implementada (`fix/lrt-65-orderer-empates-e-colisoes`, LRT-65) · **Aprovada por:** Luciano (2026-12-11, 06:21 BRT, "pode seguir") · **Origem:** revisão pós-merge do PR #36 · **Branch sugerida:** `fix/lrt-11-orderer-empates`
**Execução:** rodar no VS Code (9router). Sem mudança de comportamento fora dos casos abaixo.

## Contexto
A revisão do PR #36 (`file_orderer.py`) não achou risco de perda de dados (simulação por padrão, `--apply` explícito, nunca sobrescreve), mas encontrou casos em que um arquivo recebe um **nome errado com confiança alta**, em vez de ir para revisão manual.

## Mudanças
1. **Empate de duração sem transcrição → sem correspondência** (`file_orderer.py`, Camada 4, ramo `else` que usa `tied[0]` com score 0.85).
   - Hoje: duas aulas com duração quase igual e sem transcrição → escolhe pela ordem de cópia/mtime.
   - Esperado: não atribuir; o arquivo vai para a lista "sem correspondência" com o motivo `empate de duração: <prefixos empatados>`.
2. **Camada 1 respeita aulas já ocupadas** (`generic_prefix in entries_by_prefix`).
   - Hoje: com `aula-01-...mp4` já presente, `midia-01.mp4` vira `aula-01-...-2.mp4`.
   - Esperado: se `generic_prefix in claimed`, pular a Camada 1 e seguir para as demais camadas; se nada casar, "sem correspondência".
3. **Checagem de colisão do grupo inteiro antes de renomear** (bloco do `--apply`, onde o destino existente é pulado).
   - Hoje: o vídeo é renomeado e a transcrição/nota associada fica com o nome antigo.
   - Esperado: calcular todos os destinos do grupo (mídia + transcrição + `.meta.json` + nota); se qualquer um existir, pular o grupo inteiro e registrar no De-Para.

## Testes (pytest, sem rede)
- Empate de duração sem transcrição → sem correspondência (aulas 04:04 e 04:05, dois vídeos de 04:05).
- Empate com transcrição → continua resolvendo pela transcrição.
- `midia-01.mp4` com aula 01 já ocupada → não gera `-2`.
- ffprobe ausente (`shutil.which` → None), arquivo corrompido, `subprocess.TimeoutExpired` → metadados vazios, sem exceção.
- PDF corrompido → metadados vazios.
- Colisão de destino de um membro do grupo → grupo inteiro pulado.
- Idempotência: rodar `--apply` duas vezes → segunda rodada sem plano.

## Critérios de aceite
- `uv run pytest -q` e `uv run ruff check` verdes em Python 3.14.
- CHANGELOG: entrada em `[Não publicado] / Corrigido`.
- Nenhuma mudança nas Camadas 2, 3 e 5 além do necessário para os testes.
