"""Com a suite em paralelo, mede-se cada processo que divide os testes, e so eles.

O coverage passa a medicao aos processos filhos por uma variavel de ambiente. Cada processo do pytest-xdist ja a
leu quando chega aqui; apaga-la nele impede que os programas abertos pelos testes (a CLI, o pytest de projetos
temporarios) tambem sejam medidos, o que custava minutos e trazia arquivos temporarios para o relatorio. No
processo principal ela fica quando vai haver outros (`-n`), porque e' por ela que eles sao medidos.
"""
import os


def pytest_configure(config):
    if hasattr(config, "workerinput") or not getattr(config.option, "numprocesses", None):
        os.environ.pop("COVERAGE_PROCESS_CONFIG", None)


import pytest


@pytest.fixture(autouse=True)
def sem_encerrar_processos_de_verdade(monkeypatch):
    """Os testes do promo e do training não devem procurar nem encerrar processos reais da máquina de quem roda."""
    from sentrytest.application import promo
    monkeypatch.setattr(promo, "encerrar_restos_do_hyperframes", lambda desde: 0)
