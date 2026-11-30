# Faixa dos agentes de IA na home

## Prompt

queria botar isso assim: pode usar ai coloca claude, codex e outras IA. ve onde eh o melhor lugar (componente HoverBrandLogo colado)
odiei esse posicionamento.... qual outro lugar bom para colocarmos? vai ai (depois dos cards de diferenciais, centralizado)
quero que ao passar pela logo da empresa seja o mesmo hover do header com o github, algo mais simples
o sentry funciona em todas as IAs... nao botamos antigravity, kimi... queria que tivesse as maiores

## Caso: faixa dos agentes fica entre os diferenciais e as entregas

- **Requisito:** mostrar Claude, Codex e outras IAs no melhor lugar da home
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Dado:** a home numa tela grande
- **Quando:** a página carrega
- **Então:** a faixa mostra Claude, Codex, Gemini, Antigravity, GitHub Copilot, Cursor, Windsurf, Kimi, Qwen, DeepSeek e opencode, centralizada, depois dos cards de diferenciais

## Caso: hover num logo mostra o nome do agente

- **Requisito:** mesmo comportamento do componente colado
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Dado:** a faixa com o texto padrão
- **Quando:** o mouse passa sobre um logo e depois sai
- **Então:** o texto vira o nome do agente e depois volta ao padrão

## Caso: logo tem o mesmo hover do GitHub do header

- **Requisito:** hover simples nos logos, igual ao do GitHub no header
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Dado:** a faixa dos agentes
- **Quando:** o mouse passa sobre um logo
- **Então:** só a cor do ícone muda, para a mesma cor do GitHub no hover; sem fundo, sem borda e sem apagar os outros
