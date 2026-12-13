# Lote 02 — custódia histórica privada (rc.104)

## Bloqueio confirmado

A API do Drive documenta que revisões de arquivos armazenados só podem ser baixadas quando marcadas como Keep Forever. Ver https://developers.google.com/workspace/drive/api/guides/manage-downloads#download-blob-file-content-at-an-earlier-version e https://developers.google.com/workspace/drive/api/guides/manage-revisions. Na rc.103 as 85 revisões pendentes estavam sem essa marca. O conector disponível não oferece alteração de revisões nem download binário histórico. Nenhum direito de publicação decorre de custódia.

## Procedimento privado pelo proprietário

1. Providenciar ambiente local autorizado com credenciais OAuth de leitura do Drive (Application Default Credentials com escopo Drive read-only), dependências google-auth e requests, e volume privado criptografado, fora de qualquer checkout Git. Não compartilhar credenciais em chat, commits ou Actions.
2. Executar o comando abaixo primeiro sem download. O programa verifica o censo de 252 revisões, as 167 identidades recuperadas, as dez retidas por screening e os heads da baseline (manifesto autorreferente tem exceção documentada). Se houver drift, para sem publicar ou modificar fontes.
3. Revisar os resultados privados. A decisão de marcar revisões Keep Forever é administrativa, explícita e separada; o programa nunca altera retenção, conteúdo, ACL ou versões. Revisões não retidas ficam HOLD. Revisões retidas por screening não são baixadas pelo programa.
4. Após decisão autorizada de retenção, executar com --download em uma nova pasta privada. Verificar tamanho e MD5 do provedor quando disponível; calcular SHA-256 local e comparar com o texto anteriormente recuperado. Ausência de MD5 não equivale a verificação independente.
5. Guardar os arquivos e relatórios em custódia criptografada, com controle de acesso e retenção. Não enviar .blob, relatórios privados, credenciais ou fontes restritas para o repositório público. A revisão independente decide a promoção documental, não o programa.

```bash
python scripts/private_revision_recovery.py --custody-dir /volume-privado/agents-cko-censo-01
# somente depois da autorização de retenção e em novo destino privado:
python scripts/private_revision_recovery.py --custody-dir /volume-privado/agents-cko-recuperacao-01 --download
```

## Cinco arquivos restritos

Os cinco registros de history/legacy/AGCKO-HIS-004_OBSERVACAO_DIREITOS_LEGADO.json tiveram correspondência histórica de SHA-256 em leitura temporária privada (1.125.107 bytes), mas não comprovam custódia permanente independente ou direito de distribuição. Mantê-los HOLD; a solução de custódia privada deve ser comprovada e os termos aplicáveis às versões exatas revisados independentemente. Não republicar conteúdo UCUM/ABNT nem modificar originais.

Estado: PREPARED_NOT_EXECUTED. Lote 02 permanece HOLD. Lote 03 não iniciado.

## Planejamento de retenção pelo proprietário — rc.105

A retenção muda metadados e consome quota; uma revisão fixada não volta ao estado descartável pela rotina. A API oficial limita a 200 por arquivo e exige escopo autorizado de escrita para revisions.update. O conector ChatGPT não expõe essa operação. A ferramenta abaixo deve rodar no ambiente privado do proprietário, não em Actions. O plano exclui as dez revisões sob screening; inclui 242 revisões, inclusive as 167 anteriormente recuperadas como texto, para permitir futura verificação binária. Não há alteração automática nem publicação.

```bash
python scripts/private_revision_retention.py --custody-dir /volume-privado/agents-cko-plano
# Somente após revisar o plano e autorizar conscientemente retenção permanente:
python scripts/private_revision_retention.py --custody-dir /volume-privado/agents-cko-retencao --apply-plan /volume-privado/agents-cko-plano/retention-plan.private.json --approve-sha256 HASH_REAL_DO_PLANO
```

A etapa de escrita exige credencial local com escopo Drive autorizado e consentimento do proprietário. Revalida o censo integral antes do primeiro PATCH; verifica tamanho, identidade e checksum disponíveis; confirma a retenção por GET; interrompe e registra falha parcial sem excluir revisões ou tentar desfazer retenções. O marcador de retenção não demonstra recuperação de bytes nem custódia independente. Nenhuma execução real foi realizada pelo ChatGPT.
