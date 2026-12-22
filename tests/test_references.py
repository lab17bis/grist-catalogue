"""Colonnes Référence affichées par leur nom (et non leur numéro) dans le catalogue, dans Grist (API simulée).
Serveur attendu : /home/claude sur PORT (par défaut 8780). API Grist simulée de tests/grist-mock.js."""
import os, json
from playwright.sync_api import sync_playwright
PORT = os.environ.get('PORT', '8780')
ok = ko = 0
def verifier(nom, cond):
    global ok, ko
    print(('OK   ' if cond else 'ÉCHEC ') + nom); ok += bool(cond); ko += (not cond)
MOCK = open(os.environ.get('MOCK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grist-mock.js'))).read()
HOTE = '<!DOCTYPE html><html><body style="margin:0"><iframe id="w" style="width:100%;height:100vh;border:0"></iframe><script>window.charger=function(u){document.getElementById("w").src=u;};</script></body></html>'
config = {'version': 1, 'titre': 'Ressources', 'colonnes': {'titre': 'titre', 'resume': 'resume', 'publie': 'publie'},
          'filtres': [{'colonne': 'auteur', 'libelle': 'Auteur'}, {'colonne': 'relais', 'libelle': 'Relais'}]}
tables = {
  'Personnes': {'colonnes': {'Nom': {'type': 'Text'}}, 'lignes': [{'id': 1, 'Nom': 'Camille Martin'}, {'id': 2, 'Nom': 'Alex Dupont'}]},
  'Ressources': {'colonnes': {'titre': {'type': 'Text'}, 'resume': {'type': 'Text'}, 'publie': {'type': 'Bool'}, 'auteur': {'type': 'Ref:Personnes'}, 'relais': {'type': 'RefList:Personnes'},
                              'Config_catalogue': {'type': 'Text', 'description': json.dumps(config)}},
                 'lignes': [{'id': 1, 'titre': 'Fiche A', 'resume': 'Résumé A', 'publie': True, 'auteur': 1, 'relais': ['L', 1, 2]},
                            {'id': 2, 'titre': 'Fiche B', 'resume': 'Résumé B', 'publie': True, 'auteur': 2, 'relais': None}]}}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1280, 'height': 900}); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.route('**/grist-plugin-api.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=MOCK))
    pg.route(f'http://localhost:{PORT}/__hote.html', lambda r: r.fulfill(status=200, content_type='text/html', body=HOTE))
    pg.goto(f'http://localhost:{PORT}/__hote.html')
    pg.evaluate('([m,u]) => { window.MOCK = m; charger(u); }', [{'tables': tables, 'table': 'Ressources', 'utilisateur': {'email': 't@exemple.fr', 'nom': 'T'}}, '/grist-catalogue/index.html'])
    pg.wait_for_timeout(2500)
    f = pg.frame_locator('#w')
    x = f.locator('body').inner_text()
    verifier('catalogue affiché', 'Fiche A' in x and 'Fiche B' in x)
    opts = f.locator('.ca-filtre button.fr-tag').all_inner_texts()
    verifier('filtre sur une Référence : noms des personnes, pas des numéros', 'Camille Martin' in opts and 'Alex Dupont' in opts and '1' not in opts and '2' not in opts)
    verifier('aucune erreur JavaScript', not err)
    if err: print(err)
    print(opts)
    b.close()
print(f'\n{ok} réussis, {ko} échoués')
