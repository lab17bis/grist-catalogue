"""Détail par élément du compteur de visites (commun/visites.js) : VisitesLab.evenement().
Un faux serveur Grist répond aux réglages et reçoit les lignes ajoutées à la table Visites."""
import json, os, re, sys
from playwright.sync_api import sync_playwright

PORT = os.environ.get("PORT", "8791")
H = "http://localhost:%s" % PORT
HOTE = "https://grist.example.test"
LIEN = HOTE + "/o/lab/forms/CLE123/7"
BASE_DOC = HOTE + "/o/lab/api/docs/DOC123"
PAGE = "<!doctype html><html lang='fr'><head><meta charset='utf-8'><title>Catalogue</title><script src='/commun/visites.js' data-auto='false'></script></head><body>ok</body></html>"
erreurs = 0


def verifie(nom, ok):
    global erreurs
    if not ok:
        erreurs += 1
        print("ÉCHEC", nom)


def scenario(p, config, appels, outil="grist-catalogue", agent=None):
    """Charge une page, branche le faux serveur, lance les appels JS ; renvoie les lignes reçues."""
    recues = []
    nav = p.chromium.launch()
    # Le compteur écarte les navigateurs pilotés : on se fait passer pour un navigateur ordinaire (sauf pour le test « robot »).
    ctx = nav.new_context(user_agent=agent or "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36")
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:function(){return false}})")
    page = ctx.new_page()
    page.route(re.compile(r".*/_t\.html.*"), lambda r: r.fulfill(status=200, content_type="text/html", body=PAGE))

    def faux(route):
        req = route.request
        if req.url.endswith("/tables/Visites/columns"):
            route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                          body=json.dumps({"columns": [{"id": "Config_visites", "fields": {"description": json.dumps(config)}}]}))
        elif req.url.endswith("/tables/Visites/records") and req.method == "POST":
            recues.append(json.loads(req.post_data_buffer.decode("utf-8"))["records"][0]["fields"])
            route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body="{}")
        elif req.method == "OPTIONS":
            route.fulfill(status=204, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Methods": "*"})
        else:
            route.fulfill(status=404, body="")
    page.route(HOTE + "/**", faux)
    page.goto(H + "/_t.html?doc=" + BASE_DOC)
    page.wait_for_function("window.VisitesLab")
    res = [page.evaluate(js) for js in appels]
    nav.close()
    return recues, res


def ev(action, element, outil="grist-catalogue"):
    return "VisitesLab.evenement({action:%s, element:%s, outil:%s})" % (json.dumps(action), json.dumps(element), json.dumps(outil))


with sync_playwright() as p:
    cfg = {"grist": True, "lien": LIEN, "detailPret": True}

    # 1. Détail prêt, outil actif par défaut : une ligne avec Action et Element
    r, res = scenario(p, cfg, [ev("Consultation", "Aquarium"), ev("Téléchargement", "Aquarium"), ev("Lien", "Aquarium")])
    verifie("3 lignes reçues", len(r) == 3)
    verifie("champs Action et Element", r and r[0].get("Action") == "Consultation" and r[0].get("Element") == "Aquarium" and r[0].get("Outil") == "grist-catalogue" and r[0].get("Contexte") == "Public")
    verifie("page renseignée", r and r[0].get("Page") == "Catalogue")

    # 2. Une consultation compte une fois par chargement ; téléchargement et lien à chaque clic
    r, res = scenario(p, cfg, [ev("Consultation", "Aquarium"), ev("Consultation", "Aquarium"), ev("Consultation", "Analyse"), ev("Téléchargement", "Aquarium"), ev("Téléchargement", "Aquarium")])
    verifie("consultation dédoublonnée", [x["Action"] for x in r].count("Consultation") == 2)
    verifie("téléchargements non dédoublonnés", [x["Action"] for x in r].count("Téléchargement") == 2)

    # 3. Détail non prêt (document sans les colonnes) : aucune ligne, aucune erreur
    r, res = scenario(p, {"grist": True, "lien": LIEN}, [ev("Consultation", "Aquarium")])
    verifie("sans colonnes : rien", r == [] and res == [False])

    # 4. Outil non actif par défaut : rien ; activé dans les réglages : compté
    r, res = scenario(p, cfg, [ev("Consultation", "Marie", "grist-annuaire")])
    verifie("annuaire non actif par défaut", r == [])
    r, res = scenario(p, dict(cfg, detail={"grist-annuaire": True}), [ev("Consultation", "Marie", "grist-annuaire")])
    verifie("annuaire activé par réglage", len(r) == 1)
    r, res = scenario(p, dict(cfg, detail={"grist-catalogue": False}), [ev("Consultation", "Aquarium")])
    verifie("catalogue coupé par réglage", r == [])

    # 5. Action inconnue, élément vide, robot : rien
    r, res = scenario(p, cfg, [ev("Autre", "X"), ev("Consultation", "  ")])
    verifie("action inconnue ou élément vide", r == [])
    r, res = scenario(p, cfg, [ev("Consultation", "Aquarium")], agent="Mozilla/5.0 (compatible; Googlebot/2.1)")
    verifie("robot déclaré", r == [])

    # 6. Élément long tronqué à 200 signes
    r, res = scenario(p, cfg, [ev("Lien", "é" * 500)])
    verifie("élément tronqué", r and len(r[0]["Element"]) == 200)

print("OK" if not erreurs else "%d échec(s)" % erreurs)
sys.exit(1 if erreurs else 0)
