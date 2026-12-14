# Alain Lebret — site personnel bilingue

Nouvelle version statique pour `https://alainlebret.com`, sur la branche
`feat/site-bilingue-alainlebret-com`. Les anciens contenus proviennent de
`../old-alainlebret.github.io`, conservé en lecture seule.
Le français est à la racine ; l’anglais est sous `/en/`.

Le site présente Alain Lebret comme **Enseignant en informatique** en français et
**PhD, Lecturer in Computer Science** en anglais. La biographie présente simplement le domaine
du doctorat : traitement du signal et des images. La topologie discrète ne doit pas
être présentée comme une spécialité de l’auteur ; sa mention se limite à la
description des logiciels et des exemples qui l’utilisent.

## Construire et prévisualiser

Python 3.12 ou plus récent suffit. Aucun paquet Python, framework JavaScript,
compte de service ou accès réseau n’est nécessaire à la construction.

```sh
make
make serve
```

Ouvrir <http://127.0.0.1:8765/> et <http://127.0.0.1:8765/en/>.
Arrêter le serveur avec Ctrl+C. Servir la **racine de ce dossier**, les liens du
site étant relatifs à la racine du domaine ; ne pas ouvrir les HTML avec `file://`.

Les mêmes opérations sans `make` :

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 scripts/serve.py --port 8765
```

Si un serveur HTTP local est indisponible, `make preview` crée des copies de revue
hors du site, dans `../tmp/site-preview/`, dont les liens et ressources fonctionnent
avec `file://`. Ouvrir leur `index.html`, ou `en/index.html`. Les fichiers
`mobile-fr-320.html`, `mobile-fr-390.html`, `mobile-en-320.html` et
`mobile-en-390.html` encadrent les mêmes pages dans des vues de largeur fixe.
Ces copies servent à la revue visuelle ; elles ne vérifient pas l’hébergement et
ne doivent pas être publiées.

## Modifier les sources

- `src/templates/base.html` : gabarit partagé, navigation, métadonnées et pied de page.
- `src/data/books.json` : descriptions FR/EN des manuels, langue et statuts par canal.
- `src/data/courses.json` : enseignements et supports de cours existants.
- `src/data/projects.json` : présentations FR/EN des logiciels.
- `src/data/article-projects.json` : sujets proposés, angles et sources des futurs articles FR/EN ; aucune publication ni résultat inédit n’est annoncé.
- `src/data/training.json` : projets de formation professionnelle, objectifs, public et prérequis, sans session ouverte ni tarif.
- `src/data/publications.json` : références bibliographiques reprises du site précédent.
- `src/content/en/project-examples.html` : code, figures, protocoles et mesures conservés.
- `scripts/build.py` : construction déterministe, textes des pages et routes FR/EN.
- `css/style.css` : charte claire, responsive, focus clavier et impression.

Après modification, exécuter `make`. Les HTML générés, `sitemap.xml` et
`robots.txt` doivent être conservés dans le dépôt. Le navigateur n’exécute aucun
JavaScript applicatif ; les scripts JSON-LD sont uniquement des métadonnées.

Les titres anglais sont **From Pixels to Measurements** et **From Process to
System**, repris des sources des ouvrages. Chaque langue possède son titre et
sa mention de langue ; les pages anglaises décrivent les versions anglaises.

Les deux manuels sont **en préparation, sans dépôt HAL**, selon la confirmation
d’Alain du 13 décembre 2026. La lecture HTML gratuite, le dépôt de PDF stables
dans HAL sous réserve d’acceptation et l’autoédition papier via Amazon KDP sont
des canaux envisagés. Aucun lien de disponibilité n’est inventé. Lors d’un
changement de statut, mettre à jour les données, les textes de disponibilité et
les liens vérifiés ; le générateur refuse un changement de statut non accompagné
d’une adaptation de l’affichage.

## Travaux pratiques : intégration reportée

Les TP ont été réécrits. Les nouvelles sources seront récupérées ultérieurement
dans `~/Documents/academic/teaching`, à la demande d’Alain.

