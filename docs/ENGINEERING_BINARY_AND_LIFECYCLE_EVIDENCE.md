# COR-06/07/14 — observações de binários e lifecycle

Base d5ad7dcc3639dd65205cfb7e50fae335a0fa191a; CI 49108048472 e 49108336656, ambas 17/18, lifecycle PASS e closure FAIL.

Referências: [Ubuntu apt-secure](https://manpages.ubuntu.com/manpages/noble/man8/apt-secure.8.html), [Ubuntu archive authentication](https://documentation.ubuntu.com/security/common-mistakes/deb-download-archive/), [Alpine APK](https://docs.alpinelinux.org/user-handbook/0.1a/Working/apk.html), [SLSA provenance](https://slsa.dev/spec/v1.2/build-provenance).

O job de remediação passa a tentar recuperar binários de versões instaladas exatas, em container descartável do candidato. Para APT, valida identidade dpkg e hash no índice atualizado autenticado; para APK, verifica assinatura e nome/versão do arquivo, sem afirmar arquitetura autenticada. Não instala pacotes, não altera a baseline, não publica binários. Evidências de ausência permanecem HOLD. A observação de repositório corrente não comprova que os bytes foram usados no build anterior nem fixa snapshot. As saídas possuem identidade de execução e hashes dos relatórios de origem.

P1-03 passa a reconciliar os lockfiles retidos com a evidência de lifecycle da mesma execução e tentativa. PASS_SCOPE não aprova adoção do lock oficial, revisão upstream ou Codespaces. COR-10 e COR-13 ainda pendentes; a aprovação independente não é automatizada. Nenhum gate de segurança é flexibilizado.
