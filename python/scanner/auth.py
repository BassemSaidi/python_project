"""Aide optionnelle : connexion à DVWA (labo uniquement, identifiants par défaut de DVWA)."""

from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .http_client import ClientHTTP


def dvwa_login(client: ClientHTTP, base_url: str, utilisateur="admin", mot_de_passe="password") -> bool:
    """Se connecte à DVWA et force le niveau de sécurité 'low'. Retourne True si OK."""
    page = client.get(urljoin(base_url, "login.php"))
    if page is None:
        return False
    token_el = BeautifulSoup(page.text, "html.parser").find("input", {"name": "user_token"})
    data = {"username": utilisateur, "password": mot_de_passe, "Login": "Login"}
    if token_el:
        data["user_token"] = token_el.get("value", "")
    rep = client.post(urljoin(base_url, "login.php"), data=data)
    if rep is None:
        return False
    client.session.cookies.set("security", "low")
    return "logout" in rep.text.lower()