Les anciens PDF sont conservés dans `courses/` pour préserver leurs adresses
historiques, mais les nouvelles pages ne proposent **aucun lien vers ces anciens
TP**. Les supports de cours conservés et les dépôts de code restent accessibles.
Ne pas recopier les anciens TP dans les nouvelles listes de ressources.

## Migration et hébergement

Voir [MIGRATION.md](MIGRATION.md) pour les anciennes URL et les contenus conservés.
Le dossier d’origine est inchangé. Le travail local précédent est sauvegardé dans
`../tmp/site-before-domain-20261214/`.

La référence Git est `origin/master` au commit
`5382c3bfa98d6e25ab5f36b9506adc3113c02325` (« Create CNAME »). L’historique Git
complet a été récupéré et vérifié ; les PDF Git LFS ont été réhydratés depuis les
copies locales dont les empreintes correspondent aux objets d’origine.

Le site reste en HTML/CSS. Le générateur Python partage le gabarit et les données
FR/EN ; les HTML sont conservés dans le dépôt. La configuration existante de
GitHub Pages/Jekyll reste en place : `_config.yml`, `.gitattributes` et
`.github/workflows/links.yml` sont conservés à l’identique. Aucun `.nojekyll`
n’est ajouté. Le nouveau workflow `check.yml` vérifie seulement la construction,
sans déploiement.

Le fichier **CNAME contenant `alainlebret.com` est conservé octet pour octet** et
n’est jamais réécrit par le générateur. L’origine HTTPS des canonical, hreflang,
Open Graph et sitemap est lue depuis ce fichier. Les liens absolus des autres
projets GitHub Pages restent leurs propres URL de documentation.

Les index d’articles encore en préparation sont `noindex` et exclus du sitemap.
Les livres ont de vraies pages de présentation avec leur statut actuel ; aucun
lien de lecture ne suggère la publication d’un manuscrit encore en préparation.

Après validation humaine, la branche pourra être intégrée à `master`, avec le
mode GitHub Pages déjà configuré par Alain. Aucune poussée vers GitHub, fusion,
publication, modification de DNS ou souscription n’est effectuée ici.

Le déploiement pourra être annulé par un revert du commit de refonte ; conserver
le `CNAME` et la configuration de la référence initiale. Voir `MIGRATION.md`.

## Vérifications

`make check` contrôle les liens locaux et leurs ancres, les métadonnées, les
alternates FR/EN réciproques, les identifiants HTML, les statuts des manuels,
l’absence de liens vers les anciens TP et le contenu du sitemap.

Les PDF sont repris sans modification ; les références et les URL externes
proviennent de l’ancien site. Leur disponibilité distante et le contenu
scientifique des documents ne sont pas audités par ce contrôle local.


Une vérification navigateur facultative utilise Playwright et un navigateur
Chromium déjà installé. Elle n’ajoute aucune dépendance au site public :

```sh
make serve
# Dans un autre terminal, avec Playwright disponible :
make browser-check
```

Si le module ou l’exécutable sont hors des emplacements standards, utiliser
`PLAYWRIGHT_MODULE=/chemin/vers/playwright` et
`BROWSER_EXECUTABLE=/chemin/vers/le/navigateur` comme variables de `make`.
Les preuves et captures sont écrites hors du site, dans `../tmp/review-20261214/`.
Les parcours testent les largeurs 320, 390, 768 et 1440 px, la navigation clavier,
les équivalences FR/EN, les redirections historiques et les réponses 404 locales.

La conception s’appuie sur la skill `website-author` de l’archive
`visibilite-alain-lebret-kit.zip` du 12 décembre 2026 et sur le cahier des charges
local révisé. Le rapport détaillé suit le modèle du kit dans
`../tmp/design-reference/visibilite-alain-lebret-kit/livrables/AX-02/`.
Les instructions directes d’Alain et ses corrections d’identité prévalent sur les
propositions anciennes du kit. Les trois fiches scientifiques pilotes d’AX-03
restent hors livraison : leur validation dans les manuscrits n’est pas établie.
