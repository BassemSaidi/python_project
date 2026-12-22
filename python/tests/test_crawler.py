import pytest
from bs4 import BeautifulSoup

from scanner.config import Configuration
from scanner.crawler import Explorateur
from scanner.http_client import ClientHTTP, QuotaDepasse


def _client(url, **kw):
    return ClientHTTP(Configuration(url=url, delai=0, **kw))


def test_exploration_trouve_pages_et_formulaires(url_lab):
    expl = Explorateur(_client(url_lab))
    pages, formulaires = expl.explorer(url_lab + "/")
    urls = [p.url for p in pages]
    assert any(u.endswith("/about") for u in urls)
    assert any("/search" in u for u in urls)
    actions = {(f.methode, f.action.split("/")[-1]) for f in formulaires}
    assert ("GET", "search") in actions and ("POST", "contact") in actions


def test_exploration_ignore_logout_externe_et_images(url_lab):
    expl = Explorateur(_client(url_lab))
    pages, _ = expl.explorer(url_lab + "/")
    urls = " ".join(p.url for p in pages)
    assert "logout" not in urls and "example.com" not in urls and "logo.png" not in urls


def test_extraction_champs():
    html = '<form action="/x" method="post"><input name="a" value="1"><select name="s"><option value="o">O</option></select><textarea name="t">hey</textarea><input type="submit"></form>'
    f = Explorateur.extraire_formulaires("http://h/p", BeautifulSoup(html, "html.parser"))[0]
    assert f.methode == "POST" and f.action == "http://h/x"
    assert [c["nom"] for c in f.champs] == ["a", "s", "t"]


def test_quota_respecte(url_lab):
    client = _client(url_lab, max_requetes=2)
    expl = Explorateur(client)
    expl.explorer(url_lab + "/")
    assert client.requetes <= 2 and expl.quota_atteint


def test_hors_perimetre_non_envoye(url_lab):
    client = _client(url_lab)
    assert client.get("http://example.com/") is None
    assert client.requetes == 0 and client.erreurs


def test_erreur_reseau_geree():
    client = _client("http://127.0.0.1:1", timeout=0.5)  # port fermé
    assert client.get("http://127.0.0.1:1/") is None
    assert client.erreurs
