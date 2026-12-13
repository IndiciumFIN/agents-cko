# Macrolote corretivo P0/P1 — L01–L07

Base c1e84b22cf209435572b2cccd37304cfc69349bb; CI 49110468690: 18/19 PASS; closure FAIL. Pacote recebido macrolote-corretivo-p0-p1.zip SHA-256 793ce9832c3bdd9c309b217e336e55044bcec1e224db900634b4a520f9f922d7. Conceitos reaproveitados, scripts externos não republicados.

- L01: evidência anterior Development 0/130, retorno 3, erro de permissão, sem erro de assinatura detectado. Hipótese: sandbox _apt e acesso DAC. Ajuste limitado ao container descartável, sem credenciais ou mounts graváveis do host, mantém no-new-privileges e autenticação. Não afirma causa-raiz resolvida antes da CI.
- L02: dois builds da mesma receita e base fixada, sem cache; smoke no segundo, comparação dos IDs, config e DiffIDs. Repositórios de pacotes ainda correntes; igualdade não comprova reprodução com insumos imutáveis. Divergência HOLD.
- L03: priorização por flags reais e identidade imagem/SBOM/SPDX, sem decisão automática.
- L04: proposta vinculada ao manifesto e evidência de pacote, digest de registry nulo até publicação autorizada; nenhuma mudança de pin.
- L05: Scorecard oficial, fila por notas originais e controles indisponíveis; não altera nota nem permissões.
- L06: schema oficial OpenVEX fixado pelo commit e blob Git, validador jsonschema do lock existente, exige apenas investigação e digest exato. Sem dispensa de findings.
- L07: reconciliação da mesma execução/tentativa, população, hashes e relatórios, propaga ausência/inconsistência como FAIL. PASS_SCOPE significa evidência reconciliada, não resolução de todas as pendências. Gate formal inalterado.

Não há publicação de imagens, concessão de licença, aceitação de risco, alteração de baseline, tag ou autorização de produção.
