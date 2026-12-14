#!/usr/bin/env python3
"""Build the bilingual, dependency-free GitHub Pages site.

Run from any directory. The generated HTML is committed alongside the sources;
GitHub Pages only needs to serve files, with no build-time service dependency.
"""

from html import escape
import json
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = (ROOT / 'CNAME').read_text().strip()
if DOMAIN != 'alainlebret.com':
    raise ValueError('The preserved CNAME must contain alainlebret.com.')
ORIGIN = 'https://' + DOMAIN
TEMPLATE = Template((ROOT / "src/templates/base.html").read_text())
DATA = {name: json.loads((ROOT / f"src/data/{name}.json").read_text())
        for name in ("books", "courses", "projects", "publications", "training")}
ROUTES = {
    "home": ("/", "/en/"),
    "books": ("/livres/", "/en/books/"),
    "training": ("/formations/", "/en/training/"),
    "articles": ("/articles/", "/en/articles/"),
    "experiments": ("/experimentations/", "/en/experiments/"),
    "projects": ("/projets/", "/en/projects/"),
    "publications": ("/publications/", "/en/publications/"),
    "about": ("/a-propos/", "/en/about/"),
    "404": ("/404.html", "/en/404.html"),
}
LABELS = {
    "home": ("Accueil", "Home"),
    "books": ("Livres et ressources", "Books & Resources"),
    "training": ("Formations", "Training"),
    "articles": ("Articles", "Articles"),
    "experiments": ("Expérimentations", "Experiments"),
    "projects": ("Projets", "Projects"),
    "publications": ("Publications scientifiques", "Research Publications"),
    "about": ("À propos", "About"),
}
STATUSES = {
    "preparation": ("En préparation", "In preparation"),
    "online": ("Disponible en ligne", "Available online"),
    "beta": ("Disponible en ligne · Bêta", "Available online · Beta"),
    "proposed": ("Projet de formation", "Proposed course"),
}
GENERATED = []


def tr(lang, fr, en):
    return fr if lang == "fr" else en


def route(key, lang):
    return ROUTES[key][lang == "en"]


def label(key, lang):
    return LABELS[key][lang == "en"]


def link(url, text, cls=""):
    attr = f' class="{escape(cls)}"' if cls else ""
    return f'<a href="{escape(url, quote=True)}"{attr}>{escape(text)}</a>'


def arrow_link(url, text, cls="text-link"):
    return f'<a class="{cls}" href="{escape(url, quote=True)}">{escape(text)} <span aria-hidden="true">→</span></a>'


def badge(status, lang):
    return f'<span class="status status-{status}">{escape(STATUSES[status][lang == "en"])}</span>'


def heading(lang, key, title, intro):
    return (f'<section class="page-heading container"><p class="eyebrow">{escape(key)}</p>'
            f'<h1>{escape(title)}</h1><p class="page-intro">{intro}</p></section>')


def links(items, lang):
    return '<ul class="resource-links">' + ''.join(
        f'<li>{link(item["url"], item[lang])}</li>' for item in items) + '</ul>'


def book_cards(lang, level=3):
    cards = []
    for i, book in enumerate(DATA["books"], 1):
        text = book[lang]
        cards.append(f'''<article class="book-card">
          <div class="card-top"><span class="resource-number" aria-hidden="true">0{i}</span>{badge(book['status'], lang)}</div>
          <p class="eyebrow">{escape(text['topic'])}</p>
          <h{level}>{link(text['path'], book['title'])}</h{level}>
          <p>{escape(text['description'])}</p>
          <div class="card-bottom"><span>{tr(lang, 'Manuel pratique · Français', 'Practical manual · French')}</span>
          {arrow_link(text['path'], tr(lang, 'Présentation', 'About the manual'))}</div>
        </article>''')
    return '<div class="book-grid">' + ''.join(cards) + '</div>'


def distribution(lang):
    titles = tr(lang, ['HTML gratuit', 'PDF dans HAL', 'Version papier'],
                ['Free HTML', 'PDF in HAL', 'Print edition'])
    bodies = tr(lang, [
        'Lecture gratuite envisagée sur ce site personnel.',
        'Dépôt des versions stables envisagé, sous réserve d’acceptation.',
        'Autoédition et impression à la demande envisagées via Amazon KDP.'
    ], [
        'Free reading planned on this personal website.',
        'Deposit of stable versions planned, subject to acceptance.',
        'Self-published print-on-demand editions planned through Amazon KDP.'
    ])
    return '<div class="distribution-grid">' + ''.join(
        f'<div><span class="step-number" aria-hidden="true">0{i+1}</span><h3>{title}</h3><p>{body}</p></div>'
        for i, (title, body) in enumerate(zip(titles, bodies))) + '</div>'


