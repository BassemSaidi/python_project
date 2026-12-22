"""CLI du scanner P18 (Sprint 1) : exploration + tests SQLi sur une cible de LABORATOIRE.

Exemples :
  python main.py --url http://127.0.0.1:8080                  (mini-labo fourni)
  python main.py --url http://192.168.56.101/dvwa --dvwa-login --mode complet
  python main.py --url http://exemple.com                      (refusé : 0 requête)
"""

import argparse
import sys

from scanner.auth import dvwa_login
from scanner.config import Configuration
from scanner.scanner import Scanner, MODES


def construire_parseur() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="p18",
        description="Scanner pédagogique de vulnérabilités web (cibles de laboratoire uniquement).",
    )
    p.add_argument("--url", required=True, help="URL de départ de la cible de laboratoire")
    p.add_argument("--mode", choices=MODES, default="complet",
                   help="exploration : pages/formulaires ; sqli ou complet : + tests SQLi")
    p.add_argument("--max-requetes", type=int, default=100, help="quota de requêtes (défaut 100)")
    p.add_argument("--delai", type=float, default=0.5, help="délai entre requêtes en s (défaut 0.5)")
    p.add_argument("--timeout", type=float, default=5.0, help="timeout par requête en s (défaut 5)")
    p.add_argument("--max-pages", type=int, default=30, help="pages explorées au maximum (défaut 30)")
    p.add_argument("--hote-autorise", action="append", default=[],
                   help="hôte de labo supplémentaire autorisé (répétable)")
    p.add_argument("--inclure-post", action="store_true",
                   help="tester aussi les formulaires POST (peut enregistrer des données !)")
    p.add_argument("--cookie", default="", help='cookie de session, ex. "PHPSESSID=...; security=low"')
    p.add_argument("--dvwa-login", action="store_true",
                   help="se connecter automatiquement à DVWA (admin/password, niveau low)")
    p.add_argument("--sortie", default="resultat_scan.json", help="fichier JSON de résultats")
    return p


def afficher(resultat) -> None:
    print(f"\n=== Scan de {resultat.cible} ===")
    if resultat.refusee:
        print(f"[REFUSÉ] {resultat.motif_refus}")
        print("Aucune requête n'a été envoyée.")
        return
    print(f"Requêtes envoyées : {resultat.requetes_envoyees}")
    print(f"\nPages explorées ({len(resultat.pages)}) :")
    for pg in resultat.pages:
        print(f"  [{pg.statut}] {pg.url}  {('- ' + pg.titre) if pg.titre else ''}")
    print(f"\nFormulaires ({len(resultat.formulaires)}) :")
    for f in resultat.formulaires:
        noms = ", ".join(c["nom"] for c in f.champs)
        print(f"  {f.methode:4} {f.action}  champs: {noms}")
    print(f"\nIndices SQLi ({len(resultat.constats)}) :")
    if not resultat.constats:
        print("  aucun indice")
    for c in resultat.constats:
        print(f"  [{c.gravite}] {c.methode} {c.url}  param='{c.parametre}'")
        print(f"      payload : {c.payload}")
        print(f"      indice  : {c.indice}")
    if resultat.erreurs:
        print("\nAvertissements :")
        for e in resultat.erreurs:
            print(f"  - {e}")
    print("\nNB : ce sont des INDICES à examiner, pas des preuves d'exploitation.")


def main(argv=None) -> int:
    for flux in (sys.stdout, sys.stderr):      # accents corrects sur la console Windows
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    args = construire_parseur().parse_args(argv)
    config = Configuration(
        url=args.url,
        max_requetes=args.max_requetes,
        delai=args.delai,
        timeout=args.timeout,
        max_pages=args.max_pages,
        hotes_autorises=tuple(args.hote_autorise),
        inclure_post=args.inclure_post,
        cookie=args.cookie,
    )
    hook = None
    if args.dvwa_login:
        def hook(client):
            ok = dvwa_login(client, config.url if config.url.endswith("/") else config.url + "/")
            print("Connexion DVWA :", "réussie" if ok else "ÉCHEC", file=sys.stderr)

    resultat = Scanner(config).lancer(args.mode, avant_exploration=hook)
    afficher(resultat)
    resultat.sauvegarder_json(args.sortie)
    print(f"\nRésultats enregistrés dans {args.sortie}")
    return 2 if resultat.refusee else 0


if __name__ == "__main__":
    sys.exit(main())
