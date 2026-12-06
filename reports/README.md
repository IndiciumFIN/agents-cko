# Indicadores

Fonte de contadores: `audit/migration.json`, `audit/legacy-migration.json` e `audit/cutover.json`. Matriz de pendências: `audit/execution-backlog.json`.

Na rc.37 candidata: 119/119 canônicos, 416/778 legados, 535/897 físicos; 164 vazios preservados, 252/610 auxiliares não vazios, 358 pendentes e quatro fontes externas HOLD. 8/252 revisões em texto, zero hashes originais comprovados. Nenhuma exclusão Drive ou homologação independente. O validador `scripts/verify_execution_backlog.py` reconcilia os contadores. Nova CI pendente.
