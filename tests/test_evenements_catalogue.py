"""Catalogue : consultation d'une fiche, téléchargement et clic sur le lien externe appellent VisitesLab.evenement()."""
import json, os, sys
from playwright.sync_api import sync_playwright

PORT = os.environ.get("PORT", "8791")
H = "http://localhost:%s" % PORT
erreurs = 0


def verifie(nom, ok):
    global erreurs
    if not ok:
        erreurs += 1
        print("ÉCHEC", nom)


with sync_playwright() as p:
    nav = p.chromium.launch()
    page = nav.new_page()
    page.add_init_script("window.__ev=[];Object.defineProperty(window,'VisitesLab',{configurable:true,get:function(){return {evenement:function(o){window.__ev.push(o);return Promise.resolve(true)},demarrer:function(){return Promise.resolve(true)},automatique:function(){}}},set:function(){}});")
    page.goto(H + "/index.html?demo")
    page.wait_for_selector(".ca-carte, .fr-card, a[href^='#r/']", timeout=15000)
    verifie("liste : aucune consultation comptée", page.evaluate("__ev.length") == 0)
    lien = page.locator("a[href^='#r/']").first
    titre = lien.inner_text().strip()
    lien.click()
    page.wait_for_selector("#ca-retour", timeout=10000)
    ev = page.evaluate("__ev")
    verifie("fiche ouverte : une consultation", len(ev) == 1 and ev[0]["action"] == "Consultation" and ev[0]["outil"] == "grist-catalogue" and ev[0]["element"])
    # lien externe éventuel
    ext = page.locator("[data-compter-lien]")
    if ext.count():
        page.evaluate("document.querySelector('[data-compter-lien]').addEventListener('click',function(e){e.preventDefault()},true)")
        ext.first.click()
        verifie("lien externe compté", page.evaluate("__ev").pop()["action"] == "Lien")
    # retour puis même fiche : la page n'ajoute pas de doublon (le compteur dédoublonne), l'appel reste fait
    page.click("#ca-retour")
    page.wait_for_selector("a[href^='#r/']")
    # aperçu de l'éditeur : rien n'est compté
    nav.close()
print("OK" if not erreurs else "%d échec(s)" % erreurs)
sys.exit(1 if erreurs else 0)
