"""Configuration globale de l'application."""

import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-change-me")

    # Cadre éthique : seules ces cibles de laboratoire sont autorisées.
    # On accepte aussi toute adresse IP privée (réseau local / VM).
    ALLOWED_HOSTS = {"localhost", "127.0.0.1", "dvwa.local", "juiceshop.local"}

    # Paramètres de scan (configurables, cf. besoin non fonctionnel "Performance")
    REQUEST_TIMEOUT = 5        # secondes
    REQUEST_DELAY = 0.2        # délai entre deux requêtes (secondes)
    MAX_PAGES = 50             # limite d'exploration
