# Evolução v0.1.0 — rodada integrada

Baseline imutável: [Versão Zero](VERSION_ZERO.md). Candidato v0.1.0-alpha.1. Esta rodada não reabre a migração nem altera versões internas dos artefatos. As nove frentes são tratadas como evolução, não como pré-requisitos para a versão zero.

| Frente | Entrega ou dependência efetiva |
|---|---|
| A05 | Evidências CI preservadas; bytes das imagens, risco, licenças e adoção por digest permanecem sujeitos à revisão. |
| A06 | Administração autorizada anteriormente; integração não oferece escrita administrativa. |
| B01 | Cinco objetos restritos excluídos; direitos dependem de decisão independente. |
| B03 | Contratos semânticos mantidos; titularidade e equivalência precisam de aprovação. |
| B04 | Ensaio nativo passa pela interface de transporte, sem migração de produção. |
| B05 | Referência exata de regra, chave e resolução confiável antes do recibo. |
| B06 | Adaptador JSON/WSGI, sem listener, TLS, IdP real, execução de ferramentas ou despacho. |
| C01 | Treze métodos de regressão e duas suítes nativas ligados ao adaptador; CI e revisão independente pendentes. |
| C02 | Release operacional depende dos controles de segurança e homologação; sem tag ou deploy. |

B02 segue diferido conforme decisão do proprietário. A01–A04 permanecem tecnicamente encerrados.

## Interface candidata

`POST /v1/observations`, conteúdo `application/json`, corpo UTF-8 de até 16384 bytes, envelope assinado existente. Campos duplicados, valores JSON não finitos, chaves inválidas, aliases e contexto fornecido pelo cliente são rejeitados. O servidor injeta dependências confiáveis. O adaptador WSGI não abre porta; nenhum serviço é provisionado. Respostas 200 (observação registrada, HOLD), 409 (replay), 401 (autenticação), 422 (evidência ou escopo), 400/413/415 (transporte), 503 (dependência indisponível); nunca autorização ou despacho.

O teste local de unidade usa fixtures descartáveis. A CI executa o fluxo integrado com SQLite, PostgreSQL e OPA. O transporte não comprova TLS, identidade produtiva, semântica ou aprovação independente. Nenhuma credencial real deve entrar em código, log ou CI.
