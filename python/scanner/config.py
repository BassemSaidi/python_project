"""Classe Configuration : paramètres d'un scan (cible, quota, délai...)."""

from dataclasses import dataclass, field
from urllib.parse import urlparse


@dataclass
class Configuration:
    url: str
    max_requetes: int = 100      # quota total de requêtes HTTP
    delai: float = 0.5           # secondes entre deux requêtes
    timeout: float = 5.0         # délai maximal d'une requête
    max_pages: int = 30          # nombre maximal de pages explorées
    hotes_autorises: tuple = field(default_factory=tuple)  # hôtes de labo supplémentaires
    inclure_post: bool = False   # tester aussi les formulaires POST (peut modifier des données)
    cookie: str = ""             # ex. "PHPSESSID=abc; security=low"

    @property
    def hote(self) -> str:
        return (urlparse(self.url).hostname or "").lower()
