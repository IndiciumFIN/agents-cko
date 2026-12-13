# R17 — Handoff normativo em branch paralela

Staging documental; não é release, aprovação de licença ou homologação.

A branch preserva a main e contém apenas documentação de engenharia original, contrato de projeção e manifesto de custódia. O corpus completo (planilhas, JSON de registros, fontes, arquivos históricos e evidências) permanece no bundle local R17, identificado pelos hashes em `templates/normative-r17/handoff.json`. A publicação integral exige repositório privado autorizado. Branches de repositório público não têm visibilidade independente.

## Estrutura
- `policies/normative-r17/AGCKO-GOV-NRM-001_REGISTRO_AQUISICAO.md`: política candidata, não vigente.
- `templates/normative-r17/sheet-projection.schema.json`: contrato JSON Schema de projeção; a origem é o Excel.
- `templates/normative-r17/handoff.json`: identidade da baseline privada, hashes e estados de autorização.
- `tests/pilots/normative-r17/convert_xlsx.py`: conversor experimental offline, sem aquisição externa. Usar exclusivamente entradas confiáveis e autorizadas.

## Gate de integração
Verificar a identidade e os hashes do bundle; resolver direitos por artefato, ação e finalidade; preservar aliases, versões e origem por célula; testar constraints e referências; manter bloqueios de segurança Medium+. Não promover registros candidatos, substituir UUIDs existentes, baixar fontes externas ou publicar o acervo restrito a partir desta branch. Aderência integral indeterminada. Sem merge automático.
