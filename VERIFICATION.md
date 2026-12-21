# Vérification de la version locale

Date : 14 décembre 2026. Branche : `feat/site-bilingue-alainlebret-com`.
Référence : `5382c3bfa98d6e25ab5f36b9506adc3113c02325` (`origin/master`).

## Contrôles effectués

- `make` : 27 fichiers HTML, dont 19 pages indexables, deux index d’articles
  `noindex`, deux pages d’erreur et quatre redirections historiques.
- 483 liens locaux et leurs ancres, 44 liens de langue réciproques, 19 entrées
  du sitemap : aucune erreur. Titres, descriptions, canonical, hreflang, textes
  alternatifs, identifiants et JSON-LD vérifiés.
- Canonical, hreflang, Open Graph et sitemap sous `https://alainlebret.com`.
- `CNAME`, `_config.yml`, `.gitattributes` et `.github/workflows/links.yml`
  identiques octet pour octet à `origin/master`. Aucun `.nojekyll` ajouté.
- 28 fichiers historiques (PDF, figures, scripts et données) identiques
  à la copie ancienne. Objets Git LFS vérifiés par `git lfs fsck`.
- Statuts des manuels : en préparation, sans faux dépôt HAL ni lien de commande.
- Les anciens TP sont absents des nouvelles listes. Leur récupération depuis
  les sources réécrites est reportée selon la demande d’Alain.

## Navigateur et captures

`make browser-check` a été exécuté avec Playwright déjà disponible et un profil
Brave headless isolé (moteur 159.0.8154.59). Le serveur local est le site
réel sur `http://127.0.0.1:8765`, sans copies `file://` ni modifications des
onglets du propriétaire.

- 92 contrôles page/largeur, à 320, 390, 768 et 1440 px.
- Aucun débordement horizontal ni image cassée dans les vues contrôlées.
  Les images différées ont été demandées et décodées par le contrôle.
- Navigation FR/EN de l’accueil et des deux manuels vers leur page équivalente.
- Clavier : lien d’évitement et focus sur le contenu ; ouverture d’un détail de
  formation avec Entrée.
- Quatre redirections HTML historiques et deux réponses 404 locales vérifiées.
- Dix captures PNG conservées dans `../tmp/review-20261214/screenshots/`.
- Aucune erreur JavaScript de page observée.

Les captures des accueils FR/EN, du mobile 320 px et de la formation française
sur grand écran ont également été examinées visuellement. Les rôles de texte
contrôlés ont un contraste calculé d’au moins **5,15:1** ; ce contrôle ciblé
n’est pas un audit WCAG complet.

Preuves : `../tmp/review-20261214/browser-check.json`, `contrast-check.json` et
`provenance.json`. Le rapport de mission détaillé est dans le kit extrait,
`../tmp/design-reference/visibilite-alain-lebret-kit/livrables/AX-02/`.

## Revue indépendante

Une revue distincte en lecture seule n’a relevé aucun problème bloquant de code
ou de contenu. Ses corrections mineures ont été appliquées : hiérarchie du
sous-titre des temps de calcul, mise à jour des documents et comptage explicite
des pages non indexables. Le débordement d’une image historique à 320 px a été
corrigé, puis le parcours navigateur complet a réussi.

## Limites

- Aucun test de lecteur d’écran ni audit WCAG exhaustif, ni test Safari/Firefox
  ou sur téléphone physique.
- Les temps observés sont ceux d’un serveur local ; aucun score de performance
  de production n’est revendiqué.
- Les références et liens externes hérités ne sont pas tous revérifiés. Le
  domaine public a répondu en HTTPS avec HTTP 200 ; aucun réglage n’a été modifié.
- Les expériences historiques ne sont pas recalculées.
- Les trois fiches scientifiques pilotes de l’axe AX-03 ne sont pas intégrées :
  leur validation dans les manuscrits n’est pas établie. Aucun texte de manuscrit
  n’est inventé ni annoncé comme disponible.
- Le kit utilisé est la copie d’archive retrouvée dans Téléchargements. Un
  éventuel dépôt de pilotage plus récent reste à confronter à cette livraison.

Aucun push, déploiement, changement DNS ou service payant.


## Révision éditoriale de la rubrique Articles

Les trois intitulés génériques ont été remplacés par quatre sujets proposés,
avec un angle détaillé et une provenance interne dans `src/data/article-projects.json`.
Ils concernent une simulation multiprocessus, le comptage de noyaux cellulaires,
les surfaces d’occupation du sol autour d’Arcachon et les comparaisons C/Rust.
Les sources préparatoires ne sont pas assimilées à des expériences complètement
validées ; aucun résultat nouveau ni article achevé n’est annoncé. Les deux
index restent `noindex`. Les captures incluent désormais Articles FR sur grand
écran et Articles EN en largeur mobile.

La relecture distincte a confirmé la cohérence FR/EN et l’absence de surpromesse.
Deux précisions ont été appliquées : la carte automatisée sert de comparaison,
sans être présentée comme une vérité terrain, et les identifiants des fiches de
l’étude multiprocessus ont été corrigés dans la provenance interne.

L’introduction d’enseignement utilise la formulation demandée par Alain :
langages de programmation, programmation système Unix et traitement d’images.

## Relecture et allègement du 21 décembre 2026

- `make` vérifie 23 pages HTML, 371 liens locaux, 36 liens de langue réciproques
  et 17 URL canoniques dans le sitemap.
- Les quatre redirections historiques renvoient à une page valide. Les adresses
  des 15 anciens PDF de cours et de TP sont retirées avec leurs liens.
- Le contrôle sous Brave comporte 76 vérifications de pages à quatre largeurs
  d’écran, la navigation bilingue, le clavier et les réponses 404.
- La copie historique des 15 PDF est vérifiée dans
  `../old-alainlebret.github.io/courses/`. Les formulations et brouillons
  retirés sont récupérables dans la version précédente du dépôt.
