# Encerramento em um único comando — rc.27

Em terminal com GitHub CLI autorizada, executar `gh workflow run engineering.yml -R IndiciumFIN/agents-cko --ref main`. Durante a reorganização autorizada da main, a CI automática permanece suspensa; restaurar e revalidar após reconciliação. Não cria release, tags, ambiente, registry ou Codespace. A CI base continua obrigatória; o pacote permanece exclusivamente evidência. A matriz Grype executa três imagens fixadas por digest; versão e contagens do scanner são observadas. O gate técnico Medium+ bloqueia Critical, High e Medium em engineering-closure; dados ausentes/inválidos ou ocorrências ignoradas Medium+/desconhecidas não permitem PASS. Consultar [AGCKO-RSK-002](../policies/AGCKO-RSK-002_POLITICA_RISCOS_APETITE.md). Erros de scanner ou evidências ausentes nunca significam segurança. Nenhum relatório bruto de alertas ou segredo é publicado. A consulta de configurações usa GET via gh; indisponibilidade/permissão insuficiente retorna null/HOLD. Projects/Packages e lifecycle/Codespaces dependem de autorização/inventário adicional; não são ativados pela CI. Tags/releases e CD exigem aprovação. O relatório `engineering-closure.json` reúne exatamente nove frentes; HOLD permite concluir a coleta, não a homologação. O pacote candidato gerado antes da análise de imagens não comprova aprovação do fechamento. A aprovação final exige revisão independente.

## Remediação de containers — rc.28

A execução 47617409271 reprovou as três imagens de referência. A matriz remediation-candidates avalia três alternativas separadamente, resolve digest no pull e executa scan e testes de compatibilidade. Os resultados não substituem os controles das imagens atualmente fixadas. A alternativa Python é somente uma base candidata para bootstrap, não um Dev Container completo. Nenhuma troca automática ou autorização de produção; candidatos com findings ou falha de smoke ficam em HOLD. A versão Grype 0.110.0 é fixada para o experimento; a origem binária e o banco de vulnerabilidades não constituem cadeia de proveniência integral. Requer revisão de findings e reexecução de todos os gates antes de trocar referências.

## Execução unificada — rc.29

Corrigida a tag do instalador Grype para `v0.110.0`, confirmada no release upstream. As três alternativas usam exatamente os digests observados na rc.28, não tags mutáveis. O job de encerramento agora aguarda a matriz de remediação, incorpora os relatórios de candidatos vinculados ao commit/run/attempt e preserva os resultados baseline separadamente. O relatório também consulta contagens visíveis de packages e Codespaces, sem ativá-los. Ausência de permissão retorna null/HOLD. Não há promoção automática de candidatos nem criação de serviços. O comando permanece `gh workflow run engineering.yml -R IndiciumFIN/agents-cko --ref main`; o push desta rodada já dispara a execução.

## Remediação observada — rc.30

CI 47618511112: três candidatos passaram em compatibilidade; somente OPA passou no critério de segurança. OPA estático 1.23.0, zero ocorrências e 35/35 Rego, integrado por digest ao executor de testes e workflow. Não é release nem produção. PostgreSQL e desenvolvimento permanecem com referências anteriores até alternativa aprovada. Contagens agregadas por estado de correção das ocorrências altas/críticas serão produzidas na próxima execução para orientar remediação, sem divulgar advisory bruto ou alterar limiar de bloqueio. Zero matches não comprova inexistência de vulnerabilidades. Reexecução integral ainda pendente.

## Segunda onda — rc.31

OPA revalidado na CI 47618845916 (35/35 Rego e zero ocorrências). Dois builds experimentais em paralelo: PostgreSQL Alpine fixado com apk upgrade, e Python slim-trixie (base resolvida por digest) com git e certificados mínimos. O build usa repositórios de pacotes correntes, portanto não é reproduzível por si só. O scan deve corresponder ao ID local exato e o smoke usa a mesma imagem; os resultados são consolidados no relatório único. ID local não é digest de manifesto publicado. Nenhum push de imagem, aprovação formal ou troca de pin automática. O fechamento permanece bloqueado pelas imagens baseline até remediação demonstrada e nova avaliação.

## rc.127 — evidência alternativa no encerramento

O job engineering-closure aguarda também o experimento development-pip-seed e verifica o artefato da mesma execução/tentativa. O arquivo alternative-closure-evidence.json acompanha os nove gates originais, sem substituir a baseline nem modificar o limiar de segurança. PASS_SCOPE significa apenas evidência reconciliada; HOLD mantém aprovação independente de licenças, revisão de riscos residuais, custódia privada durável e adoção autorizada por digest com nova varredura. Ausência ou inconsistência de evidência reprova a etapa de verificação. Não há publicação de bytes da imagem. O comando de execução continua o mesmo.

