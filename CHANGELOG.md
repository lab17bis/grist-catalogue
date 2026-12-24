# Journal des modifications

Les adresses `/v1/` ne changent pas : chaque version ajoute ou corrige, sans retirer ce qui existe.

## 2026-12-24

- Correction : dans Grist, une réponse à « Cette fiche vous a-t-elle été utile ? » pouvait être comptée deux fois.
- Prêt pour une future version : quand le dépôt en annonce une, les propriétaires du document peuvent changer de version depuis l'éditeur, sans rien recopier. Rien ne s'affiche pour l'instant.
- Ma sélection : choisir plusieurs fiches, les imprimer ensemble ou partager un lien. Rien n'est écrit dans Grist.
- « Cette fiche vous a-t-elle été utile ? » : trois réponses en un clic, sans nom, totalisées dans les statistiques (à activer).
- Bilans de projets : posé sur la table `Projets` de grist-projet, le catalogue se prépare seul, limité aux projets dont le bilan est à montrer.
- Bandeau de chiffres des statistiques harmonisé dans tous les widgets : même présentation, mêmes repères au téléphone et en thème sombre.

## 2026-12-23

- Tableau plus large que l'écran : il défile aussi au clavier dans Safari.
- Rubriques présentées en étiquettes, avec le nombre de fiches ; 21 fiches par page.
- « Voir aussi » en bas de fiche : fiches choisies ou du même thème (réglage, désactivé dans les catalogues existants).
- Un champ obligatoire vide ou mal rempli est signalé sous le champ, et le curseur s'y place.
- Clavier et lecteurs d'écran : à chaque changement d'écran, le titre reçoit le focus ; il est repris dans le titre de l'onglet du navigateur. Seuls les messages courts sont annoncés, pas la page entière.
- Thème clair, sombre ou automatique : un seul choix dans le pied de page, commun à tous les widgets.
- Pied de page : liens obligatoires (mentions légales, données personnelles, cookies) et déclaration d'accessibilité à renseigner dans « En-tête et pied » ; la déclaration suit le modèle officiel et s'affiche depuis la mention du pied de page. L'onglet Publication signale ce qui manque pour une page publique.
- Volets dépliants : présentation de l'accordéon du DSFR.
- Éditeur : la barre et ses rubriques suivent le DSFR (navigation principale, puis onglets posés sur le panneau) ; « Enregistrer » est centré dans sa ligne ; sur un écran étroit, la navigation passe dessous et défile.
- Champs d'une même rangée alignés, quelle que soit la longueur des libellés et des aides.

## 2026-12-22 (corrections issues de l'audit)
- Téléphone : les sous-rubriques des réglages s'affichent sous les onglets, et non plus au-dessus ; plus de débordement en largeur.
- Pages publiques : un bandeau prévient quand le document affiché est hébergé sur un serveur qui n'est pas reconnu comme un serveur de l'administration (`commun/instances.js`). Rien n'est bloqué. Copie hébergée ailleurs : ajoutez votre serveur à la liste.
- La page ne charge plus rien depuis jsDelivr : styles et icônes du DSFR sont dans `vendor/dsfr/`.
- Publication : contrôle rapide des pages (`tests/test_fumee.py`), étiquette à chaque version stable (`outils/publier-version.sh`) et retour arrière (`outils/revenir-version.sh`).

## 2026-12-18 (détail du compteur de visites)
- Compteur de visites : `commun/visites.js` recopié (nouvel appel facultatif `VisitesLab.evenement()` pour compter une action sur un élément ; colonnes `Action` et `Element` de la table `Visites`, ajoutées par le bouton *Activer le suivi détaillé* de l'onglet Statistiques ; un document sans ces colonnes continue de fonctionner tel quel).
- Détail par élément : chaque fiche ouverte, chaque fichier téléchargé et chaque clic sur le lien externe sont comptés sous le titre de la ressource. L'aperçu de l'éditeur ne compte rien. Nouveaux tests `tests/test_evenements.py` et `tests/test_evenements_catalogue.py`.

## 2026-12-15 (modèle)
- Modèle `.grist` : les widgets pointent vers l'adresse stable `…/v1/` (au lieu de la version en cours à la racine du dépôt).

## 2026-12-09 (espacement et débordements)
- Mise en page : correction d'un défaut qui collait ou faisait chevaucher les champs, cases à cocher et boutons. Dans un volet repliable (`<details>`), Chrome récent faisait déborder chaque champ de 2 rem sur son voisin ; les champs gardent maintenant leur largeur. Les cases à cocher qui se suivent, un champ suivi d'un bouton et les grilles de champs ont un espacement régulier (fichier partagé `commun/espacement.css`).
- Écrans étroits (520 px et moins) : plus de défilement horizontal de la page ; les onglets de la barre passent sur leur propre ligne et défilent, les tableaux défilent dans leur cadre.


## 2026-12-03 (statistiques de visite)
- Nouveau test `tests/test_csp.py` : vérifie que chaque script écrit dans une page est autorisé par son empreinte de sécurité.
- Onglet *Statistiques* dans l'éditeur : visites des pages du document (pages publiques et vues dans Grist) par jour ou par mois, par heure et par page. Compteur commun à tous les widgets (`commun/visites.js`) : une table `Visites` et un formulaire publié (droit d'ajout seul), créés d'un clic ; rien qui identifie une personne (ni adresse, ni cookie) ; robots déclarés, navigateurs pilotés et pages restées moins de 3 secondes sans action non comptés. Facultatif : sans mise en route, rien ne change. Le formulaire technique créé porte un titre explicite (« Compteur de visites », à ne pas remplir).

