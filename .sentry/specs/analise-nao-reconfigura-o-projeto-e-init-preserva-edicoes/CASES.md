# Análise não reconfigura o projeto e init preserva edições

## Prompt

da um expmplo pratico aq e parte pra correção (o run nao deve rodar o init escondido, e o init nao deve apagar o que o usuario escreveu)

## Campos

- **arquivos_do_projeto**: arquivo — `AGENT-SENTRY.md`, skill, `.gitignore`, `brand.md` e `sentry.toml`

## Caso: analise nao altera o guia nem a skill editados

- **Requisito:** o run não roda o init escondido
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** arquivos_do_projeto/editados
- **Dado:** um projeto inicializado em que o usuário escreveu no guia e na skill
- **Quando:** `sentry run`, `sentry review` e `sentry status` rodam
- **Então:** o texto do usuário continua nos dois arquivos
- **Entrada:** `arquivos_do_projeto = guia e skill editados`

## Caso: analise em projeto sem init nao cria arquivos de configuracao

- **Requisito:** a análise cria só o que precisa para guardar o resultado
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** arquivos_do_projeto/ausentes
- **Dado:** um repositório que nunca rodou `sentry init`
- **Quando:** a análise roda
- **Então:** não nascem `AGENT-SENTRY.md`, skill, `sentry.toml`, `brand.md` nem `.gitignore` na raiz
- **Entrada:** `arquivos_do_projeto = (nenhum)`

## Caso: estado local de projeto sem init fica fora do git

- **Requisito:** sem mexer no gitignore da raiz, o banco e as execuções não vão para o Git
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** arquivos_do_projeto/ausentes
- **Dado:** um repositório que nunca rodou `sentry init`
- **Quando:** a análise roda
- **Então:** o Git ignora o banco, as execuções e os relatórios por identificador, e continua vendo o `latest-*.md`
- **Entrada:** `arquivos_do_projeto = (nenhum)`

## Caso: init preserva o arquivo editado e avisa

- **Requisito:** o init não apaga o que o usuário escreveu
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** arquivos_do_projeto/editados
- **Dado:** um projeto inicializado em que o usuário escreveu no guia e na skill
- **Quando:** `sentry init` roda de novo
- **Então:** os dois arquivos continuam como o usuário deixou, e a saída diz quais foram mantidos e como pegar a versão nova
- **Entrada:** `arquivos_do_projeto = guia e skill editados`

## Caso: init atualiza o arquivo que o sentry gravou e ninguem mexeu

- **Requisito:** quem não editou continua recebendo a versão nova
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** arquivos_do_projeto/desatualizados
- **Dado:** um guia gravado por uma versão anterior do Sentry, sem edição
- **Quando:** `sentry init` roda
- **Então:** o guia passa a ter o conteúdo atual
- **Entrada:** `arquivos_do_projeto = guia antigo registrado`

## Caso: init preserva arquivo diferente sem registro

- **Requisito:** sem saber se foi editado, o init não sobrescreve
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** arquivos_do_projeto/sem-registro
- **Dado:** um guia diferente do atual e nenhum registro do que o Sentry gravou
- **Quando:** `sentry init` roda
- **Então:** o guia não muda; apagado o arquivo, o `init` grava a versão atual
- **Entrada:** `arquivos_do_projeto = guia sem registro`

## Caso: analise avisa que o guia esta diferente sem alterar

- **Requisito:** quem está com o guia diferente fica sabendo
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** arquivos_do_projeto/desatualizados
- **Dado:** um guia diferente da versão instalada
- **Quando:** `sentry status --json` roda
- **Então:** a saída de erro cita o arquivo e o `sentry init`, o arquivo não muda e o JSON da saída continua limpo
- **Entrada:** `arquivos_do_projeto = guia diferente`

## Caso: fotos do manual ficam fora do git mesmo sem init

- **Requisito:** as fotos continuam protegidas sem a análise mexer no gitignore
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** arquivos_do_projeto/ausentes
- **Dado:** um repositório sem `sentry init`
- **Quando:** as fotos de um módulo são tiradas
- **Então:** o Git ignora as fotos; quem escreveu `!.sentry/manual/fotos/` no `.gitignore` não ganha a proteção
- **Entrada:** `arquivos_do_projeto = (nenhum)`

## Caso: pasta de skill invalida nao derruba a analise

- **Requisito:** o aviso sobre os arquivos de agente não pode impedir a análise
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** arquivos_do_projeto/configuracao-invalida
- **Dado:** um `sentry.toml` que declara uma pasta de skill fora do projeto
- **Quando:** `sentry status` roda
- **Então:** a análise vai até o veredito, sem aviso sobre os arquivos de agente; quem recusa a pasta é o `init`
- **Entrada:** `arquivos_do_projeto = pasta de skill inválida`

## Caso: o aviso do init manda guardar o texto antes de apagar

- **Requisito:** a pessoa não pode perder o que escreveu ao seguir o aviso
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** arquivos_do_projeto/comunicacao
- **Dado:** um guia editado pelo usuário
- **Quando:** `sentry init` roda
- **Então:** o aviso vem em três linhas: o que foi mantido, o motivo, e como atualizar, mandando guardar o que quiser manter antes de apagar; o checklist não diz que gravou o arquivo mantido
- **Entrada:** `arquivos_do_projeto = guia editado`

## Caso: o registro explica para que serve

- **Requisito:** quem abrir o arquivo entende que não precisa editar
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** arquivos_do_projeto/comunicacao
- **Dado:** um projeto novo
- **Quando:** `sentry init` roda
- **Então:** a primeira chave do `generated.json` é `_sobre`, que diz que o arquivo é do Sentry, não precisa de edição e convém versionar
- **Entrada:** `arquivos_do_projeto = projeto novo`

## Caso: a documentacao do site conta a regra do init

- **Requisito:** a documentação do site diz como o init trata edições
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** arquivos_do_projeto/comunicacao
- **Dado:** a página de documentação
- **Quando:** o texto em português e em inglês é lido
- **Então:** os dois idiomas dizem que o `init` mantém a skill e o guia editados, como atualizar e que as análises não rodam o `init`
- **Entrada:** `arquivos_do_projeto = documentação do site`
