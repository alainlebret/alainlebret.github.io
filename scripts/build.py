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
        for name in ("books", "projects", "publications")}
ROUTES = {
    "home": ("/", "/en/"),
    "books": ("/livres/", "/en/books/"),
    "training": ("/formations/", "/en/training/"),
    "projects": ("/projets/", "/en/projects/"),
    "publications": ("/publications/", "/en/publications/"),
    "about": ("/a-propos/", "/en/about/"),
    "404": ("/404.html", "/en/404.html"),
}
LABELS = {
    "home": ("Accueil", "Home"),
    "books": ("Manuels", "Manuals"),
    "training": ("Enseignement", "Teaching"),
    "projects": ("Projets", "Projects"),
    "publications": ("Publications", "Research Publications"),
    "about": ("À propos", "About"),
}
DESCRIPTIONS = {
    "home": ("Alain Lebret, enseignant en informatique à l’ENSICAEN. Manuels, projets logiciels et publications.",
             "Alain Lebret, lecturer in computer science at ENSICAEN. Manuals, software projects and publications."),
    "books": ("Les manuels d’Alain Lebret en programmation système et en traitement d’images.",
              "Alain Lebret’s manuals on systems programming and image processing."),
    "training": ("Les enseignements en informatique d’Alain Lebret à l’ENSICAEN.",
                 "Alain Lebret’s computer science teaching at ENSICAEN."),
    "projects": ("Logiciels, code et résultats d’expériences en informatique.",
                 "Software, code and experiment results in computer science."),
    "publications": ("Les publications d’Alain Lebret en analyse d’images médicales et les logiciels associés.",
                     "Alain Lebret’s research publications in medical image analysis and related software."),
    "about": ("Parcours et profils publics d’Alain Lebret, enseignant en informatique à l’ENSICAEN.",
              "Background and public profiles of Alain Lebret, lecturer in computer science at ENSICAEN."),
}
STATUSES = {
    "preparation": ("En préparation", "In preparation"),
    "online": ("Disponible en ligne", "Available online"),
    "beta": ("Disponible en ligne · Bêta", "Available online · Beta"),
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


def edition_label(book, lang):
    names = {'fr': ('Français', 'French'), 'en': ('Anglais', 'English')}
    edition_language = tr(lang, *names[book[lang]['language']])
    return tr(lang, 'Manuel pratique', 'Practical manual') + ' · ' + edition_language


def book_cards(lang, level=3):
    cards = []
    for book in DATA["books"]:
        text = book[lang]
        cards.append(f'''<article class="book-card">
          <div class="card-top">{badge(book['status'], lang)}</div>
          <p class="eyebrow">{escape(text['topic'])}</p>
          <h{level}>{link(text['path'], text['title'])}</h{level}>
          <p>{escape(text['description'])}</p>
          <div class="card-bottom"><span>{edition_label(book, lang)}</span></div>
        </article>''')
    return '<div class="book-grid">' + ''.join(cards) + '</div>'


def home(lang):
    name = tr(lang, 'Enseignant en informatique', 'PhD, Lecturer in Computer Science')
    intro = tr(lang,
        'J’enseigne l’informatique à l’ENSICAEN. Je prépare deux manuels pratiques, l’un sur la programmation système en C, l’autre sur le traitement d’images avec Python.',
        'I teach computer science at ENSICAEN. I am writing two practical manuals, one on systems programming in C and the other on image processing with Python.')
    areas = tr(lang, ['Programmation système', 'Traitement d’images', 'Intelligence artificielle classique', 'Expérimentations en Rust'],
               ['Systems programming', 'Image processing', 'Classical artificial intelligence', 'Experiments in Rust'])
    topics = ''.join(f'<li>{x}</li>' for x in areas)
    content = f'''<section class="hero container">
      <div class="hero-copy">
      <h1>Alain Lebret</h1><p class="hero-intro">{intro}</p>
      <div class="actions">{arrow_link(route('books', lang), label('books', lang), 'button')}
      {arrow_link(route('projects', lang), label('projects', lang))}</div></div>
      <aside class="profile-panel" aria-labelledby="profile-name">
        <div class="profile-id"><img src="/figures/al2.jpg" width="80" height="80" alt="{tr(lang, 'Portrait d’Alain Lebret', 'Portrait of Alain Lebret')}"><div><h2 id="profile-name">{name}</h2></div></div>
        <p class="profile-location">ENSICAEN · Caen, France</p><div class="profile-rule"></div>
        <p class="eyebrow">{tr(lang, 'Domaines de travail', 'Areas of work')}</p><ul class="area-list">{topics}</ul>
        {arrow_link(route('about', lang), tr(lang, 'Parcours et démarche', 'Background and approach'))}
      </aside>
    </section>
    <section class="section section-tinted"><div class="container">
      <div class="section-heading"><h2>{label('books', lang)}</h2></div>
      {book_cards(lang)}
    </div></section>'''
    return content


def books(lang):
    content = heading(lang, tr(lang, 'Informatique', 'Computer science'), label('books', lang), tr(lang,
        'Deux manuels pratiques en préparation, consacrés à la programmation système et au traitement d’images.',
        'Two practical manuals in preparation, covering systems programming and image processing.'))
    return content + f'<section class="container content-section">{book_cards(lang, level=2)}</section>'


def book_page(book, lang):
    text = book[lang]
    content = f'<div class="container breadcrumb">{link(route("books", lang), "← " + label("books", lang))}</div>'
    content += heading(lang, edition_label(book, lang), text['title'], escape(text['subtitle']))
    content += f'<div class="container book-status">{badge(book["status"], lang)}</div>'
    objectives = ''.join(f'<li>{escape(item)}</li>' for item in text['objectives'])
    content += f'''<div class="container detail-layout"><article class="prose">
      <p class="lead-paragraph">{escape(text['description'])}</p>
      <h2>{tr(lang, 'À qui s’adresse le manuel ?', 'Who is the manual for?')}</h2><p>{escape(text['audience'])}</p>
      <h2>{tr(lang, 'Au programme', 'Topics covered')}</h2><ul>{objectives}</ul>
      <h2>{escape(text['example_question'])}</h2><p>{escape(text['example'])}</p>
      </article><aside class="availability" aria-labelledby="availability-title">
      <h2 id="availability-title">{tr(lang, 'Diffusion prévue', 'Planned publication')}</h2>
      <ul><li>{tr(lang, 'PDF en libre accès sur HAL, sous réserve d’acceptation du dépôt.', 'Open-access PDF in HAL, subject to acceptance.')}</li>
      <li>{tr(lang, 'Édition papier via Amazon KDP.', 'Print edition through Amazon KDP.')}</li></ul></aside></div>'''
    return content


def training(lang):
    content = heading(lang, 'ENSICAEN', label('training', lang), tr(lang,
        'J’enseigne les langages de programmation, la programmation système Unix et le traitement d’images.',
        'I teach programming languages, Unix systems programming and image processing.'))
    system = next(book[lang] for book in DATA['books'] if book['id'] == 'system')
    pixel = next(book[lang] for book in DATA['books'] if book['id'] == 'pixel')
    return content + f'''<section class="container narrow content-section prose">
      <h2>{tr(lang, 'Programmation système', 'Systems programming')}</h2>
      <p>{tr(lang, 'Les élèves ingénieurs de deuxième année et les étudiants de M1 Cybersécurité apprennent à lancer des processus, à les faire communiquer et à suivre leurs appels système sous Linux.', 'Second-year engineering students and first-year cybersecurity master’s students learn to launch processes, make them communicate and trace their system calls on Linux.')}</p>
      <p>{arrow_link(system['path'], system['title'])}</p>
      <h2>{tr(lang, 'Traitement d’images', 'Image processing')}</h2>
      <p>{tr(lang, 'Les travaux pratiques associent filtrage, segmentation et analyse des résultats. Les exemples de code et les mesures de deux bibliothèques sont accessibles dans la rubrique Projets.', 'Practical work combines filtering, segmentation and analysis of the results. Code examples and measurements for two libraries are available under Projects.')}</p>
      <p>{arrow_link(pixel['path'], pixel['title'])}</p>
      <p>{tr(lang, 'Les supports de cours et de TP sont disponibles sur Moodle pour les étudiants inscrits.', 'Lecture and practical materials are available on Moodle for enrolled students.')}</p>
    </section>'''


def projects(lang):
    content = heading(lang, tr(lang, 'Code et méthodes', 'Code and methods'), label('projects', lang), tr(lang,
        'Des logiciels développés pour l’enseignement et l’expérimentation. Les dépôts de code et la documentation permettent d’examiner leur fonctionnement et leurs conditions d’utilisation.',
        'Software developed for teaching and experiments. Source repositories and documentation provide ways to examine how the software works and the conditions for using it.'))
    cards = []
    for project in DATA['projects']:
        project_id = project['id']
        examples = {"url": f"/en/projects/examples/#{project_id}",
                    "fr": f"Exemple {project_id} (anglais)", "en": f"{project_id} example"}
        cards.append(f'''<article class="listing-card" id="{project_id}"><div class="listing-meta"><p class="eyebrow">{escape(project['tags'])}</p>{badge(project['status'], lang)}</div>
          <h2>{project_id}</h2><p>{escape(project[lang]['description'])}</p>{links([*project['links'], examples], lang)}</article>''')
    return content + '<section class="container listing-grid content-section">' + ''.join(cards) + '</section>'


def publications(lang):
    content = heading(lang, tr(lang, 'Recherche', 'Research'), label('publications', lang), tr(lang,
        'Travaux de recherche en analyse d’images médicales, notamment sur la mesure des volumes du liquide cérébrospinal en IRM. Les manuels pédagogiques figurent dans une rubrique distincte.',
        'Research in medical image analysis, particularly the measurement of cerebrospinal fluid volumes in MRI. Educational manuals are listed in a separate section.'))
    titles = {'Software': ('software', 'Logiciels archivés', 'Archived software'),
              'Journal articles': ('journals', 'Articles de revues', 'Journal articles'),
              'Conference papers': ('conferences', 'Communications scientifiques', 'Conference papers'),
              'Thesis': ('thesis', 'Thèse de doctorat', 'Doctoral thesis'),
              'Technical report': ('report', 'Rapport technique', 'Technical report')}
    sections = sorted(DATA['publications'], key=lambda section: section['title'] == 'Software')
    section_links = []
    for section in sections:
        slug, fr, en = titles[section['title']]
        section_links.append({'url': f'#{slug}', 'fr': fr, 'en': en})
    content += f'''<div class="container publication-layout"><aside class="publication-aside">
      <nav aria-label="{tr(lang, 'Rubriques des publications', 'Publication categories')}">{links(section_links, lang)}</nav>
      <p>{link("https://orcid.org/0000-0002-3566-2261", "ORCID 0000-0002-3566-2261")}</p></aside><div>'''
    for section in sections:
        slug, fr, en = titles[section['title']]
        content += f'<section class="publication-section" id="{slug}"><h2>{tr(lang, fr, en)}</h2><ol class="publication-list">'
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
                    venue = tr(lang, 'Doctorat en traitement du signal et des images, Université Paris-Est, soutenu le 5 décembre 2013', 'PhD in signal and image processing, Université Paris-Est, defended on 5 December 2013')
                    authors = authors.replace('supervisor:', tr(lang, 'direction :', 'supervisor:'))
            elif section['title'] == 'Software':
                status = tr(lang, 'Archivé sur Zenodo', 'Archived in Zenodo')
                venue = tr(lang, 'Logiciel archivé sur Zenodo (toutes versions)', 'Software archived in Zenodo (all versions)')
            content += f'''<li><span class="publication-year">{entry['year']}</span><div><h3>{entry['title']}</h3><p class="authors">{authors}</p><p>{venue}</p><p class="publication-status">{status}</p>{f'<p class="citation-links">{entry_links}</p>' if entry_links else ''}</div></li>'''
        content += '</ol></section>'
    content += '</div></div>'
    return content


def about(lang):
    content = heading(lang, tr(lang, 'Parcours et démarche', 'Background and approach'), label('about', lang), tr(lang,
        'J’enseigne l’informatique et développe des ressources pour comprendre les mécanismes, programmer et expérimenter.',
        'I hold a PhD and am a lecturer in computer science. I develop resources for understanding mechanisms, programming and experimentation.'))
    content += f'''<div class="container about-layout"><aside class="about-portrait"><img src="/figures/al2.jpg" width="350" height="350" alt="{tr(lang, 'Portrait d’Alain Lebret', 'Portrait of Alain Lebret')}"><p>Alain Lebret<br>{tr(lang, 'Enseignant en informatique', 'PhD, Lecturer in Computer Science')}<br>ENSICAEN · Caen</p></aside><article class="prose">
      <h2>{tr(lang, 'Enseignement', 'Teaching')}</h2><p>{tr(lang, "J’enseigne l’informatique depuis 1994, notamment les langages de programmation, la programmation système Unix et le traitement d'images. J’exerce à l’ENSICAEN depuis 2016.", 'I have taught computer science since 1994, including programming languages, Unix system programming and image processing. I have worked at ENSICAEN since 2016.')}</p>
      <h2>{tr(lang, 'Formation et recherche', 'Education and research')}</h2><p>{tr(lang, 'J’ai obtenu un doctorat en traitement du signal et des images à l’Université Paris-Est en 2013.', 'I obtained a PhD in signal and image processing at Université Paris-Est in 2013.')}</p>
      <p>{tr(lang, 'Ma thèse porte sur l’étude des volumes du liquide cérébrospinal. Mes intérêts comprennent l’analyse d’images, notamment médicales, et la modélisation de systèmes complexes.', 'My thesis concerns the study of cerebrospinal fluid volumes. My interests include image analysis, particularly medical imaging, and the modelling of complex systems.')}</p>
      <p>{arrow_link(route('publications', lang), label('publications', lang))}</p>
      <details class="background-details"><summary>{tr(lang, 'Repères de parcours', 'Background details')}</summary><h3>{tr(lang, 'Formation', 'Education')}</h3><ul>
      <li>{tr(lang, '2013 — Doctorat en traitement du signal et des images, Université Paris-Est.', '2013 — PhD in signal and image processing, Université Paris-Est.')}</li>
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
      <h2 id="demarche">{tr(lang, 'Démarche', 'Approach')}</h2><p>{tr(lang, 'En programmation système, une trace d’appels aide à expliquer ce que fait un programme. En traitement d’images, le code et les paramètres permettent de vérifier comment le résultat a été obtenu.', 'In systems programming, a system call trace helps explain what a program does. In image processing, the code and settings make it possible to check how a result was obtained.')}</p>
      <p>{arrow_link('/en/projects/examples/', tr(lang, 'Voir les exemples et mesures (anglais)', 'See examples and measurements'))}</p>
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
                         for item in ('books', 'training', 'projects', 'publications', 'about'))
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
    renderers = {'home': home, 'books': books, 'training': training, 'projects': projects,
                 'publications': publications, 'about': about}
    for key, render in renderers.items():
        pair = dict(zip(('fr', 'en'), ROUTES[key]))
        for lang in ('fr', 'en'):
            title = ('Alain Lebret — ' + tr(lang, 'Enseignant en informatique', 'PhD, Lecturer in Computer Science')
                     if key == 'home' else label(key, lang) + ' — Alain Lebret')
            description = tr(lang, *DESCRIPTIONS[key])
            write_page(route(key, lang), lang, title, description, render(lang), key, pair)
    for book in DATA['books']:
        pair = {lang: book[lang]['path'] for lang in ('fr', 'en')}
        for lang in ('fr', 'en'):
            title = book[lang]['title'] + tr(lang, ' — Manuel pratique', ' — Practical manual') + ' — Alain Lebret'
            write_page(pair[lang], lang, title, book[lang]['description'], book_page(book, lang), 'books', pair)
    examples = heading('en', 'Code and experiments', 'Examples and measurements', 'Code examples, figures and computation-time tables for the projects below. Results are reported for the stated versions, machines and protocols.')
    examples += '<div class="container"><p class="note">This detailed page is available in English. ' + link('/projets/', 'Résumé des projets en français') + '.</p></div>'
    example_links = [{"url": f"#{project['id']}", "en": project['id']} for project in DATA['projects']]
    examples += f'<nav class="container" aria-label="Examples by project">{links(example_links, "en")}</nav>'
    examples += '<div class="container legacy-examples">' + (ROOT / 'src/content/en/project-examples.html').read_text() + '</div>'
    write_page('/en/projects/examples/', 'en', 'Examples and measurements — Alain Lebret', 'Code examples, image processing figures and computation-time measurements for digitopo and pink26.', examples, 'projects')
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
    print(f'Generated {len(GENERATED)} indexable pages, 2 error pages and {len(aliases)} legacy redirects.')


if __name__ == '__main__':
    main()
