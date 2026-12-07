# o sentry instala o hook de commit

O Sentry não instala o hook de commit sozinho: sem ele nada obriga a rodar a análise antes do commit, e uma regressão passou no HealthLink sem ninguém ver. Criar o comando sentry hook install, que cria o pre-commit chamando sentry review, sem apagar hook de outra pessoa; sentry hook remove; e --ci, que cria um modelo de workflow do GitHub.
