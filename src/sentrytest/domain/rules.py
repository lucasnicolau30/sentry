from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from .models import Finding, Severity, TestStatus, Verdict, VerdictStatus

DEFAULT_SEVERITIES={'test-failing':Severity.CRITICAL,'changed-code-uncovered':Severity.HIGH,'requirement-without-scenario':Severity.MEDIUM,'scenario-without-test':Severity.CRITICAL,'scenario-test-not-run':Severity.CRITICAL,'test-passed-before':Severity.CRITICAL,'coverage-missing':Severity.MEDIUM,'error-path-without-test':Severity.HIGH,'missing-equivalence-class':Severity.HIGH,'case-spec-invalid':Severity.CRITICAL,'orphan-scenario-marker':Severity.MEDIUM,'coverage-below-threshold':Severity.HIGH,'global-coverage-below-threshold':Severity.MEDIUM}
# Sem limiar declarado o Sentry nao inventa um numero: so cobra zero de cobertura,
# que e ausencia de teste, nao politica. Quem define "quanto basta" e o projeto.
@dataclass(frozen=True)
class Thresholds:
    changed_coverage: float|None=None
    global_coverage: float|None=None
@dataclass(frozen=True)
class EvaluationContext:
    tests: tuple[Any,...]=()
    changed_files: tuple[str,...]=()
    changed_coverage: float|None=None
    coverage_available: bool=True
    requirements_without_scenarios: tuple[str,...]=()
    scenarios_without_tests: tuple[str,...]=()
    similar_tests: dict[str,list[str]]=field(default_factory=dict)
    scenarios_not_run: tuple[str,...]=()
    tests_passed_before: tuple[str,...]=()
    error_paths_without_tests: tuple[str,...]=()
    missing_equivalence_classes: tuple[dict,...]=()
    case_spec_errors: tuple[str,...]=()
    orphan_markers: tuple[dict,...]=()
    infrastructure_errors: tuple[str,...]=()
    global_coverage: float|None=None
    thresholds: Thresholds=Thresholds()
    # Ha entre os arquivos alterados algum cuja cobertura poderia ser medida?
    # Um diff so de .md/.toml nao tem cobertura a calcular -- isso e' "nao
    # aplicavel", nao "falhou ao calcular". Padrao True preserva o comportamento
    # de quem constroi o contexto sem informar.
    has_measurable_change: bool=True
    # Mudanca so no site, com os casos dela testados no navegador: e' a prova no lugar da cobertura de linha.
    proven_by_e2e: bool=False
    # De quem e' a culpa de cada teste que falha: {'ja_falhavam': [...], 'quebrados': [...], 'nao_verificados': [...]}.
    failing_origin: dict|None=None

