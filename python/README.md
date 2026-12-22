# P18 – Scanner de vulnérabilités web (Sprint 1)

Incrément livré : **T1 exploration** (BF1) + **T2 tests SQLi** (BF2), avec CLI, quota, délai et validation de cible.
⚠️ Cibles de **laboratoire uniquement** (localhost, IP privées, ou hôte explicitement autorisé).

## Installation
```
pip install -r requirements.txt
```

## Démo rapide (sans DVWA)
Terminal 1 : `python lab/mini_lab.py`
Terminal 2 :
```
python main.py --url http://example.com                 # refusé, 0 requête
python main.py --url http://127.0.0.1:8080 --delai 0.1  # exploration + SQLi
python main.py --url http://127.0.0.1:8080 --mode exploration
```

## Avec DVWA (niveau de sécurité « low »)
```
python main.py --url http://<ip-vm>/dvwa --dvwa-login --max-requetes 200
```

## Tests
```
python -m pytest -v
```

## Correspondance avec le rapport
| Classe du rapport | Fichier |
|---|---|
| Configuration | scanner/config.py |
| Validation de la cible | scanner/validator.py |
| Client HTTP (quota, délai, erreurs) | scanner/http_client.py |
| Exploration (T1) | scanner/crawler.py |
| TestSQLi (T2) | scanner/sqli.py |
| Constat / ResultatScan | scanner/models.py |
| Scanner (orchestrateur) | scanner/scanner.py |
| CLI | main.py |

Les résultats sont des **indices** à examiner, jamais des preuves d'exploitation. Les formulaires POST ne sont testés qu'avec `--inclure-post`.
