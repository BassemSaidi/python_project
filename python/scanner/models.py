"""Données du scan : pages, formulaires, constats et résultat global."""

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime


@dataclass
class Page:
    url: str
    statut: int
    titre: str = ""


@dataclass
class Formulaire:
    page_url: str
    action: str
    methode: str                      # "GET" ou "POST"
    champs: list = field(default_factory=list)   # [{"nom":..., "type":..., "valeur":...}]


@dataclass
class Constat:
    module: str                       # "SQLi"
    url: str
    methode: str
    parametre: str
    payload: str
    indice: str                       # description de l'indice observé
    gravite: str                      # "Élevée" / "Moyenne" / "Faible"


@dataclass
class ResultatScan:
    cible: str
    debut: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    fin: str = ""
    refusee: bool = False
    motif_refus: str = ""
    pages: list = field(default_factory=list)
    formulaires: list = field(default_factory=list)
    constats: list = field(default_factory=list)
    requetes_envoyees: int = 0
    erreurs: list = field(default_factory=list)

    def terminer(self):
        self.fin = datetime.now().isoformat(timespec="seconds")

    def to_dict(self) -> dict:
        return asdict(self)

    def sauvegarder_json(self, chemin: str):
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