def home(lang):
    name = tr(lang, 'Enseignant en informatique', 'PhD, Lecturer in Computer Science')
    signature = tr(lang, 'Comprendre,<br>expérimenter,<br><span>programmer.</span>',
                   'Understand.<br>Experiment.<br><span>Build.</span>')
    intro = tr(lang,
        'J’enseigne l’informatique et développe des manuels pratiques et des ressources pédagogiques à partir de mes activités d’enseignement et d’expérimentation.',
        'I teach computer science and develop practical manuals and educational resources based on my teaching and experiments.')
    areas = tr(lang, ['Programmation système', 'Traitement d’images', 'Intelligence artificielle classique', 'Expérimentations en Rust'],
               ['Systems programming', 'Image processing', 'Classical artificial intelligence', 'Experiments in Rust'])
    topics = ''.join(f'<li>{x}</li>' for x in areas)
    content = f'''<section class="hero container">
      <div class="hero-copy"><p class="eyebrow">{tr(lang, 'Informatique · Enseignement · Expérimentation', 'Computer science · Teaching · Experiments')}</p>
      <h1>{signature}</h1><p class="hero-intro">{intro}</p>
      <div class="actions">{arrow_link(route('books', lang), label('books', lang), 'button')}
      {arrow_link(route('training', lang), tr(lang, 'Les enseignements', 'Teaching'))}</div></div>
      <aside class="profile-panel" aria-labelledby="profile-name">
        <div class="profile-id"><img src="/figures/al2.jpg" width="80" height="80" alt="{tr(lang, 'Portrait d’Alain Lebret', 'Portrait of Alain Lebret')}"><div><h2 id="profile-name">Alain Lebret</h2><p>{name}</p></div></div>
        <p class="profile-location">ENSICAEN · Caen, France</p><div class="profile-rule"></div>
        <p class="eyebrow">{tr(lang, 'Domaines de travail', 'Areas of work')}</p><ul class="area-list">{topics}</ul>
        {arrow_link(route('about', lang), tr(lang, 'Parcours et démarche', 'Background and approach'))}
      </aside>
    </section>
    <section class="section section-tinted"><div class="container">
      <div class="section-heading"><div><p class="eyebrow">{tr(lang, 'Écrire pour transmettre', 'Writing to teach')}</p><h2>{label('books', lang)}</h2></div>
      {arrow_link(route('books', lang), tr(lang, 'Toutes les ressources', 'All resources'))}</div>
      <p class="section-intro">{tr(lang, 'Deux manuels pratiques en préparation, pour relier les principes, le code et l’expérience.', 'Two practical manuals in preparation, connecting principles, code and experiments.')}</p>
      {book_cards(lang)}
      <p class="section-note">{tr(lang, 'La lecture HTML gratuite, le dépôt de PDF stables dans HAL et l’autoédition papier sont envisagés. Aucun de ces formats n’est disponible à ce jour.', 'Free HTML reading, stable PDF deposits in HAL and self-published print editions are planned. None of these formats is currently available.')}</p>
    </div></section>
    <section class="section container"><div class="section-heading"><div><p class="eyebrow">{tr(lang, 'Apprendre par la pratique', 'Learning through practice')}</p><h2>{tr(lang, 'Enseignements et projets', 'Teaching and projects')}</h2></div></div>
      <div class="feature-grid">
        <article class="feature-card"><span class="feature-index" aria-hidden="true">A</span><h3>{tr(lang, 'Supports d’enseignement', 'Teaching materials')}</h3>
        <p>{tr(lang, 'Programmation système, outils de développement, Python, intelligence artificielle et traitement d’images. Des supports de cours et des dépôts de code à consulter.', 'Systems programming, development tools, Python, artificial intelligence and image processing. Lecture notes and code repositories to explore.')}</p>
        {arrow_link(route('training', lang), tr(lang, 'Consulter les supports', 'Browse teaching materials'))}</article>
        <article class="feature-card"><span class="feature-index" aria-hidden="true">B</span><h3>{tr(lang, 'Logiciels et expérimentations', 'Software and experiments')}</h3>
        <p>{tr(lang, 'Topologie discrète, analyse d’images, intelligence artificielle classique et expérimentations en Rust. Le code, les exemples et les mesures permettent d’examiner les méthodes.', 'Digital topology, image analysis, classical artificial intelligence and experiments in Rust. Code, examples and measurements provide ways to examine the methods.')}</p>
        {arrow_link(route('projects', lang), tr(lang, 'Voir les projets', 'View projects'))}</article>
      </div>
    </section>
    <section class="method-strip"><div class="container method-inner"><h2>{tr(lang, 'Une démarche documentée.', 'A documented approach.')}</h2><p>{tr(lang, 'Expliquer les mécanismes, préciser les hypothèses, partager le code et discuter les limites des résultats.', 'Explain mechanisms, state assumptions, share code and discuss the limits of the results.')}</p>
    {arrow_link(route('about', lang) + '#demarche', tr(lang, 'La démarche', 'The approach'))}</div></section>'''
    return content


