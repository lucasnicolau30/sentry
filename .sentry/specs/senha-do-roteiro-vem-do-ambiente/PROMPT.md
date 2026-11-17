# Senha do roteiro vem do ambiente

Decisao de seguranca do Lucas: o Sentry nao pode ser culpado de vazamento de senha. Com o login em todo video de treinamento, a senha nao pode ficar escrita no roteiro (.sentry/training/<modulo>.json). O valor de um passo 'digitar' aceita ${NOME}: o Sentry le NOME do ambiente do processo ou, se faltar, do .env do projeto, so na hora de gravar. O sentry check recusa senha escrita a mao num campo de senha e avisa quando a variavel nao existe. A senha nunca e impressa, nem em erro.
