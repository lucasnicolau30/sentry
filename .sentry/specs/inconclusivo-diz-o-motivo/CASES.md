# Inconclusivo diz o motivo

## Prompt

O veredito inconclusivo saía sem motivo, e uma mudança só de comentário, com testes passando, também dava inconclusivo. Agora o motivo aparece no relatório e no terminal, e mudança sem nada a medir, com testes rodando e passando, é aprovada. Sem os testes, ou sem nenhuma mudança, continua inconclusivo. O `sentry history` passa a chamar de variação o que antes aparecia como número solto.

## Caso: mudanca so de comentario com testes passando e aprovada

- **Requisito:** o veredito inconclusivo diz o motivo e só aparece quando falta evidência de verdade
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma mudança que só acrescenta comentário a um arquivo de código, com os testes rodando e passando
- **Quando:** a análise roda
- **Então:** o veredito é aprovado

## Caso: sem testes o veredito continua inconclusivo e diz por que

- **Requisito:** o veredito inconclusivo diz o motivo e só aparece quando falta evidência de verdade
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma mudança de código analisada sem rodar os testes
- **Quando:** a análise roda
- **Então:** o veredito é inconclusivo e o motivo diz que os testes não rodaram

## Caso: diff vazio continua inconclusivo

- **Requisito:** o veredito inconclusivo diz o motivo e só aparece quando falta evidência de verdade
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** nenhum arquivo alterado
- **Quando:** a análise roda com os testes
- **Então:** o veredito continua inconclusivo
- **Comportamento:** preservado

## Caso: o relatorio mostra o motivo do inconclusivo

- **Requisito:** o veredito inconclusivo diz o motivo e só aparece quando falta evidência de verdade
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um veredito inconclusivo sem achados
- **Quando:** o relatório é gerado
- **Então:** a linha do veredito traz o motivo

## Caso: o terminal mostra o motivo do inconclusivo

- **Requisito:** o veredito inconclusivo diz o motivo e só aparece quando falta evidência de verdade
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um veredito inconclusivo sem achados
- **Quando:** o `sentry run` termina
- **Então:** o terminal mostra uma linha com o motivo

## Caso: history diz variacao em vez de numero solto

- **Requisito:** o veredito inconclusivo diz o motivo e só aparece quando falta evidência de verdade
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** duas análises seguidas sem mudança de cobertura
- **Quando:** o `sentry history` roda
- **Então:** as linhas dizem variação, e nenhuma mudança aparece como `sem mudança`
