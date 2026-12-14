# Módulo home — v1.0.0

- Arquivado em: 14/12/2026 16:06:58 (UTC-4)
- Commit: ff9892b08219 — prints tirados com alterações ainda não commitadas (fora de .sentry/)
- Veredito: sem certificação — registro visual

## Rotas fotografadas

| Rota | Desktop | Mobile |
|---|---|---|
| / | [print](raiz/desktop.png) | [print](raiz/mobile.png) |

## Limitações

- Módulo sem specs associadas: os prints e vídeos aqui são registro do estado visual, não certificação de que o módulo funciona.
- Animações de entrada por rolagem: o Sentry as dispara todas antes do print, então a página aparece já revelada, como para quem rolou até o fim.
- Movimento reduzido: o Sentry pede ao navegador "reduzir movimento", então o app mostra o estado de repouso (um personagem que seguiria a rolagem fica parado onde começa). App que ignora essa preferência sai como é.
- Conteúdo que depende da rolagem (contador, passos, seção presa à tela): o Sentry rola até o fim antes do print, então aparece completo. Numa seção presa, ele recolhe a faixa para a altura de uma tela, e o print fica mais curto que a página real.
- Estado que a URL não alcança sozinha (dado específico já salvo no banco, modal aberto por interação) não é capturado nesta versão.
