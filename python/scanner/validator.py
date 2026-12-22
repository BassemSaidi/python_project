"""Validation de la cible : seules les cibles de laboratoire sont autorisées.

Règle : l'hôte doit être `localhost`, une adresse IP privée/loopback
(127.x, 10.x, 172.16-31.x, 192.168.x) ou figurer dans la liste blanche
passée par l'utilisateur. Aucune requête n'est envoyée ici (pas de DNS,
pas de HTTP) : une cible refusée ne déclenche donc aucun trafic.
"""

import ipaddress
from urllib.parse import urlparse


class CibleRefusee(Exception):
    """Levée quand la cible n'est pas une cible de laboratoire autorisée."""


def valider_cible(url: str, hotes_autorises=()) -> str:
    """Retourne l'URL normalisée ou lève CibleRefusee."""
    if not url or not isinstance(url, str):
        raise CibleRefusee("URL vide ou invalide.")

    p = urlparse(url.strip())
    if p.scheme not in ("http", "https"):
        raise CibleRefusee(f"Schéma non supporté : '{p.scheme}' (http/https attendu).")
    hote = (p.hostname or "").lower()
    if not hote:
        raise CibleRefusee("Aucun nom d'hôte dans l'URL.")

    autorises = {h.lower() for h in hotes_autorises}
    if hote == "localhost" or hote in autorises:
        return p.geturl()
    try:
        ip = ipaddress.ip_address(hote)
    except ValueError:
        raise CibleRefusee(
            f"Hôte '{hote}' non autorisé : ce n'est pas une cible de laboratoire "
            f"(utiliser --hote-autorise pour l'ajouter explicitement)."
        )
    if ip.is_private or ip.is_loopback:
        return p.geturl()
    raise CibleRefusee(f"Adresse publique '{hote}' refusée : cible hors laboratoire.")
