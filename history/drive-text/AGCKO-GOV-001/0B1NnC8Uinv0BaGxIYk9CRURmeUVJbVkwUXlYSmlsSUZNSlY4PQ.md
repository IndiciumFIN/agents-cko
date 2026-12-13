# Agents-CKO — Política de identidade e versionamento

ID: AGCKO-GOV-001 | Versão: 0.1.0 | Data: 2026-12-05 | Estado: DRAFT

## Regra central
Um artefato lógico = um identificador permanente = um arquivo canônico no Drive. Não criar arquivos separados com sufixos v2, final, final2, revisado, cópia ou datas para representar versões. Atualizar o mesmo ID usando revisões nativas do Drive ou edição do documento nativo. Não usar upload de novo arquivo para atualizar um arquivo existente.

## Metadados obrigatórios
ID, título estável, versão semântica MAJOR.MINOR.PATCH, data, estado, responsável, revisor, aprovador, origem, classificação de acesso, motivo da mudança, referências normativas e evidências. Registrar histórico de mudanças e revisão do Drive; manter versões de referência quando o provedor permitir e registrar política de retenção. Uma pasta de releases guarda manifestos e registros, não cópias redundantes de documentos.

## Deduplicação e fontes
Verificar ID, nome, edição e hash antes de criar arquivo; pesquisar acervos existentes e vincular a referência canônica, sem copiar, mover, excluir ou alterar compartilhamento de fontes anteriores. Edições normativas diferentes são entidades distintas, não duplicatas. Materiais protegidos permanecem em acesso autorizado; hash e metadados não conferem licença. Se não houver acesso autorizado, registrar HOLD_SOURCE ou HOLD_LICENSE. Não inserir textos protegidos em banco ou ferramenta de IA sem permissão adequada.

## Revisões e formatos
Versões anteriores devem ser recuperáveis via histórico do mesmo arquivo; se houver risco de expiração, aplicar retenção de revisão quando suportada. DOCX, PDF, HTML e SQL, quando efetivamente necessários, são representações/artefatos distintos vinculados a uma fonte canônica, não versões paralelas editáveis. Gerar exportações sob demanda. Contratos e templates compartilham identificador de versão e rastreabilidade; não manter fontes concorrentes.

## Controle de mudança
Buscar arquivo existente → confirmar ID e versão atual → revisar alteração → atualizar em lugar → verificar leitura e revisão → registrar mudança, aprovação e hash quando viável. Não criar segunda cópia em caso de falha. Bloquear homologação se revisão, fonte ou evidência estiver indisponível.
