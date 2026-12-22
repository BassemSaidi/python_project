"""Injection SQL (à implémenter)."""

from . import register
from .base import BaseFilter


@register
class SqliFilter(BaseFilter):
    id = "sqli"
    label = "Injection SQL"
    description = "Envoie des charges d’injection SQL non destructives aux paramètres trouvés."
    implemented = False

    def run(self, target, context):
        # TODO : coder la logique ici, puis passer implemented à True.
        return super().run(target, context)
