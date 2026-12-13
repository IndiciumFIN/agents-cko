# AGCKO-NOR-008 — Referencial de dados e metamodelos

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-NOR-008 |
| Versão | 0.2.0 |
| Emissão / revisão | 2026-12-05 |
| Tipo documental | Referencial técnico |
| Estado documental | DRAFT_INTERNAL |
| Aprovação / vigência | PENDING / NOT_EFFECTIVE; datas nulas |
| Implementação / conformidade | NOT_DEMONSTRATED / NOT_ASSESSED |
| Proprietário funcional | Arquitetura de dados; titular a designar |
| Elaboração / revisão / aprovação | Assistência de IA; responsáveis humanos segregados a designar |
| Classificação | Uso interno proposto |
| Objetivo e escopo | Relacionar fontes a entregáveis, sem reproduzir textos pagos ou equiparar frameworks. |
| Referências | ISO/IEC 11179-1/-3/-35, ISO/IEC 25012, DAMA-DMBOK, OMG CWM, PostgreSQL (E2/TECH); E5 interno, ISO integral não avaliada |
| Revisão | Mudança material, incidente ou referência; cadência a aprovar |
| Retenção e direitos | GOV-001 / DAT-015 / LIC-001; decisões por finalidade |

| Fonte | Escopo confirmado / aplicação interna | Limitação |
|---|---|---|
| ISO/IEC 11179-1:2023 https://www.iso.org/standard/78914.html; -3:2023 https://www.iso.org/standard/78915.html; -35:2023 https://www.iso.org/standard/81727.html | Registro de metadados, modelos e metamodelos; DAT-001/007 | E2; texto integral não avaliado |
| ISO/IEC 25012:2008 https://www.iso.org/standard/35736.html | Modelo geral de qualidade de dados estruturados; DAT-022 | Metas internas, não percentuais ISO |
| DAMA-DMBOK https://dama.org/learning-resources/dama-data-management-body-of-knowledge-dmbok/ | Disciplinas de gestão de dados; DAT-021 | Publicação protegida; E2 |
| ISO/IEC 9075 (partes no SRC-002) | SQL; DAT-005 | PostgreSQL tem extensões; não alegar conformidade integral |
| OMG CWM 1.1 https://www.omg.org/spec/CWM/ | Metamodelo de warehouse e intercâmbio | Aplicabilidade analítica a decidir; direitos por uso |
| OMG IMM https://www.omg.org/public_schedule/ | Proposta/RFP identificada; status normativo definitivo não confirmado | HOLD_SOURCE; não tratar como norma publicada |
| DCAT 3 https://www.w3.org/TR/vocab-dcat-3/; Dublin Core https://www.dublincore.org/ | Catálogo e metadados descritivos | Metadados não substituem constraints |
| PostgreSQL https://www.postgresql.org/docs/17/catalogs.html | Catálogos, constraints, políticas RLS; DAT-023 | Versão alvo a aprovar; teste físico pendente |

Data Vault, Kimball, MEG, RACI e RIFC mencionados no pacote são candidatos metodológicos, não exigências ISO. Avaliar finalidade, fonte e direitos antes de registro de requisitos; não impor modelos analíticos ao núcleo transacional. SRC-002 é inventário único.

## Aceite e histórico
G01–G10; revisão independente e comprovação por evidência antes de aprovação. 0.1.0: recebido; 0.2.0: revisão e integração controlada; não vigente.
