# R1.2 — execução consolidada F01–F17

Base c7015533ae106b852322114623590ccec578cb5e; CI 49120136748: 17/19 PASS; integrity, bootstrap, dois rebuilds, runtime, atestação F01, revalidação VEX e governança PASS_SCOPE. Falha lifecycle por mensagem desatualizada; closure FAIL. Última população observada 255 Medium, 227 caminhos, 28 lacunas, APK 45/46, APT 0/130, 0/179 licenças aprovadas, 0/2 rebuilds idênticos. São dados históricos, não nova medição.

## Entregas
- F01: resultado estruturado derivado do relatório estático; lifecycle não depende mais de frase mutável. Revalidação CI pendente.
- F02: chmod antes de chown, preservando capabilities mínimas; observar recuperação APT na nova CI, sem prometer disponibilidade de pacotes.
- EVD01–12: atestações de cinco fontes canônicas em job gerador e verificação separada, checkout e baseline exatos, caminhos fixos e confinados, identidade obrigatória, JSON sem duplicidades/não finitos, projeção determinística por escopo, comparação estrita por bytes canônicos, sem sobrescrita ou campos arbitrários. As fontes não são produzidas pelo adaptador. A atestação demonstra proveniência do workflow, não autenticidade externa do parecer ou independência humana. Os artefatos continuam sujeitos à confiança no GitHub e no código da main. Não aceita os produtores genéricos do ZIP.
- F02–F11 e F14–F16: projeções parciais de evidência observada, sem concluir atividades subjacentes. F12/F13: HOLD_NO_SOURCE explícito, F17: DEFERRED com registro histórico congelado. PASS_SCOPE da verificação não é PASS dos 16 lotes. Sem novos testes de produto ou declaração de homologação.
- Backlog R1.2 preserva 98 IDs e 15 módulos; nenhum item fechado por declaração. F01 e F02 aguardam CI. As restantes atividades operacionais, licenciamento, revisão, aprovações externas e desenvolvimento funcional continuam abertas.

## Aceite
Reexecutar lifecycle completo, coleta APT e master-evidence; confirmar atestações, reconciliação e manutenção do bloqueio Medium+. Sem alteração dos pins, política, registro da versão zero, revisão de licenças, compra ESM ou promoção.