## 2026-12-02 (passerelles entre outils)
- Les colonnes Référence (vers une autre table, par exemple `Personnes`) s'affichent par leur valeur (colonne d'affichage, sinon `Nom` ou `Titre`) au lieu du numéro de ligne, dans Grist et sur la page publique (si la table liée y est lisible).
- README : note sur la casse des colonnes des tables du catalogue (`titre`) et les filtres communs de grist-graphique.

## 2026-11-27 (accès au document)
- Barre de l'éditeur : le nom du widget et son statut restent sur une ligne ; la barre ne change plus de hauteur quand le statut passe à « non enregistré ».
- Fichier commun `commun/barre.js` mis à jour (contrôle d'accès des autres widgets) ; cet éditeur garde son propre message en cas de lecture impossible.

## 2026-11-27 (export et import dans Réglages)
- L'export et l'import des réglages en JSON quittent l'onglet Publication : ils forment le sous-onglet « Export et import » de Réglages. Le contenu et le fonctionnement ne changent pas.

## 2026-11-27 (barre commune de l'éditeur)
- Barre commune à tous les widgets (fichier partagé `commun/barre.js` et `commun/barre.css`) : nom du widget et statut à gauche, onglets Réglages, En-tête et pied, Aperçu, Publication au centre, Enregistrer à droite ; barre collante en haut de l'écran.
- Les rubriques propres à l'éditeur deviennent des sous-onglets de Réglages.
- Bouton « Voir le … » retiré (l'Aperçu le remplace) ; arrivé depuis la page de lecture, un bouton « Fermer l'éditeur » y ramène.
- Même lien, deux affichages : chaque vue Grist choisit, dans Publication, l'éditeur du widget ou la page d'usage (l'Aperçu en pleine page, sans barre, avec un lien « Éditer le widget »). Le choix est une option de la vue Grist ; par défaut, rien ne change.
- Affichage de la vue : après « Appliquer à cette vue », un texte rappelle de cliquer sur Enregistrer en haut de la vue Grist pour garder le choix (vérifié dans Grist).

## 2026-11-27 (message d'accès)
- Lecture impossible : le message distingue la personne qui gère le document (accorder l'accès complet au widget) et la personne sans droit de lecture (demander un accès).

## 2026-11-27 (adresse refusée)
- Publication : une adresse de page contenant l'identifiant long du document est refusée avec un message qui explique quoi copier (Grist ignore la page dans ce cas).

## 2026-11-27 (publication réservée)

### Ajouté

- Onglet Publication : rappel de la différence entre page publique et accès réservé aux personnes invitées, avec un lien réservé à copier pour le catalogue.

## 2026-11-26 (message de vérification de la publication)

### Corrigé
- « Vérifier l'accès public » signale aussi le cas d'une copie de travail non enregistrée (adresse contenant « ~ »), que personne d'autre ne peut lire.
- Publication > « Vérifier » : le message « Le document n'est pas lisible publiquement » donne maintenant la marche à suivre (Partager › accès public › Lecteur, réservé aux propriétaires), rappelle qu'une règle d'accès peut masquer la table aux visiteurs, et distingue l'erreur 404 (table introuvable pour un visiteur : nom de table ou partage public à vérifier).

## 2026-11-25 (mention de conception)

### Ajouté
- Mention discrète en pied de page, sur l'outil comme sur ses pages publiques : « Widget conçu par le Lab 17 bis, le laboratoire d'innovation publique de l'académie de Reims ».

## 2026-11-25 (audit de sécurité)

### Sécurité
- Les liens venant des données ou des réglages sont vérifiés par le navigateur lui-même : une adresse déguisée (« java⇥script: » avec tabulation, retour à la ligne ou caractère de contrôle) n'est plus acceptée. Elle permettait, sur le portail, d'exécuter du script au clic depuis une adresse fabriquée.
- Politique de sécurité de contenu stricte : seuls les scripts du site, l'API Grist et les scripts de la page connus par leur empreinte peuvent s'exécuter. L'évaluation de texte (« unsafe-eval ») reste permise : l'API officielle de Grist en a besoin (sans elle, les widgets restaient bloqués sur « Chargement… » dans Grist le 25/11 au matin). Un script injecté (lien javascript:, attribut onerror…) est bloqué même si un filtre le laissait passer.
- Feuilles de style du DSFR chargées depuis le CDN : empreinte d'intégrité (SRI), le navigateur refuse un fichier modifié.
- Code d'intégration (iframe) : le titre est échappé, un guillemet ne casse plus le code collé sur un autre site.

## 2026-11-24 (durcissement)

### Sécurité
- Les pages ajoutent une politique de sécurité de contenu minimale (pas d'objets embarqués, pas de balise base).

## 2026-11-24 (documentation)

### Modifié
- Documentation : l'outil de consultation s'appelle désormais `grist-consultation` (ancien nom `grist-decision`).

## 2026-11-24

### Ajouté
- Page du catalogue dans Grist : bouton « Configurer » qui ouvre l'éditeur.
- Éditeur (`editeur.html`) : bouton « Voir le catalogue » dans la barre du haut.

### Modifié
- Quand la table n'a pas encore de réglages de catalogue, la page ne montre plus seulement un message : elle propose le bouton « Configurer le catalogue ».
- L'éditeur garde ses onglets (réglages, en-tête et pied, aperçu, publication) et les adresses `editeur.html` et `index.html` restent valables.

## Versions antérieures

Voir l'historique des commits.
