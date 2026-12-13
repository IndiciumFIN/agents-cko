# Encerramento da engenharia — matriz histórica de escopo

PASS_SCOPE não equivale a homologação. A tabela abaixo é uma observação histórica da rc.31/32, não o estado corrente da engenharia. CI 47619265556: 13/16 jobs aprovados, dois rebuilds e fechamento FAIL. O acompanhamento atual consta no [backlog de execução](../management/AGCKO-PMO-003_BACKLOG_EXECUCAO.json) e no [backlog mestre](../management/AGCKO-PMO-002_BACKLOG_MESTRE_F01_F17.json); resultados devem ser confirmados em evidência da execução exata.

| ID | Frente | Status | Evidência | Pendência |
|---|---|---|---|---|
| GH-01 | Git/versionamento | PASS_SCOPE | Commits e histórico verificados; reversão sintética CI 47615958919 | Assinatura de commits/tags e regras administrativas separadas |
| GH-02 | CI | PASS_SCOPE | Sete jobs PASS CI 47616807562; fechamento candidato rc.27 | Manter gate e revalidação a cada commit |
| GH-03 | PR/Issues | PASS_SCOPE | PRs históricas integradas; Issue 3 | Revisão humana independente nas mudanças críticas |
| GH-04 | Dev Containers | PARTIAL | Bootstrap real por digest CI 47616528975 | Lifecycle e feature CLI |
| GH-05 | CLI | PARTIAL | gh attestation verify aprovado CI 47615402806 | CLI local e fluxos autenticados de administração |
| GH-06 | Proteção | HOLD_ADMIN | main protected=false na consulta desta rodada | Rulesets, checks obrigatórios, revisão, no force push/delete |
| GH-07 | Segurança | PARTIAL | OPA 35/35 e zero ocorrências revalidados rc.30; rc.31 rebuilds sem identidade reconciliada | Corrigir identidade Grype, prontidão PostgreSQL, remediar duas imagens, triagem e secret scanning |
| GH-08 | Evidências | PASS_SCOPE | Relatórios e pacote aprovados CI 47615670496 | Retenção permanente autorizada |
| GH-09 | Supply chain | PARTIAL | OPA 1.23.0-static validado CI 47618845916 | CVEs das outras imagens, SBOM global e feature CLI |
| GH-10 | Attestations | PASS_SCOPE | Quatro sujeitos verificados CI 47615402806 | Assinatura de commits/tags não demonstrada |
| GH-11 | Release/rollback | PARTIAL | Pacote CI 47615670496; rollback sintético CI 47615958919 | Tags/releases, retenção e rollback de produto sujeitos a autorização |
| GH-12 | Projects/Packages | HOLD | Não demonstrado | Backlog, registry, escopo e custos; não provisionar |
| GH-13 | CD/ambientes | HOLD | CI separada de CD | Ambientes protegidos e promoção autorizada; sem produção |
| GH-14 | Codespaces | PARTIAL | Bootstrap por digest CI 47616528975 | Cota, provisionamento e teste lifecycle autorizado |
