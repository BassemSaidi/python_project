"""Client HTTP : quota de requêtes, délai entre requêtes, timeout, erreurs.

Toutes les requêtes du scanner passent par cette classe. Elle refuse
(sans envoyer) toute URL dont l'hôte n'est pas celui de la cible.
"""

import time
from urllib.parse import urlparse

import requests

from .config import Configuration


class QuotaDepasse(Exception):
    """Le nombre maximal de requêtes a été atteint."""


class ClientHTTP:
    def __init__(self, config: Configuration, session=None):
        self.config = config
        self.session = session or requests.Session()
        self.session.headers["User-Agent"] = "P18-Scanner/1.0 (lab, pedagogique)"
        if config.cookie:
            self.session.headers["Cookie"] = config.cookie
        self.requetes = 0
        self.erreurs: list[str] = []
        self._derniere = 0.0

    def _dans_le_perimetre(self, url: str) -> bool:
        return (urlparse(url).hostname or "").lower() == self.config.hote

    def requete(self, methode: str, url: str, **kw):
        """Retourne un objet Response, ou None en cas d'erreur / hors périmètre."""
        if not self._dans_le_perimetre(url):
            self.erreurs.append(f"Hors périmètre, non envoyée : {url}")
            return None
        if self.requetes >= self.config.max_requetes:
            raise QuotaDepasse(f"Quota de {self.config.max_requetes} requêtes atteint.")

        attente = self.config.delai - (time.monotonic() - self._derniere)
        if attente > 0:
            time.sleep(attente)

        self.requetes += 1
        self._derniere = time.monotonic()
        try:
            return self.session.request(
                methode, url, timeout=self.config.timeout, allow_redirects=True, **kw
            )
        except requests.RequestException as e:
            self.erreurs.append(f"{methode} {url} -> {type(e).__name__}: {e}")
            return None

    def get(self, url, **kw):
        return self.requete("GET", url, **kw)

    def post(self, url, **kw):
        return self.requete("POST", url, **kw)
