# WebScan Lab — Scanner de vulnérabilités web et pare-feu IA (P18)

Première version : interface Flask + architecture en filtres (logique de scan à venir).

## Installation

```bash
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Ouvrir http://127.0.0.1:5000

## Structure

```
app.py                  routes Flask (/ et /scan)
config.py               hôtes autorisés, timeout, délai, limite de pages
scanner/target.py       validation de l'URL (cibles de laboratoire uniquement)
scanner/filters/        un fichier = un filtre de scan
  base.py               BaseFilter, Finding, FilterResult
  reachability.py       filtre d'exemple (déjà fonctionnel)
  crawler.py sqli.py xss.py headers.py waf.py   (à implémenter)
templates/  static/     interface
```

## Ajouter un filtre

1. Créer `scanner/filters/mon_filtre.py` :

```python
from . import register
from .base import BaseFilter, Finding

@register
class MonFiltre(BaseFilter):
    id = "mon_filtre"
    label = "Mon filtre"
    description = "Ce que fait le filtre."
    icon = "🔎"
    implemented = True

    def run(self, target, context):
        findings = [Finding("Constat", severity="moyenne", detail="...", location=target)]
        return self.result("ok", "Terminé.", findings)
```

2. L'ajouter à la ligne `from . import ...` dans `scanner/filters/__init__.py`.

Il apparaît automatiquement dans l'interface.

## Cadre éthique

Seuls `localhost`, les IP privées et les hôtes listés dans `config.py` sont acceptés.
Utilisation réservée à DVWA / Juice Shop en laboratoire.
