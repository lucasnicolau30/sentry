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
