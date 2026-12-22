"""Orchestrateur : enchaîne validation, exploration et tests SQLi."""

from .config import Configuration
from .crawler import Explorateur
from .http_client import ClientHTTP
from .models import ResultatScan
from .sqli import TestSQLi
from .validator import valider_cible, CibleRefusee

MODES = ("exploration", "sqli", "complet")


class Scanner:
    def __init__(self, config: Configuration, client: ClientHTTP | None = None):
        self.config = config
        self._client = client

    def lancer(self, mode: str = "complet", avant_exploration=None) -> ResultatScan:
        """Exécute le scan. `avant_exploration(client)` : hook optionnel (ex. login DVWA)."""
        if mode not in MODES:
            raise ValueError(f"Mode inconnu : {mode} (attendu : {', '.join(MODES)})")

        resultat = ResultatScan(cible=self.config.url)

        # 1) Validation AVANT toute requête : cible refusée => 0 requête
        try:
            self.config.url = valider_cible(self.config.url, self.config.hotes_autorises)
        except CibleRefusee as e:
            resultat.refusee = True
            resultat.motif_refus = str(e)
            resultat.terminer()
            return resultat

        client = self._client or ClientHTTP(self.config)
        if avant_exploration:
            avant_exploration(client)

        # 2) Exploration (nécessaire aussi pour le mode sqli : il faut des pages/formulaires)
        explorateur = Explorateur(client, self.config.max_pages)
        pages, formulaires = explorateur.explorer(self.config.url)
        resultat.pages, resultat.formulaires = pages, formulaires

        # 3) Tests SQLi
        if mode in ("sqli", "complet"):
            test = TestSQLi(client, inclure_post=self.config.inclure_post)
            resultat.constats = test.tester(pages, formulaires)

        if explorateur.quota_atteint:
            client.erreurs.append("Exploration interrompue : quota de requêtes atteint.")
        resultat.requetes_envoyees = client.requetes
        resultat.erreurs = list(client.erreurs)
        resultat.terminer()
        return resultat
