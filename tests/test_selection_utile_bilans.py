"""Ma sélection (choisir, lien, impression), « utile ? », catalogue prêt pour les bilans de projets.
Serveur à la racine du dépôt, puis : PORT=… python3 tests/test_selection_utile_bilans.py"""
import os, json
from playwright.sync_api import sync_playwright
ok = ko = 0
def verifier(nom, cond, detail=''):
    global ok, ko
    print(('OK   ' if cond else 'ÉCHEC ') + nom + ('' if cond else ' — ' + str(detail))); ok += bool(cond); ko += (not cond)
H = 'http://localhost:%s' % os.environ.get('PORT', '8791')
MOCK = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grist-mock.js')).read()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox']); erreurs = []
    pg = b.new_page(viewport={'width': 1200, 'height': 900}); pg.on('pageerror', lambda e: erreurs.append(str(e)))
    pg.goto(H + '/index.html?demo'); pg.wait_for_selector('.fr-card')
    verifier('rien de choisi : pas de barre', pg.locator('.ca-selection').count() == 0 and pg.locator('[data-choisir]').count() == 4)
    ids = [x.get_attribute('data-choisir') for x in pg.locator('[data-choisir]').all()]
    pg.locator(f'[data-choisir="{ids[0]}"]').click(); pg.locator(f'[data-choisir="{ids[2]}"]').click()
    verifier('choisir : bouton coché, foyer gardé, on reste sur la liste', pg.locator('[data-choisir][aria-pressed=true]').count() == 2 and pg.evaluate('document.activeElement.getAttribute("data-choisir")') == ids[2] and '#' not in pg.url)
    verifier('barre : 2 fiches', '2 fiches' in pg.locator('.ca-selection').inner_text())
    pg.fill('#ca-q', 'silence'); pg.wait_for_timeout(200); pg.fill('#ca-q', ''); pg.wait_for_timeout(200); verifier('la recherche garde les choix', pg.locator('[data-choisir][aria-pressed=true]').count() == 2)
    pg.locator('.ca-selection a').click(); pg.wait_for_timeout(200); url = pg.url
    verifier('page de la sélection, lien court', pg.locator('h1').inner_text() == 'Ma sélection' and url.endswith(f'#s/{ids[0]},{ids[2]}'), url)
    pg.evaluate("window.print = () => { window.IMPRIME = document.querySelectorAll('#ca-impression article').length; }"); pg.locator('[data-selection=imprimer]').click(); pg.wait_for_function('window.IMPRIME')
    pg.emulate_media(media='print')
    verifier('impression : les fiches entières, et elles seules', pg.evaluate('IMPRIME') == 2 and pg.locator('#ca-impression').is_visible() and not pg.locator('#contenu').is_visible() and pg.locator('#ca-impression button').count() == 0)
    pg.emulate_media(media='screen'); pg.evaluate("window.dispatchEvent(new Event('afterprint'))"); verifier('après impression : page rendue', pg.locator('#ca-impression').count() == 0 and pg.locator('#contenu').is_visible())
    pg2 = b.new_context().new_page(); pg2.on('pageerror', lambda e: erreurs.append(str(e))); pg2.goto(url.replace(ids[2], ids[2] + ',9999,<b>')); pg2.wait_for_selector('h1')
    verifier('lien ouvert ailleurs : même sélection, numéros inconnus écartés', pg2.locator('.fr-card').count() == 2, pg2.locator('.fr-card').count()); pg2.close()
    pg.locator('[data-selection=vider]').click(); pg.wait_for_timeout(200); verifier('tout retirer', 'vide' in pg.locator('#contenu').inner_text())
    # Utile ?
    pg.goto(H + '/index.html?demo#r/' + ids[0]); pg.reload(); pg.wait_for_selector('#ca-utile:not([hidden])'); pg.locator('[data-utile]').nth(1).click()
    verifier('réponse en un clic, une seule fois', 'Merci' in pg.locator('#ca-utile').inner_text() and pg.locator('[data-utile][disabled]').count() == 2 and pg.locator('[data-utile][aria-pressed=true]').count() == 1)
    cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'exemples', 'demo.json')))
    for actif in (True, False):
        pg.evaluate('''([c, l, t, actif]) => { document.body.innerHTML = '<main id="z"></main>'; window.EV = []; window.VisitesLab = { evenement: o => { EV.push(o); return Promise.resolve(true); }, suiviActif: () => Promise.resolve(actif) };
          location.hash = '#r/' + l[0].id; for (let n = 0; n < 2; n++) Catalogue.monter(document.getElementById('z'), { config: c, lignes: l, types: t, source: { urlPj: () => Promise.reject() } }); }''', [cfg['config'], [dict(x, publie=True) for x in cfg['lignes']], cfg['types'], actif]); pg.wait_for_timeout(300)
        if actif:
            pg.locator('[data-utile="Utile"]').click(); verifier('page remontée par Grist : réponse comptée une seule fois', pg.evaluate("EV.filter(e => e.action === 'Utile').length") == 1, pg.evaluate('EV')); verifier('réponse comptée sans nom', pg.evaluate('EV[EV.length-1].action') == 'Utile' and pg.evaluate('Object.keys(EV[EV.length-1])') == ['action', 'element', 'outil'], pg.evaluate('EV'))
        else: verifier('suivi inactif : question non posée', pg.locator('[data-utile]').count() == 0)
    pg.set_viewport_size({'width': 360, 'height': 800}); pg.goto(H + '/index.html?demo#s/' + ids[0]); pg.reload(); pg.wait_for_selector('.ca-selection'); verifier('téléphone sans débordement', pg.evaluate('document.documentElement.scrollWidth <= innerWidth')); pg.close()

    # Éditeur sur la table Projets de grist-projet
    T = lambda lignes, **k: {'colonnes': {c: {'type': v, 'label': c} for c, v in k.items()}, 'lignes': lignes}
    P = [{'id': 1, 'Titre': 'Projet montré', 'Bilan': 'Utile', 'Reussites': 'Le rythme', 'Difficultes': '', 'Bilan_catalogue': True}, {'id': 2, 'Titre': 'Projet discret', 'Bilan': 'Privé', 'Reussites': '', 'Difficultes': '', 'Bilan_catalogue': False}]
    pg = b.new_page(viewport={'width': 1300, 'height': 1000}); pg.on('pageerror', lambda e: erreurs.append(str(e)))
    pg.route('**/grist-plugin-api.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=MOCK))
    pg.add_init_script('window.MOCK = window.MOCK || ' + json.dumps({'tables': {'Projets': T(P, Titre='Text', Resume='Text', Bilan='Text', Reussites='Text', Difficultes='Text', A_refaire='Text', Reutilisable='Text', Bilan_catalogue='Bool')}, 'table': 'Projets', 'utilisateur': {'email': 'a@exemple.fr', 'nom': 'A'}}) + ';')
    pg.goto(H + '/editeur.html'); pg.wait_for_timeout(2500); verifier('bilans reconnus', 'catalogue des bilans' in pg.locator('#message').inner_text(), pg.locator('body').inner_text()[:300])
    pg.locator('.cl-onglets button', has_text='Aperçu').first.click(); pg.wait_for_timeout(700); t = pg.locator('#ap-contenu').inner_text()
    verifier('seuls les projets à montrer s\'affichent', 'Projet montré' in t and 'Projet discret' not in t and '1 bilan' in t, t[:300])
    pg.locator('#ap-contenu .fr-card a').first.click(); pg.wait_for_timeout(300); t = pg.locator('#ap-contenu').inner_text(); verifier('fiche : le bilan, sans rubrique vide', 'Ce qui a marché' in t and 'Ce qui a été difficile' not in t, t[:300])
    verifier('aucune erreur JavaScript', not erreurs, erreurs); b.close()
print(f'\n{ok} réussis, {ko} échecs')
raise SystemExit(1 if ko else 0)
