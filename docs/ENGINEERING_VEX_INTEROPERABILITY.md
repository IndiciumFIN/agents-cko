# VEX01–VEX08 — registro de engenharia

Referencial técnico consolidado em [NOR-001](../normative/AGCKO-NOR-001_REFERENCIAL_TECNICO.md). Este registro preserva o contexto da rodada; não é nova fonte de requisitos.

Base 6d802013caffd8339c7d0482f0f7d3c9acc8b6eb. Contrato em [templates/vex-interoperability-contract.json](../templates/vex-interoperability-contract.json). Fontes oficiais fixadas: OpenVEX 0.2.0 commit 93139bd2c65390b504e47f82f11c50451289f93a; CycloneDX 1.6 commit 55343ba19dee1785acf1ce9191540d5fd7b590db. Apenas under_investigation → in_triage é automatizado; estados conclusivos não são convertidos. false_positive não é estado OpenVEX; justificativas são vocabulários distintos. Mapeamentos indicativos para revisão não constituem decisões.

VEX01 contrato; VEX02 validação de vocabulário; VEX03 preservação de bytes e hashes; VEX04 população exata de CVEs Medium, componentes e identidade do arquivo; VEX05 revalidação de ambos schemas fixados; VEX06 HOLD independente e nenhuma supressão; VEX07 testes adversariais, atestações do OpenVEX, CycloneDX, SBOM e relatório; VEX08 reconstituição e nova verificação de atestações no closure, sem alterar o gate Medium+.

N01–N15: integrações anteriores permanecem; a execução 49114510155 ainda estava em andamento na observação desta rodada. N03 OVAL apenas índice de definições, N04 OSV e referências USN, N06 CSAF sem documento autenticado e schemas CVSS, N07 CPE não equivalente automaticamente, N09 sem decisão conclusiva e N13 SCAP/XCCDF sem benchmark/evaluador aprovado. Estes pontos não são considerados concluídos pela interoperabilidade VEX.

Nenhuma alteração de pins de imagens, versão zero, autorização de adoção ou produção; não alimenta Grype com VEX para supressão. Evidência técnica somente após CI.
