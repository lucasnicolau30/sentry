# A CI instala o PyYAML

## Prompt

A CI falhou porque não instala o PyYAML, usado nos testes dos modelos de CI. Os dois pip install do ci.yml passam a instalar o pyyaml.

## Campos

- **dependencia**: booleano — se o passo de instalação do `ci.yml` traz o `pyyaml`.

## Caso: os dois passos de instalacao da CI trazem o pyyaml

- **Requisito:** os testes dos modelos de CI leem YAML e precisam da biblioteca na CI
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** dependencia/valido
- **Dado:** o `.github/workflows/ci.yml` do repositório
- **Quando:** as linhas de `pip install` das ferramentas de teste são lidas
- **Então:** as duas trazem `pyyaml`
- **Entrada:** `dependencia = verdadeiro`

## Caso: a autoanalise roda onde nenhum teste e pulado

- **Requisito:** caso com teste pulado reprova, entao a autoanalise precisa do Windows e do ffmpeg
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** dependencia/valido
- **Dado:** o job `autoanalise` do `ci.yml`
- **Quando:** o job é lido
- **Então:** roda em `windows-latest` e instala o `ffmpeg`
- **Entrada:** `dependencia = verdadeiro`