def books(lang):
    content = heading(lang, tr(lang, 'Ressources pédagogiques', 'Educational resources'), label('books', lang), tr(lang,
        'Des manuels pratiques issus de mes activités d’enseignement et d’expérimentation. Ils s’adressent aux étudiants, aux enseignants, aux ingénieurs et aux développeurs.',
        'Practical manuals based on my teaching and experiments, intended for students, educators, engineers and developers.'))
    content += f'<section class="container content-section">{book_cards(lang, level=2)}</section>'
    content += f'''<section class="section section-tinted"><div class="container"><p class="eyebrow">{tr(lang, 'Diffusion envisagée', 'Planned distribution')}</p>
      <h2>{tr(lang, 'Trois formats, un statut explicite.', 'Three formats, explicit availability.')}</h2>{distribution(lang)}
      <p class="section-note">{tr(lang, 'Les deux manuels sont en préparation. Aucun dépôt HAL ni aucune édition imprimée ne sont annoncés comme disponibles. HAL est une archive ouverte ; Amazon KDP est un service d’autoédition et d’impression à la demande. Ces canaux ne constituent pas une validation scientifique.', 'Both manuals are in preparation. No HAL deposit or print edition is listed as available. HAL is an open archive; Amazon KDP is a self-publishing and print-on-demand service. These channels do not constitute scientific validation.')}</p></div></section>'''
    content += f'''<section class="section container narrow"><h2>{tr(lang, 'Autres ressources', 'Other resources')}</h2><p>{tr(lang, 'Les supports de cours déjà disponibles sont regroupés dans la rubrique Enseignements et formations. Les travaux de recherche disposent d’un index distinct.', 'Existing lecture notes are listed under Teaching and training. Research work has a separate index.')}</p>
      <div class="actions">{arrow_link(route('training', lang), tr(lang, 'Supports d’enseignement', 'Teaching materials'))}{arrow_link(route('publications', lang), label('publications', lang))}</div></section>'''
    return content


def book_page(book, lang):
    text = book[lang]
    content = f'<div class="container breadcrumb">{link(route("books", lang), "← " + label("books", lang))}</div>'
    content += heading(lang, tr(lang, 'Manuel pratique · Français', 'Practical manual · French'), book['title'], escape(text['subtitle']))
    content += f'<div class="container book-status">{badge(book["status"], lang)}</div>'
    objectives = ''.join(f'<li>{escape(item)}</li>' for item in text['objectives'])
    content += f'''<div class="container detail-layout"><article class="prose">
      <p class="lead-paragraph">{escape(text['description'])}</p>
      <h2>{tr(lang, 'Objectifs du manuel', 'Manual objectives')}</h2><ul>{objectives}</ul>
      <h2>{tr(lang, 'Démarche pédagogique', 'Teaching approach')}</h2><p>{tr(lang, 'Le travail de préparation associe explications, exemples de code et expériences. Les références, les conditions d’exécution et les limites des méthodes doivent permettre d’examiner et de reproduire les résultats.', 'The preparation combines explanations, code examples and experiments. References, execution conditions and method limitations are intended to support examination and reproduction of the results.')}</p>
      <p>{tr(lang, 'Il s’agit d’un manuel pédagogique, présenté séparément des publications scientifiques de recherche.', 'This is an educational manual, listed separately from scientific research publications.')}</p>
      <h2>{tr(lang, 'Version et réutilisation', 'Version and reuse')}</h2>
      <p>{tr(lang, 'Aucune version publique n’est disponible à ce jour. La version, les conditions de réutilisation et les liens vers le code seront précisés lors de la mise en ligne. Aucun ISBN ni aucune date de parution ne sont annoncés.', 'No public version is currently available. Version information, reuse conditions and links to code will be specified when the content becomes available. No ISBN or publication date has been announced.')}</p>
      {f'<p class="note">The manual is being prepared in French. The English rendering of its title in the URL is a working translation; it does not indicate an English edition.</p>' if lang == 'en' else ''}
      </article><aside class="availability" aria-labelledby="availability-title"><p class="eyebrow">{tr(lang, 'Accès au manuel', 'Access to the manual')}</p><h2 id="availability-title">{tr(lang, 'Formats et diffusion', 'Formats and distribution')}</h2>
      <dl>
        <div><dt>HTML</dt><dd><strong>{tr(lang, 'Non disponible à ce jour', 'Not currently available')}</strong><span>{tr(lang, 'Lecture gratuite envisagée sur ce site.', 'Free reading planned on this website.')}</span></dd></div>
        <div><dt>PDF · HAL</dt><dd><strong>{tr(lang, 'Non déposé', 'Not deposited')}</strong><span>{tr(lang, 'Dépôt d’une version stable envisagé, sous réserve d’acceptation.', 'Deposit of a stable version planned, subject to acceptance.')}</span></dd></div>
        <div><dt>{tr(lang, 'Papier · Amazon KDP', 'Print · Amazon KDP')}</dt><dd><strong>{tr(lang, 'Non disponible à ce jour', 'Not currently available')}</strong><span>{tr(lang, 'Autoédition et impression à la demande envisagées.', 'Self-publishing and print-on-demand planned.')}</span></dd></div>
      </dl><p class="note">{tr(lang, 'HAL est une archive ouverte. KDP est un service d’autoédition. Ni le dépôt ni la diffusion papier ne constituent une validation scientifique.', 'HAL is an open archive. KDP is a self-publishing service. Neither deposit nor print distribution constitutes scientific validation.')}</p></aside></div>'''
    return content


