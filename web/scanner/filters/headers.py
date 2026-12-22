"""En-têtes HTTP et cookies (à implémenter)."""

from . import register
from .base import BaseFilter


@register
class HeadersFilter(BaseFilter):
    id = "headers"
    label = "En-têtes et cookies"
    description = "Contrôle CSP, HSTS, X-Content-Type-Options et les attributs Secure, HttpOnly, SameSite."
    implemented = False

    def run(self, target, context):
        # TODO : coder la logique ici, puis passer implemented à True.
        return super().run(target, context)
