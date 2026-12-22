"""Registre des filtres.

Pour ajouter un filtre :
  1. créer un fichier dans ce dossier (ex. csrf.py) ;
  2. y écrire une classe qui hérite de BaseFilter, décorée par @register ;
  3. l'importer dans la liste en bas de ce fichier.
Il apparaît alors automatiquement dans l'interface.
"""

_REGISTRY = {}


def register(cls):
    """Décorateur : enregistre un filtre dans le registre."""
    _REGISTRY[cls.id] = cls()
    return cls


def all_filters():
    return list(_REGISTRY.values())


def get_filter(filter_id):
    return _REGISTRY.get(filter_id)


# Ordre d'affichage dans l'interface
from . import reachability, crawler, sqli, xss, headers, waf  # noqa: E402,F401
