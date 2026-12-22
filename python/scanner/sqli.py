"""T2 / BF2 - Détection d'indices d'injection SQL (non destructive).

Principe : on n'envoie que des charges inoffensives (apostrophe, tautologie,
contradiction). Un résultat est un INDICE à examiner, jamais une preuve
d'exploitation. Aucune requête n'utilise INSERT/UPDATE/DELETE/DROP, et par
défaut seuls les formulaires GET et les paramètres d'URL sont testés
(les formulaires POST peuvent enregistrer des données : option explicite).
"""

import re
from urllib.parse import urlparse, parse_qsl, urlunparse

from .http_client import ClientHTTP, QuotaDepasse
from .models import Constat, Formulaire, Page

PAYLOADS_ERREUR = ["'", '"']
PAIRES_BOOLEENNES = [("1' OR '1'='1", "1' AND '1'='2"), ("1 OR 1=1", "1 AND 1=2")]

SIGNATURES_ERREUR = [
    r"you have an error in your sql syntax",
    r"warning.{0,40}mysqli?_",
    r"unclosed quotation mark",
    r"quoted string not properly terminated",
    r"\bora-\d{5}\b",
    r"sqlite3?\.\w*error|sqlite_error|unrecognized token",
    r"pg_query\(|syntax error at or near|postgresql.{0,30}error",
    r"sqlstate\[",
]
_RE_SIG = re.compile("|".join(SIGNATURES_ERREUR), re.IGNORECASE)

TYPES_TESTABLES = {"text", "search", "tel", "email", "url", "number", "textarea", ""}


def _signature(texte: str):
    m = _RE_SIG.search(texte or "")
    return m.group(0) if m else None


class TestSQLi:
    __test__ = False  # empêche pytest de collecter cette classe

    def __init__(self, client: ClientHTTP, inclure_post: bool = False):
        self.client = client
        self.inclure_post = inclure_post
        self.constats: list[Constat] = []

    # ---- construction des cibles -------------------------------------
    def _cibles(self, pages: list[Page], formulaires: list[Formulaire]):
        """Retourne [(methode, url, params, parametre_a_tester)] sans doublons."""
        vues, cibles = set(), []

        def ajouter(methode, url, params, nom):
            cle = (methode, url, nom)
            if cle not in vues:
                vues.add(cle)
                cibles.append((methode, url, dict(params), nom))

        for p in pages:
            u = urlparse(p.url)
            params = dict(parse_qsl(u.query))
            base = urlunparse(u._replace(query="", fragment=""))
            for nom in params:
                ajouter("GET", base, params, nom)

        for f in formulaires:
            if f.methode == "POST" and not self.inclure_post:
                continue
            params = {}
            for c in f.champs:
                v = c["valeur"]
                if not v and c["type"] in TYPES_TESTABLES:
                    v = "1"
                if c["type"] in ("submit", "button") and not v:
                    v = "Submit"
                params[c["nom"]] = v
            for c in f.champs:
                if c["type"] in TYPES_TESTABLES:
                    ajouter(f.methode, f.action, params, c["nom"])
        return cibles

    # ---- envoi --------------------------------------------------------
    def _envoyer(self, methode, url, params, nom, valeur):
        donnees = dict(params)
        donnees[nom] = valeur
        if methode == "POST":
            return self.client.post(url, data=donnees)
        return self.client.get(url, params=donnees)

    # ---- test d'un paramètre -----------------------------------------
    def _tester_parametre(self, methode, url, params, nom):
        base = self._envoyer(methode, url, params, nom, "1")
        if base is None:
            return

        # 1) Indice par message d'erreur SQL
        for payload in PAYLOADS_ERREUR:
            rep = self._envoyer(methode, url, params, nom, payload)
            if rep is None:
                continue
            sig = _signature(rep.text)
            if sig and not _signature(base.text):
                self.constats.append(Constat(
                    "SQLi", url, methode, nom, payload,
                    f"Message d'erreur SQL dans la réponse : « {sig} »", "Élevée"))
                return

        # 2) Indice booléen : réponse "vrai" différente de la réponse "faux"
        for vrai, faux in PAIRES_BOOLEENNES:
            r_vrai = self._envoyer(methode, url, params, nom, vrai)
            r_faux = self._envoyer(methode, url, params, nom, faux)
            if r_vrai is None or r_faux is None:
                continue
            lv, lf = len(r_vrai.text), len(r_faux.text)
            seuil = max(20, int(0.03 * max(lv, lf)))
            if abs(lv - lf) > seuil:
                self.constats.append(Constat(
                    "SQLi", url, methode, nom, f"{vrai}  /  {faux}",
                    f"Réponses différentes entre condition vraie ({lv} o) et fausse ({lf} o)",
                    "Moyenne"))
                return

    # ---- point d'entrée -----------------------------------------------
    def tester(self, pages: list[Page], formulaires: list[Formulaire]) -> list[Constat]:
        for methode, url, params, nom in self._cibles(pages, formulaires):
            try:
                self._tester_parametre(methode, url, params, nom)
            except QuotaDepasse:
                self.client.erreurs.append("Quota atteint pendant les tests SQLi.")
                break
        return self.constats
