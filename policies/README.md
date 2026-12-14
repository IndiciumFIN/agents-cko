# Políticas internas

Fonte documental de regras internas, padrões e governança. Estado formal de cada documento consta no próprio cabeçalho; rascunho não equivale a vigência ou homologação. Referenciais externos ficam em [normative/](../normative/README.md), modelos derivados em [templates/](../templates/), arquitetura e manuais em [docs/](../docs/).

| Tema | Fonte |
|---|---|
| Identidade, versionamento e classificação física | [AGCKO-GOV-001](AGCKO-GOV-001_POLITICA_VERSIONAMENTO.md) |
| IA | [AGCKO-GOV-002](AGCKO-GOV-002_POLITICA_IA.md) |
| Charter AIMS | [AGCKO-GOV-003](AGCKO-GOV-003_CHARTER_AIMS.md) |
| Autonomia de agentes | [AGCKO-AGT-003](AGCKO-AGT-003_POLITICA_AUTONOMIA_AGENTES.md) |
| Estrutura de dados | [AGCKO-DAT-001](AGCKO-DAT-001_PADRAO_ESTRUTURAL.md) |
| Retenção | [AGCKO-DAT-015](AGCKO-DAT-015_POLITICA_RETENCAO.md) |
| Governança de dados | [AGCKO-DAT-021](AGCKO-DAT-021_POLITICA_GOVERNANCA_DADOS.md) |
| Direitos e licenciamento | [AGCKO-LIC-001](AGCKO-LIC-001_POLITICA_DIREITOS.md) |
| Riscos, Medium+ e triagem | [AGCKO-RSK-002](AGCKO-RSK-002_POLITICA_RISCOS_APETITE.md) |
| Fontes | [AGCKO-SRC-001](AGCKO-SRC-001_POLITICA_FONTES.md) |
| Padrão documental e templates | [AGCKO-TPL-STD-001](AGCKO-TPL-STD-001_PADRAO_TEMPLATES.md) |

O código Rego candidato e seus testes permanecem em [tests/authorization/](../tests/authorization/). Resultados históricos não são políticas vigentes. O README anterior é recuperável no [commit de origem](https://github.com/IndiciumFIN/agents-cko/blob/65af0d1a1c1d0aec6dde86c0035666c28b37cc80/policies/README.md).

Os critérios de auditoria e homologação são definidos em GOV-001, TPL-STD-001, DAT-001 e SRC-001. Os cinco modelos JSON correspondentes estão em templates/; não manter relatórios históricos preenchidos como políticas. AUD-002 e AUD-003 continuam como programa e contrato derivados.

## Classificação de documentos derivados

A fonte institucional de autoridade permanece nesta pasta, em Markdown controlado. Os JSON com perfil POL e contrato de instância, schema e exemplo sintético em templates/ são propostas reutilizáveis, não políticas institucionais instanciadas. Especificações SPC, inclusive OPA-002 e EVD-002, permanecem derivadas. Ver GOV-001. Regras de custódia, risco e licenciamento foram consolidadas em DAT-015, RSK-002 e LIC-001; manuais técnicos não substituem essas fontes.

## Mapa de autoridade dos 14 templates POL

A tabela registra a política de destino para as 56 regras candidatas (quatro por template). Não atribui aprovação, vigência nem implementação ao template. Os 14 contratos JSON v0.2.0 agora vinculam `profile_content.authority_ref` à política candidata, preservam IDs, estrutura dos schemas, exemplos e IDs de testes. SEC-003-R04 e sua documentação de teste foram alinhados ao Medium+. Snapshots anteriores permanecem históricos; atualização de projeções de incidência, verificação de hashes e testes funcionais continuam pendentes. Commits: [50f631d2](https://github.com/IndiciumFIN/agents-cko/commit/50f631d2e00f09f4158e923adf7c6fb6275e987e) e [a4f553f5](https://github.com/IndiciumFIN/agents-cko/commit/a4f553f5bea2536779d8aaeb2ed4b593e0ea63d2).

| Template de origem | Política de autoridade candidata |
|---|---|
| AGCKO-AUD-003 | [AGCKO-GOV-001](AGCKO-GOV-001_POLITICA_VERSIONAMENTO.md) |
| AGCKO-CHG-002 | [AGCKO-GOV-001](AGCKO-GOV-001_POLITICA_VERSIONAMENTO.md) |
| AGCKO-EVL-002 | [AGCKO-GOV-001](AGCKO-GOV-001_POLITICA_VERSIONAMENTO.md) |
| AGCKO-HUM-002 | [AGCKO-AGT-003](AGCKO-AGT-003_POLITICA_AUTONOMIA_AGENTES.md) |
| AGCKO-IAM-003 | [AGCKO-AGT-003](AGCKO-AGT-003_POLITICA_AUTONOMIA_AGENTES.md) |
| AGCKO-INC-001 | [AGCKO-GOV-002](AGCKO-GOV-002_POLITICA_IA.md) |
| AGCKO-MDL-002 | [AGCKO-GOV-002](AGCKO-GOV-002_POLITICA_IA.md) |
| AGCKO-OBS-004 | [AGCKO-GOV-002](AGCKO-GOV-002_POLITICA_IA.md) |
| AGCKO-PMT-002 | [AGCKO-GOV-002](AGCKO-GOV-002_POLITICA_IA.md) |
| AGCKO-MEM-001 | [AGCKO-DAT-021](AGCKO-DAT-021_POLITICA_GOVERNANCA_DADOS.md) |
| AGCKO-PRI-004 | [AGCKO-DAT-021](AGCKO-DAT-021_POLITICA_GOVERNANCA_DADOS.md) |
| AGCKO-RET-004 | [AGCKO-DAT-015](AGCKO-DAT-015_POLITICA_RETENCAO.md) |
| AGCKO-SEC-003 | [AGCKO-RSK-002](AGCKO-RSK-002_POLITICA_RISCOS_APETITE.md) |
| AGCKO-SUP-001 | [AGCKO-RSK-002](AGCKO-RSK-002_POLITICA_RISCOS_APETITE.md) |

## Aquisição normativa R17–R22 — proposta

[AGCKO-GOV-NRM-001](normative-r17/AGCKO-GOV-NRM-001_REGISTRO_AQUISICAO.md) é uma proposta especializada em identidade, proveniência, aquisição e interoperabilidade normativa, em HOLD. Interpretá-la em conjunto com SRC-001 (fontes), LIC-001 (direitos por ação/finalidade), DAT-021 (governança de dados), DAT-015 (custódia), TPL-STD-001 (contratos derivados) e RSK-002 (Medium+). Em conflito ou falta de decisão independente, manter HOLD/BLOCK; testes sintéticos não concedem direitos. Não há promoção canônica ou vigência por merge.

## Identidade de candidatos e evidências

Os 14 modelos POL v0.2.0 e suas 56 regras são vinculados por SHA-256 e Git blob no overlay `candidate_policy_source_reconciliation` do [registro de reorganização](../management/repository-reorganization.json). O manifesto de release anterior conserva as identidades e hashes v0.1.0; não é substituído por hashes da árvore ativa. Os consumidores usam o caminho atual resolvido, rejeitam deriva e mantêm a equivalência semântica e a homologação em HOLD. A regressão da CI permanece pendente.
