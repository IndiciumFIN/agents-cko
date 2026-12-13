# COR-08 / COR-10 — confiança na evidência

Baseline a3971e28b695ab290fbd5b4d815c8b0b74742c45. Referências: [GitHub CLI attestation verify](https://cli.github.com/manual/gh_attestation_verify), [GitHub artifact attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations), [SLSA v1.2 provenance](https://slsa.dev/spec/v1.2/build-provenance), [OpenVEX v0.2.0](https://github.com/openvex/spec).

COR-08: o workflow gerava atestados de proveniência e SBOM, mas a verificação explícita anterior selecionava apenas o predicado padrão de proveniência. A nova etapa exige também o predicado SPDX 2.3 com repositório, workflow, ref e commit vinculados, e compara o conteúdo JSON do predicado verificado com o SBOM exato e o digest do arquivo candidato. O módulo não verifica assinaturas isoladamente; depende da saída autenticada do CLI. Não confere assinatura upstream a pacotes apt/apk.

COR-10: a evidência residual e o relatório do fornecedor carregam agora execução e tentativa. A triagem rejeita combinações divergentes antes de consultar o fornecedor. Não converte observação de status em declaração VEX de não aplicabilidade. A investigação permanece HOLD, sem supressão de findings. Os resultados da reconciliação bidirecional do inventário passam a aparecer também na observação do encerramento.

A verificação de assinatura é candidata até a CI real. Nenhum nível SLSA, risco aceito, lock reproduzível, adoção de imagem ou aprovação formal é alegado.