def evaluate(context:EvaluationContext,severities:dict[str,Severity]|None=None)->tuple[tuple[Finding,...],Verdict]:
    policy={**DEFAULT_SEVERITIES,**(severities or {})}; findings=[]
    def add(rule,message,recommendation,location=None,evidence=None,impact=None):
        findings.append(Finding(rule,policy[rule],message,recommendation,tuple(evidence or ()),location,impact))
    failed=[t for t in context.tests if getattr(t,'status',None)==TestStatus.FAILED]
    origin=context.failing_origin
    detail=f" (já falhava antes desta mudança: {len(origin['ja_falhavam'])}; quebrados por esta mudança: {len(origin['quebrados'])}; não verificados: {len(origin['nao_verificados'])})" if origin else ''
    if failed: add('test-failing',f'Há testes falhando na execução{detail}.','Corrigir ou atualizar os testes falhos antes de aprovar.',impact='A mudança não possui evidência de comportamento correto.')
    if context.changed_coverage is None and context.changed_files and context.coverage_available and context.has_measurable_change: add('coverage-missing','Não foi possível calcular a cobertura do código alterado.','Gerar e fornecer dados do coverage.py.')
    elif context.changed_coverage == 0: add('changed-code-uncovered','Código alterado sem cobertura.','Adicionar teste para o código alterado.')
    limit=context.thresholds.changed_coverage
    if limit is not None and context.changed_coverage is not None and 0 < context.changed_coverage < limit:
        add('coverage-below-threshold',f'Cobertura do código alterado em {context.changed_coverage:.2f}%, abaixo do mínimo de {limit:.2f}%.',f'Cobrir mais do código alterado até atingir {limit:.2f}%.')
    limit=context.thresholds.global_coverage
    if limit is not None and context.global_coverage is not None and context.global_coverage < limit:
        add('global-coverage-below-threshold',f'Cobertura global em {context.global_coverage:.2f}%, abaixo do mínimo de {limit:.2f}%.',f'Elevar a cobertura global até {limit:.2f}%.')
    for item in context.requirements_without_scenarios: add('requirement-without-scenario',f'Requisito sem cenário: {item}',f'Peça ao agente de IA para gerar o cenário "{item}" na spec com a estrutura: "### Cenário: <nome>" seguido de "- Dado: <pré-condição>", "- Quando: <ação>", "- Então: <resultado esperado>" e, se necessário, "- E: <condição ou resultado complementar>".')
    for item in context.scenarios_without_tests:
        hint='Adicionar ou associar um teste ao cenário.'
        similar=context.similar_tests.get(item)
        if similar: hint=f'Talvez o teste seja um destes: {"; ".join(similar[:3])}. Se for deste caso, escreva "# cenario: {item}" acima dele. Parecido não conta como coberto.'
        add('scenario-without-test',f'Cenário sem teste associado: {item}',hint)
    for item in context.scenarios_not_run: add('scenario-test-not-run',f'O teste do cenário não rodou ou foi pulado: {item}','Corrigir ou remover o que impede o teste de rodar; cenário pulado não está provado.')
    for item in context.tests_passed_before: add('test-passed-before',f'O teste do cenário já passava antes da mudança: {item}','Faça o teste falhar sem a mudança. Se o comportamento não muda (refatoração), declare "- **Comportamento:** preservado" no caso.')
    for item in context.error_paths_without_tests: add('error-path-without-test',f'Caminho de erro sem teste: {item}','Adicionar teste para validação, exceção ou autorização.')
    for item in context.missing_equivalence_classes: add('missing-equivalence-class',f'Classe de equivalência não coberta: {item["field"]}/{item["class"]} (tipo {item["type"]}).',f'Declarar em CASES.md um caso com "- **Classe:** {item["field"]}/{item["class"]}" cobrindo essa entrada.')
    for item in context.case_spec_errors: add('case-spec-invalid',f'CASES.md inválido: {item}','Corrigir a estrutura do CASES.md e rodar `sentry check <slug>` novamente.')
    # Severidade media de proposito: o vinculo quebrado ja faz o caso cair para 'nao coberto',
    # e `scenario-without-test` (alta) dispara junto. Este achado e' a explicacao daquele --
    # sem ele, o autor procura um teste que existe e esta so com o nome errado no marcador.
    for item in context.orphan_markers: add('orphan-scenario-marker',f'Marcador de cenário sem caso correspondente: "{item["marker"]}" em {", ".join(item["tests"])}.','Corrigir o nome no marcador para o de um caso do CASES.md, ou declarar o caso que falta.')
    # Achado crítico é conclusivo por si: teste falhando continua reprovando mesmo
    # com o ambiente degradado. Fora isso, sem evidência confiável não se aprova.
    if any(f.severity==Severity.CRITICAL for f in findings): status=VerdictStatus.REJECTED
    elif context.infrastructure_errors: status=VerdictStatus.INCONCLUSIVE
    # Sem nada a medir (so comentario, texto ou config) e com a cobertura lida, os testes passando bastam. Diff vazio
    # continua inconclusivo: nada mudou e nada foi provado.
    elif not findings and not context.proven_by_e2e and (not context.coverage_available or (context.changed_coverage is None and (context.has_measurable_change or not context.changed_files))): status=VerdictStatus.INCONCLUSIVE
    elif any(f.severity==Severity.HIGH for f in findings): status=VerdictStatus.WARNING
    else: status=VerdictStatus.APPROVED
    justification='Veredito calculado pelas regras determinísticas aplicadas.'
    if context.infrastructure_errors and status==VerdictStatus.INCONCLUSIVE:
        justification='Evidência incompleta por erro de infraestrutura: '+'; '.join(context.infrastructure_errors)
    elif (status==VerdictStatus.APPROVED and context.changed_coverage is None and context.coverage_available and context.changed_files
          and not context.has_measurable_change and not context.proven_by_e2e):
        justification='nada a medir: a mudança não tem linha de código a medir (só comentário, texto ou configuração) e os testes passaram'
    elif status==VerdictStatus.INCONCLUSIVE and not findings:
        justification=('os testes não rodaram nesta análise (modo instantâneo) ou a cobertura não pôde ser lida; sem cobertura não há como aprovar'
                       if not context.coverage_available else 'não há nenhuma mudança a analisar')
    return tuple(findings), Verdict(status,justification,tuple(f.rule for f in findings),{'findings':len(findings),'infrastructure_errors':len(context.infrastructure_errors)})