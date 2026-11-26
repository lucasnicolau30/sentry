# Ícones no padrão Glow

## Prompt

esses dois que sao proprios a gente deixa. esses aqui coloca o padrao do glow: documentação, página de erro, comando de instalação, seta dos cards de entregas, player de vídeo e "O que o Sentry confere"

## Caso: documentação sem ícones de traço próprios

- **Requisito:** os ícones da documentação seguem o padrão do Glow
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Dado:** cada aba da documentação
- **Quando:** a página carrega
- **Então:** nenhum ícone do conteúdo é desenhado com traço

## Caso: O que o Sentry confere termina com o check do Glow preenchido

- **Requisito:** o X que vira ✓ usa os desenhos do Glow
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Dado:** a home na seção O que o Sentry confere
- **Quando:** a rolagem chega ao fim da seção
- **Então:** o ícone é preenchido, sem traço, e fica verde
