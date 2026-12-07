# cobertura alterada enxerga ramo nao percorrido

A cobertura alterada vinha por linha: num arquivo com linhas gigantes (o App.tsx do HealthLink, com o JSX do painel inteiro na linha 940) a linha conta como executada mesmo quando o clique do botão nunca roda, e a cobertura alterada marcava 100%. O lcov traz os ramos (BRDA). Linha executada com algum ramo nunca percorrido passa a contar como não executada na cobertura alterada, nos caminhos de erro e nas lacunas. A cobertura global e a por arquivo continuam por linha.
