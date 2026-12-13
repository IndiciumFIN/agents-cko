# Política Medium+ — finalização sem adoção

Data 2026-12-13. Base b704635a82e02877f883551e93e9190be97bc49e. Pacote finalizacao-medium.zip SHA-256 b9e6594671ccf39a8eb5a1f54638e56d8e3d658474c5b0ae796f6e4b94905d22.

CI 49112227141: 16/19 jobs aprovados; os seis scans de referência/candidato passaram como execução. Dois rebuilds falharam na instalação com hashes da etapa OpenVEX, não no limiar de severidade. Usa-se agora setup-python 3.12 já revisado, verifica-se plataforma e mantêm-se hashes e índice PyPI explícito. Causa da incompatibilidade a confirmar na CI.

Novo critério P0-02: Critical, High e Medium bloqueiam tanto baseline quanto candidatos observados. Dados ausentes/inválidos, matches ignorados Medium+ ou de severidade desconhecida não produzem PASS. O campo medium_plus deriva dos dados reais do scanner, reconcilia população por severidade e hashes com a triagem histórica; não usa exemplos do ZIP. Não muda o contrato legado result (High/Critical) usado por exportação diagnóstica de evidência e ensaios; novo campo result_scope declara explicitamente esse limite. Manifestos de arquivo local são diagnostic_only; resultados de candidatos Medium+ não representam prontidão de adoção. Grype coleta evidências com fail-build=false e limiar medium; o gate formal em engineering-closure aplica bloqueio explícito após retenção, não confunde execução do scanner com aprovação de segurança.

Pins e versão zero inalterados. Sem publicação ou promoção de imagem, decisão de licença, aceitação de risco ou produção. Low/Negligible/Unknown observados não são bloqueantes deste limiar; continuam sujeitos a revisão residual. Resultados reais da próxima CI ainda pendentes.
