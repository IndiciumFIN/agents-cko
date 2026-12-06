# Indicadores

Fonte de contadores: `audit/migration.json`, `audit/legacy-migration.json` e `audit/cutover.json`. Matriz de pendências: `audit/execution-backlog.json`.

Na rc.36 candidata: 119/119 canônicos, 374/778 legados, 493/897 físicos; 164 vazios preservados, 210/610 auxiliares não vazios, 400 pendentes e quatro fontes externas HOLD. 8/252 revisões em texto, zero hashes originais comprovados. Nenhuma exclusão Drive ou homologação independente. O validador `scripts/verify_execution_backlog.py` reconcilia os contadores. Nova CI pendente.
