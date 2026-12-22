"""Classe de base commune à tous les filtres de scan."""

from dataclasses import dataclass, field


@dataclass
class Finding:
    """Un constat produit par un filtre (sera repris dans le rapport HTML)."""
    title: str
    severity: str = "info"       # info | faible | moyenne | élevée | critique
    detail: str = ""
    location: str = ""


@dataclass
class FilterResult:
    """Résultat d'un filtre après exécution."""
    filter_id: str
    label: str
    status: str = "todo"         # todo | ok | error
    message: str = ""
    findings: list = field(default_factory=list)


class BaseFilter:
    """Hériter de cette classe pour créer un nouveau filtre.

    Attributs à définir : id, label, description.
    Méthode à redéfinir : run(target, context) -> FilterResult
    """
    id = "base"
    label = "Filtre"
    description = ""
    implemented = False          # passer à True quand run() est codé

    def run(self, target, context):
        return FilterResult(
            filter_id=self.id,
            label=self.label,
            status="todo",
            message="Pas encore implémenté.",
        )

    def result(self, status="ok", message="", findings=None):
        """Raccourci pour construire un FilterResult."""
        return FilterResult(self.id, self.label, status, message, findings or [])
