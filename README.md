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
- `src/data/projects.json` : présentations FR/EN des logiciels.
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

Les deux manuels sont en préparation. Leur fiche présente le contenu et la
diffusion prévue, avec un PDF en libre accès sur HAL sous réserve d’acceptation
et une édition papier via Amazon KDP. Ajouter les liens quand ils sont publics
et vérifiés.

Les supports de cours et de TP restent accessibles aux étudiants inscrits sur
Moodle. La copie historique `../old-alainlebret.github.io/courses/` conserve
les anciens PDF.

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

## Mettre à jour le site sur GitHub

Quand la refonte est prête, vérifier `make` et `git status --short` dans le
dossier du site. Publier les changements de la branche de refonte et ouvrir une
pull request vers `master`.

```sh
git add -A
git diff --cached --stat
git commit -m "Alléger le contenu du site personnel"
git push -u origin feat/site-bilingue-alainlebret-com
```

Dans **Settings → Pages**, vérifier que la source de publication est
`master` à la racine du dépôt. Après validation de la pull request et de
son contrôle automatique, la fusion déclenche le déploiement. Garder
`alainlebret.com` comme domaine personnalisé.

Après le déploiement, vérifier les accueils français et anglais et le
[sitemap](https://alainlebret.com/sitemap.xml). Dans Search Console, soumettre
ce sitemap et demander l’indexation de l’accueil canonique.

## Vérifications

`make check` contrôle les liens locaux et leurs ancres, les métadonnées, les
alternates FR/EN réciproques, les identifiants HTML, les statuts des manuels,
l’absence des PDF de cours archivés et le contenu du sitemap.

Les références scientifiques et les liens externes font l’objet de vérifications distinctes.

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
