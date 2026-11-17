# App local com certificado proprio

Apps de desenvolvimento costumam rodar em https com certificado autoassinado (o HealthLink, por exemplo). Hoje o training, o manual e o init --app-url recusam esse app: o urlopen falha na verificacao do certificado e o Playwright aborta com ERR_CERT_AUTHORITY_INVALID. O Sentry so fala com o app que o proprio roteiro ou o usuario aponta, e esse app e local, entao deve aceitar o certificado autoassinado.