def training(lang):
    content = heading(lang, tr(lang, 'Transmission', 'Teaching'), tr(lang, 'Enseignements et formations', 'Teaching and training'), tr(lang,
        'Des activités d’enseignement en informatique et des projets de formation pour les ingénieurs et les développeurs, fondés sur la pratique et l’expérimentation.',
        'Computer science teaching and proposed training for engineers and developers, based on practice and experiments.'))
    content += f'<section class="container content-section"><h2>{tr(lang, "Formation professionnelle", "Professional training")}</h2><p class="section-intro">{tr(lang, "Les thèmes ci-dessous sont des projets de formation. Aucune session n’est ouverte à l’inscription et aucun tarif n’est annoncé. Les modalités seront précisées lorsqu’une offre sera confirmée.", "The topics below are proposed courses. No session is open for registration and no price has been announced. Arrangements will be specified when an offering is confirmed.")}</p><div class="training-grid">'
    for item in DATA['training']:
        text = item[lang]
        objectives = ''.join(f'<li>{escape(objective)}</li>' for objective in text['objectives'])
        content += f'''<article class="listing-card">{badge(item['status'], lang)}<h3>{escape(text['title'])}</h3><p>{escape(text['description'])}</p>
          <dl class="training-meta"><dt>{tr(lang, 'Public', 'Audience')}</dt><dd>{escape(text['audience'])}</dd><dt>{tr(lang, 'Prérequis', 'Prerequisites')}</dt><dd>{escape(text['prerequisites'])}</dd></dl>
          <details><summary>{tr(lang, 'Objectifs envisagés', 'Proposed objectives')}</summary><ul class="training-objectives">{objectives}</ul></details></article>'''
    content += f'</div><div class="actions">{arrow_link(route("about", lang) + "#contact", tr(lang, "Échanger sur une intervention", "Discuss a training opportunity"))}</div><p class="note">{tr(lang, "Une intervention personnelle ou un projet de formation ne constitue pas une offre institutionnelle de l’ENSICAEN. Le cadre et l’organisme porteur seront précisés pour chaque offre confirmée.", "A personal teaching proposal is not an institutional ENSICAEN offering. The arrangements and provider will be specified for each confirmed course.")}</p></section>'
    content += f'<div class="container"><h2>{tr(lang, "Supports de mes enseignements", "Materials from my teaching")}</h2><p class="section-intro">{tr(lang, "Les supports de cours et dépôts de code ci-dessous proviennent de mes enseignements à l’ENSICAEN. La langue et le format sont indiqués pour chaque lien.", "The lecture notes and code repositories below come from my teaching at ENSICAEN. Each link indicates the language and format.")}</p></div>'
    content += f'''<div class="container"><aside class="notice"><h2>{tr(lang, 'Travaux pratiques : intégration à venir', 'Practical work: integration pending')}</h2><p>{tr(lang, 'Les travaux pratiques ont été réécrits. Leur intégration sur ce site est prévue ultérieurement ; les anciennes fiches ne sont pas proposées dans cette sélection.', 'The practical assignments have been rewritten. Their integration into this website is planned for later; the previous handouts are not included in this selection.')}</p></aside></div>'''
    cards = []
    for course in DATA['courses']:
        tags = course['tags']
        if course['id'] == 'python':
            tags = tr(lang, 'Python · Apprentissage automatique', 'Python · Machine learning')
        cards.append(f'''<article class="listing-card" id="{course['id']}"><div class="listing-meta"><p class="eyebrow">{escape(tags)}</p>{badge(course['status'], lang)}</div>
          <h2>{escape(course[lang]['title'])}</h2><p>{escape(course[lang]['description'])}</p>{links(course['links'], lang)}</article>''')
    content += '<section class="container listing-grid content-section">' + ''.join(cards) + '</section>'
    content += f'''<section class="section section-tinted"><div class="container narrow"><p class="eyebrow">{tr(lang, 'Formation professionnelle', 'Professional training')}</p><h2>{tr(lang, 'Thèmes d’intervention', 'Training topics')}</h2>
      <p>{tr(lang, 'Programmation système, concurrence et performances, traitement d’images : des thèmes pouvant donner lieu à des interventions fondées sur la pratique et l’expérimentation. L’intelligence artificielle classique et les expérimentations en Rust complètent les thèmes de mes ressources d’enseignement.', 'Systems programming, concurrency and performance, and image processing are possible topics for hands-on training and experiments. Classical artificial intelligence and experiments in Rust are additional topics covered in my teaching resources.')}</p>
      <p>{tr(lang, 'Aucune session ouverte à l’inscription n’est annoncée sur ce site. Les offres éventuelles préciseront leurs objectifs, leur public, leurs prérequis, leur langue et leurs modalités.', 'No session open for registration is announced on this website. Any future offering will specify its objectives, audience, prerequisites, language and arrangements.')}</p>
      {arrow_link(route('about', lang) + '#contact', tr(lang, 'Échanger sur une intervention', 'Discuss a training opportunity'))}</div></section>'''
    return content


