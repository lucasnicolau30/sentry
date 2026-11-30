# mudanca so no site e julgada pelos testes de navegador

quando a mudanca for no site, o Sentry deve julgar pelos testes de navegador. Aprovar se os casos da mudanca tiverem teste ligado a eles, esses testes rodarem e passarem e nao houver outro problema. Se faltar um teste ou ele nao rodar, nao aprovar. O relatorio precisa dizer que a aprovacao veio dos casos testados no navegador, e nao da cobertura de linhas. A mudanca no site precisa ter uma spec propria, senao testes antigos passando aprovariam uma novidade que ninguem testou
