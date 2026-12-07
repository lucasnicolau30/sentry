# interface so diz e2e quando rodou no navegador

A dimensão interface e fluxo de usuário do relatório chamava de evidência de execução e2e todo caso de camada frontend, mesmo quando o teste rodava em jsdom, sem navegador (visto no HealthLink: 14 testes de jsdom viraram evidência e2e). Só pode dizer e2e o caso que rodou na suíte de navegador declarada em [e2e]; os outros são ditos teste de componente, sem navegador.
