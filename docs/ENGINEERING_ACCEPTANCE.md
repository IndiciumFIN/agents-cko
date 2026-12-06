# Encerramento da engenharia — matriz candidata rc.25

PASS_SCOPE confirma somente a funcionalidade exercitada, não homologação integral. PARTIAL e HOLD permanecem abertos. Critérios administrativos não podem ser substituídos por arquivos versionados. Não provisionar serviços pagos ou publicar release sem autorização.

| ID | Frente | Status | Evidência | Pendência |
|---|---|---|---|---|
| GH-01 | Git/versionamento | PASS_SCOPE | Commits e histórico verificados; reversão sintética CI 47615958919 | Assinatura de commits/tags e regras administrativas separadas |
| GH-02 | CI | PASS_SCOPE | Seis jobs PASS CI 47616226652 | Manter gate e revalidação a cada commit |
| GH-03 | PR/Issues | PASS_SCOPE | PRs históricas integradas; Issue 3 | Revisão humana independente nas mudanças críticas |
| GH-04 | Dev Containers | PARTIAL | Bootstrap real na imagem-base CI 47616226652; pin candidato | Lifecycle, feature CLI e reexecução por digest |
| GH-05 | CLI | PARTIAL | gh attestation verify aprovado CI 47615402806 | CLI local e fluxos autenticados de administração |
| GH-06 | Proteção | HOLD_ADMIN | main protected=false na consulta desta rodada | Rulesets, checks obrigatórios, revisão, no force push/delete |
| GH-07 | Segurança | PARTIAL | OSV seis pacotes PyPI aprovado CI 47615154241 | CodeQL, CVEs de imagens, secret scanning e revisão de alertas |
| GH-08 | Evidências | PASS_SCOPE | Relatórios e pacote aprovados CI 47615670496 | Retenção permanente autorizada |
| GH-09 | Supply chain | PARTIAL | Lock Python, ações e imagens de teste validados; CycloneDX parcial | SBOM global, feature CLI, runner e vulnerabilidades residuais |
| GH-10 | Attestations | PASS_SCOPE | Quatro sujeitos verificados CI 47615402806 | Assinatura de commits/tags não demonstrada |
| GH-11 | Release/rollback | PARTIAL | Pacote CI 47615670496; rollback sintético CI 47615958919 | Tags/releases, retenção e rollback de produto sujeitos a autorização |
| GH-12 | Projects/Packages | HOLD | Não demonstrado | Backlog, registry, escopo e custos; não provisionar |
| GH-13 | CD/ambientes | HOLD | CI separada de CD | Ambientes protegidos e promoção autorizada; sem produção |
| GH-14 | Codespaces | PARTIAL | Bootstrap base CI 47616226652 | Cota, provisionamento e teste lifecycle autorizado |

Registro estruturado: `audit/engineering-acceptance.json`. Base observada: `4dd78579b19724a19fd397d992852a2a8a82e9d6`, CI 47616226652. A rc.25 precisa de nova validação.
