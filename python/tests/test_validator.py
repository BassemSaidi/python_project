import pytest

from scanner.config import Configuration
from scanner.scanner import Scanner
from scanner.validator import valider_cible, CibleRefusee


@pytest.mark.parametrize("url", [
    "http://localhost:8080", "http://127.0.0.1/dvwa", "http://192.168.56.101/",
    "http://10.0.0.5", "http://172.16.3.4:3000",
])
def test_cibles_de_labo_acceptees(url):
    assert valider_cible(url)


@pytest.mark.parametrize("url", [
    "http://example.com", "https://8.8.8.8", "ftp://127.0.0.1", "", "http://", "n'importe quoi",
])
def test_cibles_hors_labo_refusees(url):
    with pytest.raises(CibleRefusee):
        valider_cible(url)


def test_liste_blanche():
    with pytest.raises(CibleRefusee):
        valider_cible("http://mon-labo.local")
    assert valider_cible("http://mon-labo.local", hotes_autorises=("mon-labo.local",))


def test_cible_refusee_ne_declenche_aucune_requete():
    """Critère d'acceptation T1 : cible refusée => zéro requête."""
    class SessionEspion:
        headers = {}
        appels = 0
        def request(self, *a, **k):
            SessionEspion.appels += 1
            raise AssertionError("aucune requête ne devait partir")

    from scanner.http_client import ClientHTTP
    cfg = Configuration(url="http://example.com")
    res = Scanner(cfg, client=ClientHTTP(cfg, session=SessionEspion())).lancer("complet")
    assert res.refusee and res.requetes_envoyees == 0 and SessionEspion.appels == 0
