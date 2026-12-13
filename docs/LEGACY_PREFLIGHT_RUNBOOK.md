# Migração legada — procedimento descontinuado na árvore ativa

A migração física autorizada foi encerrada na versão zero. O preflight e o orquestrador de migração não são mais ferramentas operacionais da main; a sua execução sobre a árvore ativa não é autorizada por esta reorganização.

- Procedimento histórico integral: [LEGACY_PREFLIGHT_RUNBOOK.md no commit anterior](https://github.com/IndiciumFIN/agents-cko/blob/3b66e7ae7dfaeadc03b04744efb1f0bdab80edb4/docs/LEGACY_PREFLIGHT_RUNBOOK.md).
- A repetição de censo e validação de migração foi descontinuada na rotina operacional. A integridade da baseline, o mapa de artefatos atuais e a fronteira de direitos continuam verificados. Referências congeladas são consultadas somente quando necessárias a controles vigentes.
- O controle de direitos continua comparando os cinco caminhos e blobs restritos com a HEAD atual, por meio de `python scripts/verify_legacy_rights.py`. Não autoriza distribuição, transformação, recuperação privada ou descarte dos originais.
- Para validar, usar checkout com histórico completo; a ausência dos objetos de referência causa falha. Não reabrir migração ou escrever registros históricos sem decisão específica.

Esta alteração é prospectiva, sem homologação. Os testes das ferramentas descontinuadas permanecem recuperáveis pelo Git no commit indicado acima.
