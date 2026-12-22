"""XSS réfléchi (à implémenter)."""

from . import register
from .base import BaseFilter


@register
class XssFilter(BaseFilter):
    id = "xss"
    label = "XSS réfléchi"
    description = "Injecte un marqueur inoffensif et vérifie s’il est renvoyé tel quel dans la page."
    implemented = False

    def run(self, target, context):
        # TODO : coder la logique ici, puis passer implemented à True.
        return super().run(target, context)
