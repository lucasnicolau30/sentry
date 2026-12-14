# docs-consistentes

Consistencia entre os quatro documentos do Sentry (README.md, README.pt.md, AGENT-SENTRY.md, frontend/src/components/DocsPage.tsx). Hoje eles divergem: AGENT-SENTRY.md nunca menciona init/report/history/clear; DocsPage.tsx nunca menciona review/watch/context e mostra um workflow de uma geracao atras (init->new->check->run--run-tests->report->history); DocsPage.tsx tem um bug real no exemplo de CASES.md (camada: unidade, que nao e valor valido de Layer, e sim de TestType); README.md, README.pt.md e DocsPage.tsx listam so os 11 tipos escalares do catalogo e omitem os 4 tipos de UI (formulario, navegacao, responsivo, acessibilidade); AGENT-SENTRY.md lista Camada: backend | integracao sem frontend. A correcao inclui um teste automatizado (tests/test_docs_consistency.py) que compara os quatro documentos contra a fonte da verdade em codigo (cli.py build_parser() e o catalogo FIELD_CLASSES/LAYERS), para a divergencia nao voltar em silencio depois da proxima mudanca de CLI.

## Mudança de pedido — 2026-12-14

Os testes devem conferir o texto atual do site. A documentação mudou de propósito; o site não muda nesta task.
