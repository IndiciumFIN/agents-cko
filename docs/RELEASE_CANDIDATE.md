# GH-11 — Release candidata de engenharia e rollback

Estado: candidato, sem homologação e sem publicação. A release de produto não é autorizada por este pacote.

## Pacote de evidências
O job candidate-package depende do job provenance aprovado e roda somente em push na main. Recupera os quatro JSON da mesma execução, revalida cada attestation e gera ZIP determinístico para os mesmos bytes de entrada. O manifesto inclui commit, run, attempt, tamanhos e SHA-256. O ZIP é verificado por CRC, população exata e reconstrução do manifesto; seu SHA-256 é armazenado em arquivo separado. O pacote externo não é assinado nesta versão: as quatro evidências internas são atestadas. Os artefatos expiram em 30 dias; preservação de longo prazo exige procedimento autorizado. Nenhum código, material normativo, fonte legada ou dado de produção é incluído.

## Verificação
Baixar o artefato engineering-candidate da execução desejada. Conferir sha256sum -c engineering-candidate.zip.sha256. Executar python3 scripts/release_candidate.py verify --archive engineering-candidate.zip --commit SHA --run RUN_ID --attempt ATTEMPT, substituindo os valores pela identidade da execução. Revalidar as attestations das quatro evidências antes de aceitar o conteúdo. O hash externo não substitui a verificação criptográfica dos sujeitos internos.

## Rollback de engenharia
1. Identificar o commit defeituoso e o último commit com CI aprovada; registrar incidente, escopo, hashes e dependências.
2. Em clone isolado, preparar reversão explícita com git revert dos commits identificados (revisar merges individualmente). Nunca usar force-push, reset remoto ou exclusão de histórico. A reversão não pode apagar evidências nem arquivos de migração preservados.
3. Revisar diff, rodar os oito macrolotes e submeter PR se proteção exigir. Se o rollback alterar esquema ou dados, parar e elaborar plano específico; este procedimento não autoriza rollback de banco.
4. Integrar por fluxo protegido, verificar CI e attestations da nova main, registrar o vínculo com o incidente. Não reutilizar attestation do commit antigo como prova do novo.
5. Release, tag assinada, retenção permanente e deploy exigem aprovação específica. Não há teste de rollback real nem publicação neste commit.

## Critérios de encerramento
- CI de empacotamento aprovada e artefato recuperável com verificação de hash.
- Ensaio de rollback em clone descartável; sem efeitos na main.
- Definição de retenção, política de tags/releases e autorização independente.
- Proteção da main e regras administrativas confirmadas.

## Evidência rc.22 e ensaio rc.23

CI 47615670496: seis jobs aprovados. Artefato 15973835294 recuperado, SHA-256 externo igual ao digest informado pelo GitHub, CRC externo/interno válidos, SHA-256 do ZIP interno igual ao checksum e quatro arquivos iguais ao manifesto. Evidência persistida em [registro histórico da execução 47615670496](https://github.com/IndiciumFIN/agents-cko/blob/18c1435d1bc3b44184cb69b959616a46feec05e6/audit/engineering-evidence/run-47615670496.json). A verificação criptográfica das attestations foi feita no job da CI, não repetida localmente.

Ensaio local: git revert real em clone sintético sem remoto, com alteração posterior de evidência preservada, commit de origem intacto, histórico preservado e árvore limpa. O script versionado testa esse cenário e também conflito seguido de git revert --abort. A CI ainda precisa executar ambos. Não houve reversão de commits reais do projeto, recuperação de banco, teste de deploy ou autorização de release. Retenção, proteção e aprovação formal continuam HOLD.
