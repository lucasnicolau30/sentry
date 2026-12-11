# Módulo erro — v1.0.0

- Arquivado em: 10/12/2026 18:47:00 (UTC-4)
- Commit: f67c1ff1cb2f — prints tirados com alterações ainda não commitadas (fora de .sentry/)
- Veredito: sem certificação — registro visual

## Rotas fotografadas

| Rota | O que é | Desktop | Mobile |
|---|---|---|---|
| /erro | Erro 500: algo deu errado no servidor | [print](erro/desktop.png) | [print](erro/mobile.png) |
| /rota-que-nao-existe | 404: página não encontrada | [print](rota-que-nao-existe/desktop.png) | [print](rota-que-nao-existe/mobile.png) |

## Limitações

- Módulo sem specs associadas: os prints e vídeos aqui são registro do estado visual, não certificação de que o módulo funciona.
- Animações de entrada por rolagem: o Sentry as dispara todas antes do print, então a página aparece já revelada, como para quem rolou até o fim.
- Movimento reduzido: o Sentry pede ao navegador "reduzir movimento", então o app mostra o estado de repouso (um personagem que seguiria a rolagem fica parado onde começa). App que ignora essa preferência sai como é.
- Conteúdo que depende da rolagem (contador, passos, seção presa à tela): o Sentry rola até o fim antes do print, então aparece completo. Numa seção presa, ele recolhe a faixa para a altura de uma tela, e o print fica mais curto que a página real.
- Estado que a URL não alcança sozinha (dado específico já salvo no banco, modal aberto por interação) não é capturado nesta versão.
