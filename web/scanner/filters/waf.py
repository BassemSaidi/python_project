"""Pare-feu IA (WAF) (à implémenter)."""

from . import register
from .base import BaseFilter


@register
class WafFilter(BaseFilter):
    id = "waf"
    label = "Pare-feu applicatif (IA)"
    description = "Soumet les requêtes du scanner au modèle et mesure le taux de blocage."
    implemented = False

    def run(self, target, context):
        # TODO : coder la logique ici, puis passer implemented à True.
        return super().run(target, context)
