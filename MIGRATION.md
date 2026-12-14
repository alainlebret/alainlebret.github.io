# Correspondance des URL et contenus conservés

Origine : `../old-alainlebret.github.io`, conservé sans modification.
Destination : le présent dossier `alainlebret.github.io`, branche
`feat/site-bilingue-alainlebret-com`. Domaine canonique : `https://alainlebret.com`.
Référence : `5382c3bfa98d6e25ab5f36b9506adc3113c02325` sur `origin/master`.

## Pages historiques

| Adresse historique | Nouvelle adresse | Traitement |
| --- | --- | --- |
| `/` ou `/index.html` | `/` | Nouvelle page d’accueil française ; anglais sous `/en/`. |
| `/resume.html` | `/en/about/` | Redirection HTML avec lien de repli, canonical et noindex. |
| `/teaching.html` | `/en/training/` | Redirection HTML ; anciens TP retirés de la sélection. |
| `/projects.html` | `/en/projects/` | Redirection HTML ; exemples détaillés sous `/en/projects/examples/`. |
| `/publications.html` | `/en/publications/` | Redirection HTML ; références conservées et classées par type. |
| `/404.html` | `/404.html` | Page d’erreur française, équivalent `/en/404.html`. |
| `/courses/*` | Identique | PDF et fichiers conservés à l’identique. |
| `/figures/*` | Identique | Images, scripts sources et données de mesure conservés à l’identique. |
| `/google1db3c865cbee7f37.html` | Identique | Fichier historique de vérification de propriété conservé. |

Les redirections des anciennes pages restent vers l’anglais, leur langue
d’origine. Les nouvelles pages FR/EN possèdent des canonicals distincts et des
alternates réciproques. Aucun choix automatique selon la langue du navigateur.
Les projets hébergés dans d’autres dépôts (`/os/`, `/digitopo/`, `/pink26/`)
restent des liens externes absolus et ne sont pas remplacés par des copies.

## Contenu

- Les deux livres sont présentés comme des manuels pédagogiques en préparation.
- Les références de recherche (revues, communications, thèse, rapport) restent
  distinctes des manuels ; les archives de logiciels ont leur propre section.
- Les cinq projets sont conservés avec une présentation FR/EN. Le code des
  exemples, les figures, les tableaux de mesures et leurs conditions sont
  accessibles sur une page détaillée anglaise. Son accès français est clairement
  annoté ; aucun `hreflang` ne prétend à une traduction intégrale inexistante.
- La présentation de `claude-agents` reste factuelle et indique son statut bêta,
  sans reprendre les effectifs d’agents ni promettre une validation automatique.
- Les supports de cours existants sont conservés. Les anciens TP restent
  accessibles par leurs adresses historiques mais sont absents des nouvelles
  listes. Les TP réécrits de `~/Documents/academic/teaching` seront intégrés plus tard.
- Les gabarits de recherche fictifs commentés de l’ancienne page projets ne sont
  pas repris. Aucune couverture de livre ni adresse de courriel n’est inventée.

Les scripts historiques `figures/project_examples.py` et
`figures/project_timings.py` sont gardés comme sources de provenance. Ils ciblent
l’ancienne mise en page de `projects.html` : ne pas les lancer pour reconstruire
le nouveau portail. Une actualisation des expériences doit d’abord être revue,
puis reportée dans `src/content/en/project-examples.html` et les données concernées.

## Avant publication

Relire les textes et la traduction ; vérifier les liens externes, les droits et
les versions des supports de cours ; intégrer les nouveaux TP lors de l’étape
prévue. Leurs anciens fichiers ne constituent pas les nouveaux supports.
Les licences des différents documents et dépôts restent propres à ces contenus ;
aucune licence globale de réutilisation n’a été inventée pour le portail.


## Domaine, configuration et retour arrière

`CNAME` reste exactement celui du dépôt GitHub : `alainlebret.com`, sans ajout
ou suppression de caractère. `_config.yml`, `.gitattributes` et le workflow
`.github/workflows/links.yml` sont également conservés à l’identique. Ni les
réglages GitHub Pages ni les DNS ne sont modifiés.

Les pages de la refonte ont leur canonical et leurs alternates sous
`https://alainlebret.com`. L’ancien nom GitHub Pages reste dans certains liens
externes vers les autres dépôts de documentation ; il n’est pas une origine
canonique du portail. Les redirections HTML historiques gardent un lien de repli
et ne dépendent pas de JavaScript. Le domaine lui-même reste géré par la
configuration existante, sans nouvelle redirection DNS.

Avant une éventuelle intégration, vérifier le diff limité à la branche de
refonte. Pour annuler après intégration, effectuer un revert du commit de refonte
sans retirer le `CNAME`, puis utiliser le mécanisme de publication déjà en place.
Aucun reset de `master`, push forcé ou changement du domaine n’est nécessaire.
Avant publication, abandonner simplement la branche remet à disposition l’état
GitHub initial ; la copie du précédent travail local est également conservée
hors du dépôt dans `../tmp/site-before-domain-20261214/`.
