# M01–M10 — investigação Medium+ e reconciliação

Base 4d988322d48d40eb491b8c0d326dcf059a38661c. CI 49113273202: os dois rebuilds executaram e o schema oficial OpenVEX foi validado. PostgreSQL 3 Medium, Development 252 Medium, total 255 ocorrências. Scanner: 214 not-fixed, 38 wont-fix, 3 unknown. Para as 252 ocorrências Ubuntu, 193 status misto/pendente, 47 not-affected sujeitos a revisão, 9 dependentes de ESM e 3 na versão de correção declarada (rescan obrigatório). Repetições sem cache divergiram nos dois candidatos; APT 0/130 (permissão), APK 45/46. Nenhuma ocorrência dispensada.

- M01: população integral, vínculo manifesto/scan/SBOM, reconciliação de Medium+ e residual.
- M02: fix_state e versões reportadas, nunca evidência suficiente de disponibilidade de binário.
- M03: grafo SPDX dirigido por DEPENDS_ON e DEPENDENCY_OF; caminhos observados desde raízes explícitas da receita, sem inferir proveniência de instalação.
- M04: identidade de publicação revalidada e correspondência exata da população de observações Ubuntu, hashes registrados, reexecução da comparação de versões. Alpine sem parecer de aplicabilidade: HOLD.
- M05: fila integral por ocorrência agrupada, classificação conservadora e revisão independente pendente.
- M06: nenhuma atualização de receita autorizada sem insumos exatos, disponibilidade e compatibilidade verificadas. Sem alteração nesta rodada: HOLD.
- M07: reaproveita rebuild, SBOM, Grype e OpenVEX com schema fixado. Reconstitui conteúdo VEX e hashes.
- M08: fila real de licenças, sem aprovações automáticas: HOLD independente.
- M09: o agregador reconstitui o relatório usando arquivos originais da mesma tentativa; divergência FAIL.
- M10: exige FAIL do P0-02 e do encerramento formal enquanto persistir Medium nos candidatos. Nenhum pin, baseline, regra de aprovação ou autorização modificado.

Artefatos da execução de referência: candidato Development 16676027881, PostgreSQL 16675813295, residual Development 16675517835, residual PostgreSQL 16674974819, parecer Ubuntu 16675363963. Relatórios derivados não substituem verificação independente dos documentos de fornecedor ou homologação.
