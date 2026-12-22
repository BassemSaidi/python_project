"""Exploration des pages (à implémenter)."""

from . import register
from .base import BaseFilter


@register
class CrawlerFilter(BaseFilter):
    id = "crawler"
    label = "Exploration des pages"
    description = "Parcourt les liens internes et recense les formulaires HTML."
    implemented = False

    def run(self, target, context):
        # TODO : coder la logique ici, puis passer implemented à True.
        return super().run(target, context)