def projects(lang):
    content = heading(lang, tr(lang, 'Code et méthodes', 'Code and methods'), label('projects', lang), tr(lang,
        'Des logiciels développés pour l’enseignement et l’expérimentation. Les dépôts de code et la documentation permettent d’examiner leur fonctionnement et leurs conditions d’utilisation.',
        'Software developed for teaching and experiments. Source repositories and documentation provide ways to examine how the software works and the conditions for using it.'))
    cards = []
    for project in DATA['projects']:
        cards.append(f'''<article class="listing-card" id="{project['id']}"><div class="listing-meta"><p class="eyebrow">{escape(project['tags'])}</p>{badge(project['status'], lang)}</div>
          <h2>{project['id']}</h2><p>{escape(project[lang]['description'])}</p>{links(project['links'], lang)}</article>''')
    content += '<section class="container listing-grid content-section">' + ''.join(cards) + '</section>'
    content += f'''<section class="section section-tinted"><div class="container narrow"><p class="eyebrow">{tr(lang, 'Observer et mesurer', 'Observe and measure')}</p><h2>{tr(lang, 'Exemples et mesures', 'Examples and measurements')}</h2>
      <p>{tr(lang, 'Les exemples de topologie discrète, les résultats visuels et les tableaux de temps de calcul de l’ancien site sont conservés avec leur code et leurs conditions de mesure. Cette page détaillée est en anglais.', 'The previous website’s digital topology examples, visual results and computation-time tables are retained with their code and measurement conditions.')}</p>
      <div class="actions">{arrow_link('/en/projects/examples/', tr(lang, 'Consulter les exemples et mesures (anglais)', 'View examples and measurements'))}
      {arrow_link(route('experiments', lang), label('experiments', lang))}</div></div></section>'''
    return content


def articles(lang):
    content = heading(lang, tr(lang, 'Notes techniques', 'Technical notes'), label('articles', lang), tr(lang,
        'Des explications techniques pour relier les mécanismes informatiques, leur mise en œuvre et l’analyse des résultats.',
        'Technical explanations connecting computing mechanisms, their implementation and the analysis of results.'))
    topics = tr(lang, ['Mise à jour perdue d’un compteur', 'Limites du rehaussement d’images', 'Mesure de l’accélération parallèle'],
                ['Lost counter updates', 'Limits of image enhancement', 'Measuring parallel speedup'])
    content += f'''<section class="container narrow content-section"><p>{tr(lang, 'Cette rubrique est en préparation. Les sujets ci-dessous sont envisagés ; aucun article n’est encore proposé à la lecture.', 'This section is in preparation. The topics below are planned; no article is available to read yet.')}</p><ul class="planned-list">'''
    content += ''.join(f'<li><h2>{x}</h2>{badge("preparation", lang)}</li>' for x in topics) + '</ul>'
    content += f'<p>{tr(lang, 'Des exemples de code et des mesures sont déjà accessibles dans les projets.', 'Code examples and measurements are already available in the projects.')}</p>{arrow_link(route("projects", lang), label("projects", lang))}</section>'
    return content


def experiments(lang):
    content = heading(lang, tr(lang, 'Méthodes et résultats', 'Methods and results'), label('experiments', lang), tr(lang,
        'Des expériences pour observer les effets d’un algorithme, comparer des implémentations et discuter les conditions d’une mesure.',
        'Experiments to observe an algorithm’s effects, compare implementations and discuss measurement conditions.'))
    content += f'''<section class="container narrow content-section">{badge('online', lang)}<h2>{tr(lang, 'Topologie discrète et temps de calcul', 'Digital topology and computation times')}</h2>
      <p>{tr(lang, 'Les exemples digitopo et pink26 associent code, résultats visuels et tableaux de mesures. Les versions des bibliothèques, les machines et le protocole de mesure sont indiqués sur la page détaillée en anglais.', 'The digitopo and pink26 examples combine code, visual results and measurement tables. Library versions, machines and the measurement protocol are listed on the detailed examples page.')}</p>
      {arrow_link('/en/projects/examples/', tr(lang, 'Code, figures et mesures (anglais)', 'Code, figures and measurements'))}
      <h2>{tr(lang, 'Lire les résultats avec leur contexte', 'Read results in context')}</h2><p>{tr(lang, 'Un temps de calcul dépend des données, du matériel, des versions et du protocole. Les résultats conservés décrivent les conditions indiquées ; ils ne constituent pas une garantie de performance sur un autre système.', 'Computation times depend on data, hardware, versions and protocol. The retained results describe the stated conditions; they do not guarantee performance on another system.')}</p></section>'''
    return content


