"""Point d'entrée Flask : interface principale du scanner.

Lancement :  python app.py   puis ouvrir http://127.0.0.1:5000
"""

import time
from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, url_for

from config import Config
from scanner.filters import all_filters, get_filter
from scanner.target import TargetError, validate_target

app = Flask(__name__)
app.config.from_object(Config)

# Ordre d'affichage des niveaux de gravité dans le rapport
SEVERITIES = ["critique", "élevée", "moyenne", "faible", "info"]


@app.route("/")
def index():
    """Page principale : saisie de l'URL et choix des modules."""
    return render_template(
        "index.html",
        filters=all_filters(),
        allowed_hosts=sorted(app.config["ALLOWED_HOSTS"]),
        settings=app.config,
        last_url=request.args.get("url", ""),
    )


@app.route("/scan", methods=["POST"])
def scan():
    """Lance les modules cochés sur la cible et affiche le rapport."""
    url = request.form.get("url", "")
    selected = request.form.getlist("filters")

    try:
        target = validate_target(url, app.config["ALLOWED_HOSTS"])
    except TargetError as exc:
        flash(str(exc), "error")
        return redirect(url_for("index", url=url))

    if not selected:
        flash("Sélectionnez au moins un module avant de lancer le scan.", "error")
        return redirect(url_for("index", url=url))

    # Contexte partagé entre les modules (le crawler pourra y déposer
    # les pages/formulaires trouvés pour que SQLi et XSS les réutilisent).
    context = {
        "timeout": app.config["REQUEST_TIMEOUT"],
        "delay": app.config["REQUEST_DELAY"],
        "max_pages": app.config["MAX_PAGES"],
        "pages": [],
        "forms": [],
    }

    started = time.perf_counter()
    results = []
    for filter_id in selected:
        flt = get_filter(filter_id)
        if flt is None:
            continue
        try:
            results.append(flt.run(target, context))
        except Exception as exc:  # un module qui plante ne bloque pas les autres
            results.append(flt.result("error", f"Erreur interne : {exc}"))
    duration = time.perf_counter() - started

    # Synthèse par niveau de gravité
    counts = {sev: 0 for sev in SEVERITIES}
    for r in results:
        for f in r.findings:
            counts[f.severity] = counts.get(f.severity, 0) + 1
        r.findings.sort(key=lambda f: SEVERITIES.index(f.severity)
                        if f.severity in SEVERITIES else len(SEVERITIES))

    return render_template(
        "results.html",
        target=target,
        results=results,
        counts=counts,
        total=sum(counts.values()),
        started_at=datetime.now(),
        duration=duration,
    )


if __name__ == "__main__":
    app.run(debug=True)
