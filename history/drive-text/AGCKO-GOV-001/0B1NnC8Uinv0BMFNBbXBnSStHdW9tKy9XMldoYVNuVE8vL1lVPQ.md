# Agents-CKO — Política de identidade e versionamento

ID: AGCKO-GOV-001 | Versão: 0.2.0 | Data: 2026-12-05 | Estado: DRAFT_INTERNAL — não homologado

## Regra central
Um artefato lógico = um identificador permanente = um arquivo canônico no Drive. Não criar arquivos separados com sufixos v2, final, final2, revisado, cópia ou datas para representar versões. Atualizar o mesmo ID usando revisões nativas do Drive ou edição do documento nativo. Não usar upload de novo arquivo para atualizar um arquivo existente.

## Metadados obrigatórios
ID, título estável, versão semântica MAJOR.MINOR.PATCH, data, estado, responsável, revisor, aprovador, origem, classificação de acesso, motivo da mudança, referências normativas e evidências. Registrar histórico de mudanças e revisão do Drive; manter versões de referência quando o provedor permitir e registrar política de retenção. Uma pasta de releases guarda manifestos e registros, não cópias redundantes de documentos.

## Deduplicação e fontes
Verificar ID, nome, edição e hash antes de criar arquivo; pesquisar acervos existentes e vincular a referência canônica, sem copiar, mover, excluir ou alterar compartilhamento de fontes anteriores. Edições normativas diferentes são entidades distintas, não duplicatas. Materiais protegidos permanecem em acesso autorizado; hash e metadados não conferem licença. Se não houver acesso autorizado, registrar HOLD_SOURCE para a alegação dependente de texto não verificado ou HOLD_LICENSE/HOLD_RIGHTS para uso não autorizado. Para derivação interna E5 baseada em metadados permitidos, registrar NOT_ASSESSED_FULL_TEXT; a ausência de texto integral não bloqueia por si só esse escopo. Não inserir textos protegidos em banco ou ferramenta de IA sem permissão adequada.

## Revisões e formatos
Versões anteriores devem ser recuperáveis via histórico do mesmo arquivo; se houver risco de expiração, aplicar retenção de revisão quando suportada. DOCX, PDF, HTML e SQL, quando efetivamente necessários, são representações/artefatos distintos vinculados a uma fonte canônica, não versões paralelas editáveis. Gerar exportações sob demanda. Contratos e templates compartilham identificador de versão e rastreabilidade; não manter fontes concorrentes.

## Controle de mudança
Buscar arquivo existente → confirmar ID e versão atual → revisar alteração → atualizar em lugar → verificar leitura e revisão → registrar mudança, aprovação e hash quando viável. Não criar segunda cópia em caso de falha. Bloquear homologação se revisão, fonte ou evidência estiver indisponível.

## Hierarquia e competência documental
Referência de escopo: AGCKO-PMO-001 v0.2.0 e AGCKO-CMP-001 v0.1.0. Governança mantém plano, políticas, normas/padrões, referenciais, procedimentos, instruções, especificações, templates e relatórios. Pastas de domínio mantêm somente respectivos artefatos técnicos e registros: fontes, direitos, requisitos, matrizes, contratos, modelagem, políticas executáveis, testes, evidências, homologação, releases e histórico. Não duplicar conteúdos entre domínios.

## Identidade e nomenclatura
Convenção `AGCKO-DOM[-SUBTIPO]-NNN_DESCRICAO.ext`. ID lógico e ID do arquivo Drive permanecem estáveis; versão consta no conteúdo e no registro de revisões, nunca no nome canônico. O catálogo mestre deve reservar IDs antes da criação, validar unicidade e mapear aliases históricos e referências de pesquisa. GOV-001 é esta política, GOV-002 candidato reservado à política de IA; DAT-001 é padrão estrutural, DAT-002 contrato de coluna, DAT-007 candidato ao dicionário; SRC-002 inventário. Identificadores ORG/PRJ/OPS/RET e IDs de linhas de fontes/requisitos não são identificadores de arquivo.

## Controle documental obrigatório
Registrar tipo, título, finalidade, escopo/aplicabilidade, proprietário funcional, elaborador, revisor, aprovador, classificação, versão, estado, data, vigência/revisão, retenção, fontes e licenças, dependências, requisitos, evidências, motivo e histórico de mudança. Campos inaplicáveis exigem justificativa; pendências de designação não equivalem a aprovação. O padrão mestre e os perfis por tipo são definidos em AGCKO-TPL-STD-001. O catálogo e o contrato executável de metadados ainda devem ser implementados.

## Regras de aceite de versão
Revisão no mesmo ID; leitura posterior e verificação de hash dos bytes recuperados; registrar ID de revisão, versão e caminho no manifesto. Não incluir hash autorreferente do manifesto. Confirmar retenção de revisões separadamente. Revisão técnica e homologação independente permanecem pendentes.

## Histórico
- 0.1.0: política de identidade e versionamento inicial.
- 0.2.0 (2026-12-05): formalização da competência documental, convenção de nomes, reservas de IDs, critérios de controle e distinção entre bloqueio de alegações e desenvolvimento permitido.
