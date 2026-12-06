# Política de segurança — Agents-CKO

## Escopo
Projeto em desenvolvimento. A baseline e os candidatos não são versões homologadas nem destinados a produção. Nenhuma garantia de suporte a versões antigas é assumida.

## Comunicação responsável
Use a aba Security > Advisories > Report a vulnerability se a comunicação privada estiver habilitada. Se não estiver, abra uma issue solicitando um canal privado, sem descrever a vulnerabilidade. Não publique segredos, dados pessoais, evidências restritas, exploits ou conteúdos normativos licenciados. Não inclua dados reais em testes.

## Triagem e correção
Registre privadamente alcance, versão/SHA, reprodução mínima segura, impacto e evidências. Revogue credenciais expostas; preserve evidências restritas; classifique risco; corrija em branch isolada; execute CI e revisão independente. A divulgação exige coordenação e aprovação. Não se promete SLA nem recompensa sem decisão formal.

## Cadeia de suprimentos
Use permissões mínimas, referências de dependências verificáveis, testes de regressão e análise de alterações. Nunca execute código de PR não confiável com segredos privilegiados. Mantenha os quatro arquivos normativos externos em HOLD e dados privados fora do Git público.

A ativação de private vulnerability reporting, secret scanning, push protection e CodeQL depende de verificação administrativa; este documento não confirma essa ativação.
