# Referenciais normativos

Registro consolidado: [AGCKO-NOR-009](AGCKO-NOR-009_RECONCILIACAO_REFERENCIAIS.json). Contém 43 grupos, 609 registros não vazios com bytes históricos verificáveis e referências ao inventário de fontes AGCKO-SRC-002, registro de direitos AGCKO-LIC-003 e requisitos AGCKO-REQ-001. As 164 estruturas de zero byte foram desativadas conforme [AGCKO-HIS-005 no Git histórico](https://github.com/IndiciumFIN/agents-cko/blob/1896ae0e6e62d15d881c4d8bc8d530c61f439d6a/history/legacy/AGCKO-HIS-005_DESATIVACAO_ARQUIVOS_VAZIOS.json).

O acervo original é preservado no histórico Git e no [manifesto de migração](https://github.com/IndiciumFIN/agents-cko/blob/1896ae0e6e62d15d881c4d8bc8d530c61f439d6a/history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json); não existem cópias físicas concorrentes em legacy/. Os dados históricos, inclusive CAAT, IPE, exposição, direitos e testes, não constituem aprovação atual ou autorização de redistribuição. Os cinco objetos de fonte restritos continuam HOLD conforme [AGCKO-HIS-004 no Git histórico](https://github.com/IndiciumFIN/agents-cko/blob/1896ae0e6e62d15d881c4d8bc8d530c61f439d6a/history/legacy/AGCKO-HIS-004_OBSERVACAO_DIREITOS_LEGADO.json). As dez regras derivadas UCUM/ABNT são candidatas, não requisitos homologados. A incorporação de 30 fontes ao cadastro definitivo e a verificação de edição, aplicabilidade, direitos e implementação permanecem pendentes.

## Fontes de referência

- [NOR-001 — referencial técnico](AGCKO-NOR-001_REFERENCIAL_TECNICO.md): critérios de derivação e consolidação de segurança de engenharia.
- [NOR-010 — perfis de segurança](AGCKO-NOR-010_PERFIS_NORMATIVOS_SEGURANCA.json): registro estruturado com nove perfis, não certificação.
- [SRC-002 — inventário de fontes](AGCKO-SRC-002_INVENTARIO_FONTES.csv): cadastro a reconciliar com as referências complementares.
- [Políticas internas](../policies/README.md) e [templates](../templates/): regras próprias e contratos derivados, sem duplicar o referencial.

A pasta history/ foi excluída da árvore ativa; referências históricas usam commit fixo, sem recriar arquivos. Nenhuma alteração na branch normativa separada ou na versão zero.

## Implementação externa de referência — CVSS 4.0

O código JavaScript original da FIRST está em [scripts/cvss4/](../scripts/cvss4/), separado dos referenciais documentais. A [licença](../.github/administration/cvss4/LICENSE) e o [registro de proveniência](../.github/administration/cvss4/PROVENANCE.json) estão na administração de engenharia. O adaptador próprio fica em [scripts/normative_cvss.py](../scripts/normative_cvss.py); testes em [tests/test_normative_integration.py](../tests/test_normative_integration.py). Os sete arquivos de origem foram preservados sem modificação. O cálculo é diagnóstico, não certificação, aprovação de licença ou autorização operacional; as decisões existentes e o Medium+ permanecem intactos.
