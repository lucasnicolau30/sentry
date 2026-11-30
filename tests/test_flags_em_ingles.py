"""As flags da CLI são em inglês; os nomes em português não ficam como alternativa."""
import pytest

from sentrytest import cli


def ler(*args):
    return cli.build_parser().parse_args(list(args))


# cenario: as flags em ingles sao aceitas
def test_as_flags_em_ingles_sao_aceitas():
    assert ler("manual", "uso", "--photo").photo is True
    assert ler("slides", "uso", "--type", "promo").type == "promo"
    assert ler("training", "uso", "--agent").com_agente is True


# cenario: os nomes em portugues deixam de existir
@pytest.mark.parametrize("args", [
    ("manual", "uso", "--fotos"),
    ("slides", "uso", "--tipo", "promo"),
    ("training", "uso", "--agente"),
])
def test_os_nomes_em_portugues_deixam_de_existir(args):
    with pytest.raises(SystemExit):
        ler(*args)
