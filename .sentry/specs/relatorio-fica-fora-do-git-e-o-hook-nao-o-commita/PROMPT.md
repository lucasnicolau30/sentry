# relatorio fica fora do git e o hook nao o commita

O hook instalado por sentry hook install adicionava .sentry/reports ao commit, e o sentry init deixava o latest-*.md fora do .gitignore para versioná-lo. No HealthLink, cada commit levava o relatório junto. Veredito no PR não é objetivo do produto. O hook deixa de adicionar o relatório, e o init passa a ignorar a pasta de relatórios inteira; quem quiser versionar o relatório atual escreve !.sentry/reports/latest-*.md no .gitignore, e o init respeita.
