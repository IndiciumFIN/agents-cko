# R19 — rotas de aquisição e envelope de resposta

Staging / HOLD. A auditoria privada de R19 verificou 210 fontes, 13 métodos, 8 canais e 18 perfis de licença, 1.260 direitos (669 HOLD, 591 BLOCK), com 16 verificações aprovadas. Zero fontes autorizadas e zero aquisições externas automatizadas. As 59 pendências documentais permanecem abertas.

Documentação pública reconsultada: https://datatracker.ietf.org/api/ ; https://api-portal.iso.org/terms ; https://www.w3.org/api/ ; https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api ; https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication/ . Não constitui autorização de aquisição. NIST/OMG/Supabase: observações herdadas R11; não chamadas nesta rodada.

Piloto sintético, sem rede: rota fixa, GET, status, 429 e intervalo limitado, validação de conteúdo e tamanho, JSON com rejeição de duplicidades e não finitos, SHA-256 bruto e bloqueio de paginação. Quatro métodos de teste novos, 23 subcasos de respostas inválidas e cinco subcasos de retry inválido; quatro testes R18 reexecutados. Não é cliente HTTP, não valida DNS/TLS, cache ou paginação real; flag de fixture não é autorização de produção. O workflow da R18 já inclui a descoberta desses testes.

Custódia privada: commit be3f49dc0e0d68ba58cb1bb5422409fe2c00e501, tag v0.0.0-r19, 219 arquivos versionados.
- agents-cko-normative-R19.bundle SHA-256: c4195df4b3e24a473405eaafb295041ed6f653bf4ea3198e78ac651804f93f6c
- agents-cko-normative-R19.zip SHA-256: 5511b20ec902be00ac1a6b2fc56e6bd93f3e044d17aee7baee708fc928c78f5e

Não publicar corpus restrito, alterar baseline ou promover registros. Próximo gate R20: decisão de direitos por artefato e finalidade, sem aprovação presumida.
