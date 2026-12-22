from scanner.config import Configuration
from scanner.scanner import Scanner
from scanner.sqli import _signature


def _scan(url, **kw):
    return Scanner(Configuration(url=url, delai=0, **kw)).lancer("complet")


def test_signatures():
    assert _signature("You have an error in your SQL syntax near x")
    assert _signature("ORA-00933: SQL command not properly ended")
    assert not _signature("Bienvenue sur la page")


def test_detecte_indice_erreur_et_booleen(url_lab):
    res = _scan(url_lab + "/")
    par_param = {(c.url.split("/")[-1], c.parametre): c for c in res.constats}
    assert par_param[("search", "q")].gravite == "Élevée"     # erreur SQL visible
    assert par_param[("user", "id")].gravite == "Moyenne"     # indice booléen
    assert all(c.module == "SQLi" for c in res.constats)


def test_pas_de_faux_positif_sur_page_statique(url_lab):
    res = _scan(url_lab + "/")
    assert not any(c.url.endswith("/about") or c.url.endswith("/contact") for c in res.constats)


def test_post_ignore_par_defaut_et_inclus_sur_demande(url_lab):
    sans = _scan(url_lab + "/")
    avec = _scan(url_lab + "/", inclure_post=True)
    assert avec.requetes_envoyees > sans.requetes_envoyees


def test_mode_exploration_n_envoie_aucun_payload(url_lab):
    res = Scanner(Configuration(url=url_lab + "/", delai=0)).lancer("exploration")
    assert res.constats == [] and res.pages


def test_resultat_json(tmp_path, url_lab):
    import json
    res = _scan(url_lab + "/")
    f = tmp_path / "r.json"
    res.sauvegarder_json(str(f))
    data = json.loads(f.read_text(encoding="utf-8"))
    assert data["cible"] and data["constats"] and "debut" in data
