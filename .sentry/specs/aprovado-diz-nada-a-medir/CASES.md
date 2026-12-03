# Aprovado diz nada a medir

## Prompt

Quando a mudança não tem nada a medir (só comentário, texto ou configuração) e os testes passam, o veredito é aprovado e diz o motivo: nada a medir. Uma aprovação normal não traz essa linha.

## Caso: aprovado sem linha a medir diz nada a medir

- **Requisito:** o veredito aprovado diz quando não havia nada a medir
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma mudança só de comentário, com os testes passando
- **Quando:** a análise roda
- **Então:** o veredito é aprovado e o motivo diz nada a medir

## Caso: o relatorio e o terminal mostram nada a medir

- **Requisito:** o veredito aprovado diz quando não havia nada a medir
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um veredito aprovado com o motivo nada a medir
- **Quando:** o relatório é gerado e o terminal imprime o resumo
- **Então:** a linha do veredito e uma linha do terminal trazem o motivo

## Caso: aprovado normal nao traz motivo

- **Requisito:** o veredito aprovado diz quando não havia nada a medir
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma mudança de código medida e coberta
- **Quando:** a análise roda
- **Então:** o veredito aprovado não traz a linha de motivo
- **Comportamento:** preservado