def publications(lang):
    content = heading(lang, tr(lang, 'Recherche', 'Research'), label('publications', lang), tr(lang,
        'Travaux de recherche en analyse d’images médicales, notamment sur la mesure des volumes du liquide cérébrospinal en IRM. Les manuels pédagogiques figurent dans une rubrique distincte.',
        'Research in medical image analysis, particularly the measurement of cerebrospinal fluid volumes in MRI. Educational manuals are listed in a separate section.'))
    content += f'<div class="container publication-layout"><aside class="publication-aside"><p>ORCID</p>{link("https://orcid.org/0000-0002-3566-2261", "0000-0002-3566-2261")}<p>{link(route("books", lang), label("books", lang))}</p></aside><div>'
    titles = {'Software': ('Logiciels archivés', 'Archived software'),
              'Journal articles': ('Articles de revues', 'Journal articles'),
              'Conference papers': ('Communications scientifiques', 'Conference papers'),
              'Thesis': ('Thèse de doctorat', 'Doctoral thesis'),
              'Technical report': ('Rapport technique', 'Technical report')}
    sections = sorted(DATA['publications'], key=lambda x: x['title'] == 'Software')
    for section in sections:
        title = tr(lang, *titles[section['title']])
        content += f'<section class="publication-section"><h2>{title}</h2><ol class="publication-list">'
        for entry in section['entries']:
            entry_links = entry['links'].replace('href="projects.html"', f'href="{route("projects", lang)}"')
            entry_links = entry_links.replace('>Portfolio<', f'>{label("projects", lang)}<')
            venue = entry['venue']
            authors = entry['authors']
            status = tr(lang, 'Disponible en ligne', 'Available online') if entry_links else tr(lang, 'Publiée · accès en ligne non renseigné', 'Published · online access not listed')
            if section['title'] in ('Journal articles', 'Conference papers') and entry_links:
                status = tr(lang, 'Publiée · référence en ligne', 'Published · reference online')
            if section['title'] in ('Thesis', 'Technical report'):
                status = tr(lang, 'Déposée sur HAL', 'Deposited in HAL')
                if section['title'] == 'Thesis':
                    venue = tr(lang, 'Doctorat en signal, image, automatique, Université Paris-Est, soutenu le 5 décembre 2013', 'PhD in “signal, image, automatique”, Université Paris-Est, defended on 5 December 2013')
                    authors = authors.replace('supervisor:', tr(lang, 'direction :', 'supervisor:'))
            elif section['title'] == 'Software':
                status = tr(lang, 'Archivé sur Zenodo', 'Archived in Zenodo')
                venue = tr(lang, 'Logiciel archivé sur Zenodo (toutes versions)', 'Software archived in Zenodo (all versions)')
            content += f'''<li><span class="publication-year">{entry['year']}</span><div><h3>{entry['title']}</h3><p class="authors">{authors}</p><p>{venue}</p><p class="publication-status">{status}</p>{f'<p class="citation-links">{entry_links}</p>' if entry_links else ''}</div></li>'''
        content += '</ol></section>'
    content += f'<p class="note">{tr(lang, 'Les références sont reprises du site précédent. Un dépôt dans HAL ou un archivage logiciel ne constitue pas, à lui seul, une évaluation par les pairs.', 'References are retained from the previous website. A HAL deposit or software archive does not, by itself, constitute peer review.')}</p></div></div>'
    return content


def about(lang):
    content = heading(lang, tr(lang, 'Parcours et démarche', 'Background and approach'), label('about', lang), tr(lang,
        'J’enseigne l’informatique et développe des ressources pour comprendre les mécanismes, programmer et expérimenter.',
        'I hold a PhD and am a lecturer in computer science. I develop resources for understanding mechanisms, programming and experimentation.'))
    content += f'''<div class="container about-layout"><aside class="about-portrait"><img src="/figures/al2.jpg" width="350" height="350" alt="{tr(lang, 'Portrait d’Alain Lebret', 'Portrait of Alain Lebret')}"><p>Alain Lebret<br>{tr(lang, 'Enseignant en informatique', 'PhD, Lecturer in Computer Science')}<br>ENSICAEN · Caen</p></aside><article class="prose">
      <h2>{tr(lang, 'Enseignement', 'Teaching')}</h2><p>{tr(lang, 'J’enseigne l’informatique depuis 1994, notamment le génie logiciel, les langages de programmation et la programmation système Unix. J’exerce à l’ENSICAEN depuis 2016.', 'I have taught computer science since 1994, including software engineering, programming languages and Unix system programming. I have worked at ENSICAEN since 2016.')}</p>
      <h2>{tr(lang, 'Formation et recherche', 'Education and research')}</h2><p>{tr(lang, 'J’ai obtenu un doctorat en « signal, image, automatique » à l’Université Paris-Est en 2013. Ce domaine était anciennement désigné « traitement du signal et des images ». Mon parcours se situe à l’articulation des sections CNU 61 et 27.', 'I obtained a PhD in “signal, image, automatique” at Université Paris-Est in 2013, a field encompassing signal and image processing and automatic control. My background spans the areas of French CNU sections 61 and 27.')}</p>
      <p>{tr(lang, 'Ma thèse porte sur l’étude des volumes du liquide cérébrospinal. Mes intérêts comprennent l’analyse d’images, notamment médicales, la topologie discrète et la modélisation de systèmes complexes.', 'My thesis concerns the study of cerebrospinal fluid volumes. My interests include image analysis, particularly medical imaging, digital topology and the modelling of complex systems.')}</p>
      <p>{arrow_link(route('publications', lang), label('publications', lang))}</p>
      <details class="background-details"><summary>{tr(lang, 'Repères de parcours', 'Background details')}</summary><h3>{tr(lang, 'Formation', 'Education')}</h3><ul>
      <li>{tr(lang, '2013 — Doctorat en signal, image, automatique, Université Paris-Est.', '2013 — PhD in “signal, image, automatique”, Université Paris-Est.')}</li>
      <li>{tr(lang, '2010 — Master en ingénierie biomédicale, Université Paris-Est.', '2010 — MSc in biomedical engineering, Université Paris-Est.')}</li>
      <li>{tr(lang, '2002 — Master en informatique, Université Paris-Est.', '2002 — MSc in computer science, Université Paris-Est.')}</li>
      <li>{tr(lang, '1994 — CAPET en génie informatique.', '1994 — Certificate of aptitude for technical teaching (CAPET), computer engineering.')}</li>
      <li>{tr(lang, '1993 — Licence en génie électrique, Université Sorbonne Paris-Nord.', '1993 — BSc in electrical engineering, Université Sorbonne Paris-Nord.')}</li></ul>
      <h3>{tr(lang, 'Expérience', 'Experience')}</h3><ul>
      <li>{tr(lang, 'Depuis 2016 — Enseignement en informatique à l’ENSICAEN, Caen.', 'Since 2016 — Lecturer in computer science at ENSICAEN, Caen.')}</li>
      <li>{tr(lang, '2015–2016 — Enseignement en réseaux informatiques au lycée Dorian, Paris.', '2015–2016 — Computer networks teaching at lycée Dorian, Paris.')}</li>
      <li>{tr(lang, '2011–2015 — ATER à l’Université Paris-Est Créteil, puis à l’ENSICAEN.', '2011–2015 — Temporary lecturer and researcher (ATER) at Université Paris-Est Créteil, then ENSICAEN.')}</li>
      <li>{tr(lang, '1994–2007 — Enseignement en informatique en BTS, région parisienne.', '1994–2007 — Computer science teaching in two-year technical degrees (BTS), Paris area.')}</li>
      <li>{tr(lang, 'Avant 1994 — Systèmes et réseaux chez Thomson Reuters, puis enseignement en électronique et mathématiques.', 'Before 1994 — Systems and networks at Thomson Reuters, then electronics and mathematics teaching.')}</li></ul></details>
      <h2 id="demarche">{tr(lang, 'Démarche', 'Approach')}</h2><p>{tr(lang, 'La qualité d’une ressource se juge sur son contenu et sur ce qu’elle permet de comprendre et de vérifier. Je cherche à relier la progression pédagogique, la rigueur des explications et la reproductibilité des expériences.', 'The quality of a resource can be assessed through its content and what it helps readers understand and verify. I aim to connect educational progression, precise explanations and reproducible experiments.')}</p>
      <ul><li>{tr(lang, 'Expliquer les objectifs, les prérequis et les mécanismes.', 'Explain objectives, prerequisites and mechanisms.')}</li><li>{tr(lang, 'Préciser les références, les hypothèses et les limites des résultats.', 'State references, assumptions and the limits of results.')}</li><li>{tr(lang, 'Documenter le code, les données diffusables et les conditions d’exécution.', 'Document code, shareable data and execution conditions.')}</li></ul>
      <h2 id="contact">{tr(lang, 'Échanges et contact', 'Discussion and contact')}</h2><p>{tr(lang, 'Je suis ouvert aux échanges pédagogiques et scientifiques, aux collaborations autour de ressources ouvertes et aux interventions auprès d’ingénieurs. Vous pouvez me retrouver sur mes profils publics.', 'I welcome educational and scientific exchanges, collaboration on open resources and opportunities to teach engineers. You can find me through my public profiles.')}</p>
      <ul class="resource-links"><li>{link('https://www.linkedin.com/in/alain-rene-lebret/', 'LinkedIn')}</li><li>{link('https://github.com/alainlebret', 'GitHub')}</li><li>{link('https://orcid.org/0000-0002-3566-2261', 'ORCID')}</li><li>{link('https://www.ensicaen.fr/', 'ENSICAEN')}</li></ul>
      </article></div>'''
    return content