## rc.128 — pacote de revisão independente

A CI produz independent-review-packet.json com identidade de commit, execução e tentativa, hashes dos insumos, pendências agrupadas de licenças compartilhadas, fila de componentes e riscos, e os nove gates baseline. Decisões permanecem nulas; a revisão independente exige identificação, escopo, justificativa e evidências exatas. Inventários somente leitura, testes sintéticos e revisão de desenho não autorizam produção. Custódia privada durável continua HOLD; nenhuma chave de criptografia foi validada nesta rodada.

## Vinculação integral de tentativa CI

A observação de cada imagem baseline e o relatório de encerramento passam a registrar `run_id` e `run_attempt`; o pacote independente e a reconciliação dos oito macrolotes rejeitam tentativa divergente, duplicação de gates, divergência do resultado agregado e injeção de autorização no resumo nativo. Relatórios antigos sem essa identidade não satisfazem o novo gate. Nenhum risco, licença, implantação ou aprovação é liberado. O push dispara a rodada integral.

## E09 — auditoria consolidada de encerramento (13/12/2026)

Observação fixada no commit `a1a3fb1f6747970870c818fe49807e4e18d614a9`, CI [49105431673](https://github.com/IndiciumFIN/agents-cko/actions/runs/49105431673). As três últimas execuções observadas apresentam 16/17 jobs aprovados; os oito macrolotes estáticos passam com conclusão HOLD. A única falha de job continua sendo engineering-closure. A matriz [E09](https://github.com/IndiciumFIN/agents-cko/blob/fd5c4337929f6da29a0843c26cbd87db993c3452/audit/engineering-closure-e09.json) registra os nove gates, evidências e critérios de saída por categoria; não substitui o gate dinâmico.

| Gate | Dependência principal | Situação |
|---|---|---|
| P0-01 | INDEPENDENT_REVIEW | HOLD |
| P0-02 | TECHNICAL / INDEPENDENT_REVIEW / ADMIN_AUTHORIZATION | FAIL |
| P0-03 | ADMIN_AUTHORIZATION / INDEPENDENT_REVIEW | HOLD |
| P0-04 | ADMIN_AUTHORIZATION | HOLD_ADMIN |
| P1-01 | ADMIN_AUTHORIZATION | HOLD |
| P1-02 | OPERATIONAL_HOMOLOGATION / ADMIN_AUTHORIZATION | HOLD |
| P1-03 | TECHNICAL | HOLD |
| P1-04 | ADMIN_AUTHORIZATION / OPERATIONAL_HOMOLOGATION | HOLD |
| P2-01 | ADMIN_AUTHORIZATION / OPERATIONAL_HOMOLOGATION | HOLD |

As duas frentes com trabalho técnico explicitamente identificado são P0-02 (cadeia de suprimentos e adoção segura das imagens) e P1-03 (feature e lifecycle Dev Container). As demais exigem evidências administrativas, revisão independente ou homologação operacional, sem dispensar eventual correção revelada por essa revisão. A classificação não aceita riscos nem reduz os nove gates. O pacote de revisão independente e a fila de licenças de containers têm escopos diferentes; seus quantitativos não devem ser somados.

Priorizar P1-03 em ambiente descartável, em paralelo à preparação de evidências P0-02. Não repetir reconstruções sem mudança de insumo ou objetivo de validação. Não criar recursos pagos, publicar imagens, tags ou releases, nem alterar as regras administrativas existentes sem autorização aplicável. A versão zero permanece preservada. O encerramento formal permanece FAIL; a aprovação independente permanece HOLD.

## Revisão corretiva do P0-02 — duas dimensões independentes

A avaliação da cobertura dos candidatos agora é publicada em `candidate_remediation`, separada de `baseline_status`. Para cada imagem oficialmente reprovada, exige-se ao menos um candidato da mesma imagem validado pelo coletor da execução/tentativa atual, job bem-sucedido, Grype 0.110.0, zero Critical/High, smoke aprovado, sem matches ignorados ou identidade incompleta. Lotes vazios, duplicados ou incompletos não produzem cobertura global; OPA não pode ser coberta por rebuilds PostgreSQL/Development. `PASS_SCOPE` significa apenas cobertura técnica de scan, não adoção. `adoption_status` permanece HOLD. A baseline continua FAIL enquanto houver High/Critical, e falhas de execução do scanner não são sobrescritas. Nenhuma mudança no código de saída formal, autorização, pins ou versão zero.

A CI 49109627607 apresentou também falha independente do Scorecard por opção CLI `--version` não suportada. Removida essa chamada redundante: o binário continua fixado por SHA-256. A próxima CI deve validar a execução efetiva da avaliação.
