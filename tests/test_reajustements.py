"""Catalogue : rubriques en étiquettes, pages de 21 fiches, fiches liées.
Lancer un serveur à la racine (python3 -m http.server 8845), puis : python3 tests/test_reajustements.py"""
import os, json
from playwright.sync_api import sync_playwright
ok = ko = 0
def verifier(nom, cond):
    global ok, ko
    print(('OK   ' if cond else 'ÉCHEC ') + nom); ok += bool(cond); ko += (not cond)
PORT = os.environ.get('PORT', 8845); BASE = f'http://localhost:{PORT}/'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox'])
    erreurs = []
    def page(suite='index.html?demo', l=1200, prep=None):
        pg = b.new_page(viewport={'width': l, 'height': 900}, locale='fr-FR'); pg.on('pageerror', lambda e: erreurs.append(str(e)))
        pg.route('https://**', lambda r: r.fulfill(status=200, body='', content_type='application/javascript'))
        if prep: prep(pg)
        pg.goto(BASE + suite); pg.wait_for_timeout(1800); return pg
    actif = lambda pg, k='id': pg.evaluate('k => document.activeElement[k]', k)
    j = json.load(open(os.path.join(os.path.dirname(__file__), '../exemples/demo.json'))); L = j['lignes']; total = len(L)
    def beaucoup(pg):
        d = dict(j, lignes=[({'id': i + 1, 'fields': L[i % total]['fields']} if 'fields' in L[0] else dict(L[i % total], id=i + 1)) for i in range(50)])
        pg.route('**/exemples/demo.json', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(d)))
    pg = page(prep=beaucoup)
    verifier('21 fiches par page', pg.locator('.fr-card').count() == 21)
    pg.locator('.fr-pagination__link--last').click(); pg.wait_for_timeout(300)
    verifier('dernière page : le reste', 0 < pg.locator('.fr-card').count() < 21 and pg.locator('.fr-pagination__link--last').is_disabled())
    pg = page(); n = pg.locator('.fr-card').count()
    pg.locator('[data-section]').nth(1).click(); pg.wait_for_timeout(300)
    verifier('rubrique : liste réduite', 0 < pg.locator('.fr-card').count() < n)
    pg = page('index.html?demo#r/1')
    verifier('fiches liées', 'Voir aussi' in pg.locator('body').inner_text())
    verifier('aucune erreur JavaScript', not erreurs)
    if erreurs: print(erreurs[:3])
    b.close()
print(f'{ok} OK, {ko} échec(s)'); raise SystemExit(1 if ko else 0)