def person_data(lang):
    data = {"@context": "https://schema.org", "@type": "Person", "name": "Alain Lebret",
            "url": ORIGIN + route('home', lang), "image": ORIGIN + '/figures/al2.jpg',
            "jobTitle": tr(lang, 'Enseignant en informatique', 'Lecturer in Computer Science'),
            "worksFor": {"@type": "CollegeOrUniversity", "name": "ENSICAEN", "url": "https://www.ensicaen.fr/"},
            "sameAs": ["https://github.com/alainlebret", "https://orcid.org/0000-0002-3566-2261", "https://www.linkedin.com/in/alain-rene-lebret/"]}
    if lang == 'en':
        data['honorificSuffix'] = 'PhD'
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'


def write_page(path, lang, title, description, content, key=None, pair=None, index=True):
    navigation = ''.join(f'<a href="{route(item, lang)}"' + (' aria-current="page"' if key == item else '') + f'>{escape(label(item, lang))}</a>'
                         for item in ('books', 'training', 'articles', 'projects', 'about'))
    alternates = ''
    languages = ''
    if pair:
        alternates = '\n  '.join(f'<link rel="alternate" hreflang="{other}" href="{ORIGIN}{url}">' for other, url in pair.items())
        languages = ''.join(f'<a lang="{other}" hreflang="{other}" href="{url}"' + (' aria-current="page"' if lang == other else '') + f'>{other.upper()}</a>' for other, url in pair.items())
    else:
        languages = f'<span aria-current="page" lang="en">EN</span><a lang="fr" hreflang="fr" href="/projets/" title="Résumé français ; exemples détaillés en anglais">FR</a>'
    substitutions = dict(lang=lang, origin=ORIGIN, locale=tr(lang, 'fr_FR', 'en_GB'),
        title=escape(title), description=escape(description, quote=True),
        robots='' if index else '<meta name="robots" content="noindex, follow">',
        canonical=ORIGIN + path, alternates=alternates, structured_data=person_data(lang) if key in ('home', 'about') else '',
        portrait_alt=tr(lang, 'Portrait d’Alain Lebret', 'Portrait of Alain Lebret'),
        skip=tr(lang, 'Aller au contenu', 'Skip to content'), home=route('home', lang),
        home_label=tr(lang, 'Alain Lebret — Accueil', 'Alain Lebret — Home'),
        nav_label=tr(lang, 'Navigation principale', 'Main navigation'),
        language_label=tr(lang, 'Langue', 'Language'), navigation=navigation, languages=languages,
        content=content, role=tr(lang, 'Enseignant en informatique · ENSICAEN', 'PhD, Lecturer in Computer Science · ENSICAEN'),
        footer_label=tr(lang, 'Informations', 'Information'), about=route('about', lang),
        about_label=label('about', lang), publications=route('publications', lang),
        publications_label=label('publications', lang), contact=route('about', lang) + '#contact',
        contact_label=tr(lang, 'Contact', 'Contact'), profiles_label=tr(lang, 'Profils publics', 'Public profiles'),
        footer_note=tr(lang, 'Enseignement, code et expérimentation.', 'Teaching, code and experiments.'))
    target = ROOT / (path.lstrip('/') + 'index.html' if path.endswith('/') else path.lstrip('/'))
    target.parent.mkdir(parents=True, exist_ok=True)
    rendered = TEMPLATE.substitute(substitutions)
    target.write_text('\n'.join(line if line.strip() else '' for line in rendered.splitlines()) + '\n')
    if index:
        GENERATED.append(path)


