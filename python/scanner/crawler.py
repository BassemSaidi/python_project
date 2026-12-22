"""T1 / BF1 - Exploration automatique : pages et formulaires internes."""

from collections import deque
from urllib.parse import urljoin, urldefrag, urlparse

from bs4 import BeautifulSoup

from .http_client import ClientHTTP, QuotaDepasse
from .models import Page, Formulaire

EXTENSIONS_IGNOREES = (
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".css", ".js",
    ".pdf", ".zip", ".gz", ".mp4", ".woff", ".woff2", ".ttf",
)
# Liens à ne jamais suivre (déconnexion, réinitialisation de base...)
MOTS_INTERDITS = ("logout", "setup", "reset", "delete", "supprimer")


class Explorateur:
    def __init__(self, client: ClientHTTP, max_pages: int = 30):
        self.client = client
        self.max_pages = max_pages
        self.pages: list[Page] = []
        self.formulaires: list[Formulaire] = []
        self.quota_atteint = False

    def _lien_valide(self, url: str) -> bool:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if (p.hostname or "").lower() != self.client.config.hote:
            return False
        chemin = p.path.lower()
        if chemin.endswith(EXTENSIONS_IGNOREES):
            return False
        return not any(m in url.lower() for m in MOTS_INTERDITS)

    @staticmethod
    def extraire_formulaires(page_url: str, soup: BeautifulSoup) -> list[Formulaire]:
        resultat = []
        for f in soup.find_all("form"):
            action = urljoin(page_url, f.get("action") or "")
            methode = (f.get("method") or "GET").upper()
            champs = []
            for el in f.find_all(["input", "textarea", "select"]):
                nom = el.get("name")
                if not nom:
                    continue
                if el.name == "textarea":
                    type_, valeur = "textarea", el.text or ""
                elif el.name == "select":
                    opt = el.find("option")
                    type_, valeur = "select", (opt.get("value", opt.text) if opt else "")
                else:
                    type_, valeur = (el.get("type") or "text").lower(), el.get("value") or ""
                champs.append({"nom": nom, "type": type_, "valeur": valeur})
            resultat.append(Formulaire(page_url, action, methode, champs))
        return resultat

    def explorer(self, url_depart: str):
        """Parcours en largeur limité au même hôte. Retourne (pages, formulaires)."""
        depart = urldefrag(url_depart)[0]
        p = urlparse(depart)
        if not p.path:                      # http://h:8080 -> http://h:8080/
            depart = p._replace(path="/").geturl()
        file = deque([depart])
        vus = {depart}
        formulaires_vus = set()

        while file and len(self.pages) < self.max_pages:
            url = file.popleft()
            try:
                rep = self.client.get(url)
            except QuotaDepasse:
                self.quota_atteint = True
                break
            if rep is None:
                continue
            type_ = rep.headers.get("Content-Type", "")
            soup = None
            titre = ""
            if "html" in type_.lower():
                soup = BeautifulSoup(rep.text, "html.parser")
                titre = soup.title.string.strip() if soup.title and soup.title.string else ""
            self.pages.append(Page(url=rep.url, statut=rep.status_code, titre=titre))
            if soup is None:
                continue

            for form in self.extraire_formulaires(rep.url, soup):
                cle = (form.action, form.methode, tuple(c["nom"] for c in form.champs))
                if cle not in formulaires_vus:
                    formulaires_vus.add(cle)
                    self.formulaires.append(form)

            for a in soup.find_all("a", href=True):
                lien = urldefrag(urljoin(rep.url, a["href"]))[0]
                if lien not in vus and self._lien_valide(lien):
                    vus.add(lien)
                    file.append(lien)

        return self.pages, self.formulaires
