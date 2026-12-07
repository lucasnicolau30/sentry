# Cache guarda a própria cópia da cobertura declarada

## Prompt

Com [coverage] path declarado (o lcov do Vitest), o cache reaproveitava a execução anterior mas relia o arquivo do caminho declarado, que é compartilhado. O Vitest apaga a pasta ao começar a rodar; uma rodada que falhou depois disso deixou o arquivo ausente, e toda análise seguinte do mesmo código saiu inconclusiva pelo cache, bloqueando o commit no HealthLink com 223 testes passando. A execução passa a guardar uma cópia da cobertura declarada junto da execução, o cache lê essa cópia, e sem a cópia o cache não acerta: a suíte roda de novo.

## Caso: o cache lê a cópia guardada mesmo com o arquivo declarado apagado

- **Requisito:** o cache não depende do arquivo compartilhado da cobertura declarada
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** uma execução completa com `[coverage] path` declarado e, depois dela, o arquivo declarado apagado
- **Quando:** a mesma mudança é analisada de novo
- **Então:** a análise volta do cache, sem erro de cobertura e com a mesma cobertura alterada da execução original

## Caso: o cache usa a cobertura da execução e não a do arquivo declarado de agora

- **Requisito:** o cache não depende do arquivo compartilhado da cobertura declarada
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma execução completa e, depois dela, o arquivo declarado sobrescrito com outra cobertura
- **Quando:** a mesma mudança é analisada de novo
- **Então:** a cobertura global é a da execução original

## Caso: sem a cópia da cobertura o cache não acerta e a suíte roda de novo

- **Requisito:** sem evidência guardada, medir de novo
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** uma execução completa cuja cópia da cobertura declarada sumiu (execução antiga, de antes desta mudança, ou apagada)
- **Quando:** a mesma mudança é analisada de novo
- **Então:** a suíte roda outra vez e a análise não sai do cache

## Caso: falha ao guardar a cópia não derruba a análise

- **Requisito:** sem evidência guardada, medir de novo
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** a cópia da cobertura declarada não pode ser gravada (disco cheio ou sem permissão)
- **Quando:** a mudança é analisada duas vezes
- **Então:** a primeira análise termina com a cobertura lida, e a segunda roda a suíte de novo em vez de usar o cache