def main():
    for book in DATA['books']:
        # Availability must be implemented alongside verified links before a new status can be announced.
        if book['status'] != 'preparation' or any(channel['status'] != 'planned' or channel['url'] for channel in book['channels'].values()):
            raise ValueError('Update availability rendering and verified links before publishing a new book status.')
    renderers = {'home': home, 'books': books, 'training': training, 'articles': articles,
                 'experiments': experiments, 'projects': projects, 'publications': publications, 'about': about}
    for key, render in renderers.items():
        pair = dict(zip(('fr', 'en'), ROUTES[key]))
        for lang in ('fr', 'en'):
            title = ('Alain Lebret — ' + tr(lang, 'Enseignant en informatique', 'PhD, Lecturer in Computer Science')
                     if key == 'home' else label(key, lang) + ' — Alain Lebret')
            if key == 'articles':
                title = tr(lang, 'Articles techniques', 'Technical articles') + ' — Alain Lebret'
            description = tr(lang, 'Alain Lebret, enseignant en informatique : ', 'Alain Lebret, PhD, Lecturer in Computer Science: ') + tr(lang, 'manuels pratiques, enseignements, code et expérimentations.', 'practical manuals, teaching, code and experiments.') if key == 'home' else label(key, lang) + tr(lang, ' d’Alain Lebret. Ressources et statuts de diffusion.', ' by Alain Lebret. Resources and availability.')
            write_page(route(key, lang), lang, title, description, render(lang), key, pair, index=key != 'articles')
    for book in DATA['books']:
        pair = {lang: book[lang]['path'] for lang in ('fr', 'en')}
        for lang in ('fr', 'en'):
            title = book['title'] + tr(lang, ' — Manuel pratique', ' — Practical manual') + ' — Alain Lebret'
            write_page(pair[lang], lang, title, book[lang]['description'], book_page(book, lang), 'books', pair)
    examples = heading('en', 'Code and experiments', 'Examples and measurements', 'Code, figures and computation-time tables retained from the previous website. These results describe the versions, machines and protocols stated below.')
    examples += '<div class="container"><p class="note">This detailed page is available in English. ' + link('/projets/', 'Résumé des projets en français') + '.</p></div>'
    examples += '<div class="container legacy-examples">' + (ROOT / 'src/content/en/project-examples.html').read_text() + '</div>'
    write_page('/en/projects/examples/', 'en', 'Examples and measurements — Alain Lebret', 'Code examples, digital topology figures and computation-time measurements for digitopo and pink26.', examples, 'projects')
    for lang in ('fr', 'en'):
        content = heading(lang, '404', tr(lang, 'Page introuvable', 'Page not found'), tr(lang, 'Cette adresse ne correspond à aucune page du site. Vous pouvez reprendre la visite depuis l’accueil ou les ressources.', 'There is no page at this address. You can continue from the home page or the resources.'))
        content += f'<div class="container content-section actions">{arrow_link(route("home", lang), label("home", lang), "button")}{arrow_link(route("books", lang), label("books", lang))}</div>'
        write_page(route('404', lang), lang, '404 — Alain Lebret', tr(lang, 'Page introuvable.', 'Page not found.'), content, pair=dict(zip(('fr', 'en'), ROUTES['404'])), index=False)
    aliases = {'resume.html': '/en/about/', 'teaching.html': '/en/training/', 'projects.html': '/en/projects/', 'publications.html': '/en/publications/'}
    for old, destination in aliases.items():
        (ROOT / old).write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, follow"><meta http-equiv="refresh" content="0; url={destination}"><link rel="canonical" href="{ORIGIN}{destination}"><title>Page moved — Alain Lebret</title></head><body><p>This page has moved. <a href="{destination}">Continue to the new page</a>.</p></body></html>
''')
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{ORIGIN}{path}</loc></url>\n' for path in sorted(GENERATED)) + '</urlset>\n')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /src/\nDisallow: /scripts/\n\nSitemap: {ORIGIN}/sitemap.xml\n')
    print(f'Generated {len(GENERATED)} indexable pages, 2 noindex article indexes, 2 error pages and {len(aliases)} legacy redirects.')


if __name__ == '__main__':
    main()
