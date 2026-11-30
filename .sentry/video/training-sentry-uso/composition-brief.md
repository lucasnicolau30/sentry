# Brief da composição: Como usar o Sentry

## Saída
- Composição: `brag-output/composition/`
- Vídeo: `brag-output/training-sentry-uso-pt.mp4`, 1920x1280, 64,64 s, 30 fps.
- Poster: `brag-output/training-sentry-uso-pt.jpg` (t = 35 s, passo 5), gravado como quadro 0.

## Material de origem
- Gravação principal: `assets/gravacao.mp4`, convertida de `.sentry/video/training-sentry-uso/gravacao.webm` (VP8, 1920x1080, 25 fps).
- Textos das legendas: copiados do roteiro do pedido, em PT-BR, sem alteração.

## Direção
- Treinamento didático, com a tela em destaque.
- Legendas numa faixa própria abaixo do quadro, uma por passo, nos tempos do roteiro.
- Evitar texto sobre a gravação e linguagem genérica de SaaS.

## Identidade visual
- Fundo da faixa #050806, acento #39ff14, texto #fff / #d9dedb.
- Fonte Geist (local) e monoespaçada do sistema para o selo "PASSO n/8".

## Áudio
- Mudo de propósito (o aviso `film_silent` do `check` é esperado). A gravação não tem som e não foi pedida música.

## Instruções ao Hyperframes
- O `check` precisa passar sem erros antes do render.
- Os avisos `nested_structure_needs_subcomposition` são só estruturais (legendas como `div` aninhado) e foram aceitos.
