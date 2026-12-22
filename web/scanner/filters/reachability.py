"""Filtre d'exemple, déjà fonctionnel : la cible répond-elle ?

Il sert de modèle pour coder les autres filtres.
"""

import requests

from . import register
from .base import BaseFilter, Finding


@register
class ReachabilityFilter(BaseFilter):
    id = "reachability"
    label = "Disponibilité de la cible"
    description = "Vérifie que l’application répond et relève la bannière du serveur."
    implemented = True

    def run(self, target, context):
        try:
            resp = requests.get(target, timeout=context["timeout"])
        except requests.RequestException as exc:
            return self.result("error", f"Cible injoignable : {exc.__class__.__name__}")

        finding = Finding(
            title=f"HTTP {resp.status_code}",
            detail=f"Serveur : {resp.headers.get('Server', 'non communiqué')}",
            location=resp.url,
        )
        return self.result("ok", "La cible répond.", [finding])
