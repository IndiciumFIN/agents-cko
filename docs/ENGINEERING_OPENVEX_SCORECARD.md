# COR-06 / COR-10 / COR-13 — evidência normativa

CI 49108991391: 17/18 jobs PASS, closure FAIL. APK 45/46, APT 0/130; lifecycle PASS_SCOPE. Ubuntu 265 matches, 114 CVEs; nenhuma dispensa.

[OpenVEX 0.2.0](https://github.com/openvex/spec/blob/main/OPENVEX-SPEC.md): emite apenas under_investigation por CVE e arquivo candidato identificado por SHA-256. Mantém contabilização de ocorrências não-CVE em evidência complementar; não é VEX de exclusão, não altera Grype ou gates. Aderência estrutural testada localmente, validação externa de schema ainda pendente.

[OpenSSF Scorecard](https://github.com/ossf/scorecard): job oficial CLI v5.7.0; arquivo linux amd64 fixado pelo digest SHA-256 observado na API GitHub releases. Não equivale a verificação independente da assinatura upstream; não publica resultado no serviço Scorecard. Usa token de leitura, sem PAT; checks inacessíveis permanecem -1. Se HEAD mudar durante a consulta, rejeita resultado de commit divergente. Preserva score original e não confunde nota com certificação.

APT: hipótese de falha do sandbox _apt por falta de SETUID/SETGID/CHOWN. Concede apenas essas capabilities em container descartável, sem outras capacidades e com no-new-privileges; não usa repositório inseguro nem desliga autenticação. Acrescenta diagnóstico agregado sem registrar stderr bruto. A causa e resultado dependem da CI. Lock original, snapshots, assinatura upstream, revisão independente e homologação permanecem pendentes.
