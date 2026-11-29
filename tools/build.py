#!/usr/bin/env python3
"""Generate the static site from editions.json. Python 3, standard library only."""
from pathlib import Path, PurePosixPath
from html import escape
from datetime import date
import json, re, posixpath
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
DATA = json.loads((ROOT / 'editions.json').read_text(encoding='utf-8'))
BASE = DATA['base_url'].rstrip('/') + '/'
assert urlsplit(BASE).scheme == 'https' and urlsplit(BASE).netloc, 'base_url must be an HTTPS URL'
E = escape
BRAND = 'Tech Passion Magazine'
DESCRIPTION = 'Le résumé mensuel des développeurs. Magazine technologique indépendant, gratuit et en français : .NET, cloud, IA et data.'
PROFILE = 'https://www.linkedin.com/in/ahmedoumezzine/'
GITHUB = 'https://github.com/ahmedOumezzine'
BLOG = 'https://blog.oumezzine.com/'
REPO = GITHUB + '/tech-passion-magazine'
ARROW = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14m-6-6 6 6-6 6"/></svg>'
DOWNLOAD = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4"/></svg>'
PILLARS = [
 ('coding','CODING','#DC1921','C# · .NET · FULL STACK','Langages, frameworks, API et pratiques de développement.','<path d="m8 6-6 6 6 6m8-12 6 6-6 6m-2-15-4 18"/>'),
 ('cloud','CLOUD','#2563EB','AZURE · DEVOPS','Infrastructure, déploiement, conteneurs et automatisation.','<path d="M7 18h11a4 4 0 0 0 0-8 6 6 0 0 0-11-2 5 5 0 0 0 0 10Z"/>'),
 ('ai','AI','#7C3AED','IA · DEVELOPER TOOLS','Intelligence artificielle, assistants et nouveaux usages.','<rect x="5" y="5" width="14" height="14" rx="3"/><path d="M9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3M9 12h6m-3-3v6"/>'),
 ('data','DATA','#0D9488','SQL · EF CORE','Bases de données, architecture et performance.','<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>')]

def safe_asset(path):
    p=PurePosixPath(path)
    if not path or p.is_absolute() or '..' in p.parts or not re.fullmatch(r'[A-Za-z0-9_./-]+',path):
        raise ValueError('Invalid local asset path: '+path)
    return DOCS / path

editions=DATA['editions']
if not editions: raise ValueError('At least one edition is required')
ids=set()
for ed in editions:
    ident=ed['id']
    if not re.fullmatch(r'\d{3,}',ident) or ident in ids: raise ValueError('Invalid or duplicate edition id: '+ident)
    ids.add(ident)
    date.fromisoformat(ed['date'])
    if ed['status'] not in ('planned','published'): raise ValueError('Invalid status')
    if not isinstance(ed['pages'],int) or ed['pages']<1: raise ValueError('Invalid page count')
    if not safe_asset(ed['cover']).is_file(): raise FileNotFoundError(ed['cover'])
    pdf=safe_asset(ed['pdf'])
    if ed['status']=='published':
        if not pdf.is_file(): raise FileNotFoundError('Published edition missing PDF: '+str(pdf))
        with pdf.open('rb') as f:
            if f.read(5)!=b'%PDF-': raise ValueError('Invalid PDF header: '+str(pdf))
    if ed.get('toc') and not all(isinstance(t,str) for t in ed['toc']): raise ValueError('Invalid table of contents')
editions.sort(key=lambda x: x['date'], reverse=True)
published=[e for e in editions if e['status']=='published']
featured=published[0] if published else editions[0]


def rel(current,target):
    return posixpath.relpath(target,posixpath.dirname(current) or '.')

def href(current,target): return E(rel(current,target),quote=True)
def absolute(target):
    if target=='index.html': return BASE
    if target.endswith('/index.html'): return BASE+target[:-10]
    return BASE+target

def issue_path(ed): return f"editions/{ed['id']}/index.html"
def status(ed):
    return '<span class="status'+(' published' if ed['status']=='published' else '')+'"><span class="dot" aria-hidden="true"></span>'+('Publié' if ed['status']=='published' else 'En préparation')+'</span>'
def button(current,target,label,kind='',external=False,icon=ARROW,download=False):
    url=E(target,quote=True) if external else href(current,target)
    return f'<a class="btn {kind}" href="{url}"'+(' download' if download else '')+f'>{E(label)} {icon}</a>'
def nav(current):
    links=[('index.html','Accueil'),('editions/index.html','Éditions'),('about.html','À propos'),('contact.html','Contact')]
    out=[]
    for target,label in links:
        active=current==target or (target=='editions/index.html' and current.startswith('editions/'))
        out.append(f'<a href="{href(current,target)}"'+(' aria-current="page"' if active else '')+f'>{label}</a>')
    return ''.join(out)

def shell(path,title,description,body,*,schema=None,ogimage='assets/images/open-graph.png',noindex=False):
    canon=absolute(path)
    data={'@context':'https://schema.org','@type':'WebSite','name':BRAND,'url':BASE,'inLanguage':'fr','description':DESCRIPTION,'publisher':{'@type':'Organization','name':BRAND,'logo':absolute('assets/logos/tpm-primary.svg'),'founder':{'@type':'Person','name':'Ahmed Oumezzine','url':BLOG}}}
    if schema is not None: data=schema
    schema_json=json.dumps(data,ensure_ascii=False).replace('<','\\u003c')
    return f'''<!doctype html>
<html lang="fr"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(description,quote=True)}">
<meta name="theme-color" content="#111216"><meta name="robots" content="{'noindex,follow' if noindex else 'index,follow'}">
<link rel="canonical" href="{E(canon,quote=True)}"><link rel="icon" href="{href(path,'assets/favicon.svg')}" type="image/svg+xml"><link rel="alternate icon" href="{href(path,'assets/favicon.ico')}"><link rel="apple-touch-icon" href="{href(path,'assets/icon-180.png')}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{BRAND}"><meta property="og:locale" content="fr_CA"><meta property="og:title" content="{E(title,quote=True)}"><meta property="og:description" content="{E(description,quote=True)}"><meta property="og:url" content="{E(canon,quote=True)}"><meta property="og:image" content="{E(absolute(ogimage),quote=True)}"><meta property="og:image:alt" content="Identité visuelle Tech Passion Magazine">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title,quote=True)}"><meta name="twitter:description" content="{E(description,quote=True)}"><meta name="twitter:image" content="{E(absolute(ogimage),quote=True)}">
<link rel="stylesheet" href="{href(path,'assets/css/site.css')}"><script defer src="{href(path,'assets/site.js')}"></script><script type="application/ld+json">{schema_json}</script>
</head><body>
<a class="skip" href="#main">Aller au contenu</a>
<div class="topbar"><div class="wrap"><span>MÉDIA TECH INDÉPENDANT &nbsp; / &nbsp; FRANÇAIS</span><span class="sub">CODING &nbsp;•&nbsp; CLOUD &nbsp;•&nbsp; AI &nbsp;•&nbsp; DATA</span></div></div>
<header class="brandbar"><div class="wrap"><a class="brand" href="{href(path,'index.html')}" aria-label="Tech Passion Magazine — accueil"><img src="{href(path,'assets/logos/tpm-primary.svg')}" alt="Tech Passion Magazine — Le résumé mensuel des développeurs" width="635" height="155"></a><button class="nav-toggle" type="button" aria-controls="main-nav" aria-expanded="false">Menu <span aria-hidden="true">☰</span></button><nav id="main-nav" class="nav" aria-label="Navigation principale">{nav(path)}<a class="nav-cta" href="{E(REPO,quote=True)}">GitHub ↗</a></nav></div></header>
<main id="main">{body}</main>
<footer class="footer"><div class="wrap"><div class="footgrid"><div><a href="{href(path,'index.html')}"><img src="{href(path,'assets/logos/tpm-dark.svg')}" alt="Tech Passion Magazine" width="635" height="155"></a><p>Un média technologique indépendant, fondé par Ahmed Oumezzine. Comprendre. Développer. Progresser.</p></div><div><h3>Le magazine</h3><a href="{href(path,'editions/index.html')}">Toutes les éditions</a><a href="{href(path,'about.html')}">Notre mission</a><a href="{href(path,'charte.html')}">Charte éditoriale</a><a href="{href(path,'errata.html')}">Corrections</a></div><div><h3>Retrouvons-nous</h3><a href="{E(PROFILE)}">LinkedIn du fondateur ↗</a><a href="{E(REPO)}">Dépôt GitHub ↗</a><a href="{E(BLOG)}">Blog du fondateur ↗</a><a href="{href(path,'contact.html')}">Contact</a></div></div><div class="footbottom"><span>© Tech Passion Magazine · Tous droits réservés.</span><span><a style="display:inline;font-size:inherit;margin:0" href="{href(path,'privacy.html')}">Confidentialité</a> &nbsp;·&nbsp; Publication indépendante</span></div></div></footer>
</body></html>'''

def pagehero(path,kicker,title,description):
    return f'<section class="page-hero"><div class="wrap"><p class="crumb"><a href="{href(path,"index.html")}">Accueil</a> / {E(title)}</p><p class="eyebrow">{E(kicker)}</p><h1>{E(title)}</h1><p>{E(description)}</p></div></section>'

def cover(path,ed,stage=False):
    caption='Couverture de l’édition' if ed['status']=='published' else 'Maquette de couverture — non définitive'
    content=f'<div class="cover-wrap"><img src="{href(path,ed["cover"])}" alt="{E(caption)} : {E(ed["title"])}" width="600" height="849">'
    if stage: content+=f'<span class="issue-badge">{("DISPONIBLE" if ed["status"]=="published" else "BIENTÔT DISPONIBLE")}</span>'
    return content+'</div>'

def save(path,html):
    f=DOCS/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(html,encoding='utf-8')

# Home
p='index.html';ed=featured;is_live=ed['status']=='published'
cta=button(p,ed['pdf'],'Télécharger le PDF','',icon=DOWNLOAD,download=True) if is_live else button(p,issue_path(ed),'Découvrir le N°'+ed['id'])
second=button(p,'editions/index.html','Toutes les éditions','secondary')
hero=f'''<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">{('Dernière édition disponible' if is_live else 'Un nouveau rendez-vous tech')}</p><h1>Le résumé<br>mensuel des<br><span>développeurs.</span></h1><p class="lead">La veille technologique qui va à l’essentiel. Des informations sélectionnées, expliquées et mises en pratique, avec une expertise .NET et un regard ouvert sur le développement logiciel.</p><div class="buttons">{cta}{second}</div><div class="hero-meta"><span>En français</span><span>Gratuit</span><span>100 % numérique</span></div></div><div class="issue-stage" data-issue="{E(ed['id'])}"><div>{cover(p,ed,True)}<p class="issue-note">N°{E(ed['id'])} · {E(ed['month'])}{' · Maquette / date cible' if not is_live else ''}</p></div></div></div></section>'''
ticker='<div class="ticker"><div class="wrap">'+''.join(f'<a href="#{x[0]}"><span aria-hidden="true">0{i}</span>{x[1]}</a>' for i,x in enumerate(PILLARS,1))+'</div></div>'
ps=''.join(f'<article class="pillar anchor-section" id="{ident}" style="--accent:{color}"><div class="symbol"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">{svg}</svg></div><h3>{name}</h3><p>{desc}</p><span class="eyebrow">{tag}</span></article>' for ident,name,color,tag,desc,svg in PILLARS)
body=hero+ticker+f'''<section class="section"><div class="wrap"><div class="section-head"><div><p class="eyebrow">01 / Le territoire éditorial</p><h2>Quatre piliers. Une passion.</h2></div><p>Un regard transversal sur les technologies qui comptent pour les développeurs, du code à la production.</p></div><div class="pillars">{ps}</div></div></section>
<section class="section alt"><div class="wrap"><div class="section-head"><div><p class="eyebrow">02 / À la une</p><h2>{'La dernière édition' if is_live else 'Le premier numéro se prépare'}</h2></div><a class="section-link" href="{href(p,'editions/index.html')}">Explorer les éditions →</a></div><article class="featured"><div class="feature-art"><img src="{href(p,'assets/logos/tpm-mountain.svg')}" alt="" width="115" height="115"><span class="eyebrow">DOSSIER / N°{E(ed['id'])}</span></div><div><p class="eyebrow">{E(ed['month'])}{' · Date prévisionnelle' if not is_live else ''}</p><h2>{E(ed['title'])}</h2><p>{E(ed['description'])}</p><div class="buttons">{button(p,issue_path(ed),'Voir l’édition','dark')}{button(p,'about.html','Découvrir le projet','light')}</div></div></article></div></section>
<section class="section"><div class="wrap"><div class="section-head"><div><p class="eyebrow">03 / Notre promesse</p><h2>La technologie. Sans le bruit.</h2></div><p>La qualité plutôt que la quantité : une lecture utile, indépendante et accessible.</p></div><div class="promise"><article><p class="num">01 / COMPRENDRE</p><h3>Une veille sélectionnée</h3><p>Nous retenons les informations qui ont un intérêt concret pour le métier de développeur.</p></article><article><p class="num">02 / DÉVELOPPER</p><h3>Des exemples pratiques</h3><p>Des ressources, du code et des bonnes pratiques, replacés dans leur contexte technique.</p></article><article><p class="num">03 / PROGRESSER</p><h3>Une approche indépendante</h3><p>Des sources explicites, des limites reconnues et un engagement à corriger les erreurs.</p></article></div></div></section>
<section class="section alt"><div class="wrap"><div class="callout"><div><p class="eyebrow">LA COMMUNAUTÉ</p><h2>Suivre l’aventure.</h2><p>Retrouve les annonces du magazine sur LinkedIn, via son fondateur.</p></div>{button(p,PROFILE,'Suivre sur LinkedIn','',external=True)}</div></div></section>'''
save(p,shell(p,BRAND+' — Le résumé mensuel des développeurs',DESCRIPTION,body))

# Editions overview
p='editions/index.html'
body=pagehero(p,'PUBLICATIONS','Les éditions','Retrouve les numéros de Tech Passion Magazine, les sommaires et les PDF gratuits dès leur publication.')
body+='<section class="section"><div class="wrap">'
if not published: body+='<p class="notice">Le magazine est en préparation. Aucun numéro n’a encore été publié. Le téléchargement sera disponible après validation éditoriale.</p>'
body+='<div class="archive-list">'
for ed in editions:
    live=ed['status']=='published'; caption=('Couverture' if live else 'Maquette de couverture')
    body+=f'''<article class="archive-item"><img src="{href(p,ed['cover'])}" alt="{E(caption)} du numéro {E(ed['id'])}" width="145" height="205" loading="lazy"><div>{status(ed)}<p class="eyebrow">N°{E(ed['id'])} · {E(ed['month'])}{' · Prévision' if not live else ''}</p><h2><a href="{href(p,issue_path(ed))}">{E(ed['title'])}</a></h2><p>{E(ed['description'])}</p></div>{button(p,issue_path(ed),'Voir l’édition','dark')}</article>'''
body+='</div></div></section>'
save(p,shell(p,'Les éditions | '+BRAND,'Archives des éditions mensuelles de Tech Passion Magazine : sommaires, informations et téléchargement des PDF publiés.',body))

# Issue pages
for ed in editions:
    p=issue_path(ed);live=ed['status']=='published'; title=f"Édition N°{ed['id']} — {ed['title']}"
    body=pagehero(p,'DOSSIER MENSUEL',title,ed['month']+(' · Édition en préparation' if not live else ' · Édition publiée'))
    facts=f"<div class='facts'><span>{ed['pages']} pages{' prévues' if not live else ''}</span><span>Français</span><span>PDF gratuit</span></div>"
    actions=button(p,ed['pdf'],'Télécharger le PDF','',icon=DOWNLOAD,download=True) if live else '<p class="notice" style="margin:19px 0 0">Le PDF n’est pas encore disponible. Le contenu et la date restent prévisionnels.</p>'
    if live: actions+='<p class="small" style="margin-top:12px"><a href="'+href(p,'errata.html')+'">Consulter les éventuelles corrections →</a></p>'
    toc=''.join(f'<div><span class="index">{i:02d}</span><span class="name">{E(t)}</span></div>' for i,t in enumerate(ed.get('toc',[]),1))
    body+=f'''<section class="section"><div class="wrap issue-grid"><div>{cover(p,ed)}<p class="small muted" style="text-align:center;margin-top:15px">{'Maquette — non définitive' if not live else 'Couverture de l’édition'}</p></div><div class="issue-details"><p class="eyebrow">N°{E(ed['id'])} / {E(ed['month'])}</p><h2>{E(ed['title'])}</h2>{status(ed)}<p>{E(ed['description'])}</p>{facts}{actions}<div class="toc"><h3 style="margin:22px 0 8px">{'Sommaire prévisionnel' if not live else 'Sommaire'}</h3>{toc}</div><div class="buttons">{button(p,'editions/index.html','Toutes les éditions','light')}</div></div></div></section>'''
    schema={'@context':'https://schema.org','@type':'WebPage','name':title,'url':absolute(p),'description':ed['description'],'inLanguage':'fr'}
    if live: schema['mainEntity']={'@type':'PublicationIssue','name':ed['title'],'issueNumber':ed['id'],'datePublished':ed['date'],'isAccessibleForFree':True,'inLanguage':'fr','associatedMedia':{'@type':'MediaObject','contentUrl':absolute(ed['pdf']),'encodingFormat':'application/pdf'}}
    save(p,shell(p,title+' | '+BRAND,ed['description'],body,schema=schema))

# Static information pages
pages={
'about.html':('LE PROJET','À propos','Un média indépendant, pensé pour les développeurs et par un développeur.',f'''<h2>Notre mission</h2><p>Tech Passion Magazine sélectionne, analyse et explique les évolutions technologiques qui présentent une valeur concrète pour les développeurs. Le magazine privilégie la compréhension, l’apprentissage et l’application pratique plutôt que la course à l’actualité.</p><h2>Notre positionnement</h2><p>Nous proposons un rendez-vous mensuel francophone, avec une expertise particulière dans l’écosystème .NET et Microsoft, ouvert au développement logiciel, au cloud, à l’intelligence artificielle et aux données.</p><h2>Le fondateur</h2><p>Ahmed Oumezzine, développeur Full Stack spécialisé dans les technologies Microsoft, est le fondateur de Tech Passion Magazine. Son projet éditorial est distinct de sa marque personnelle et vise à servir la communauté des développeurs.</p><div class="contact-links"><a href="{E(BLOG)}"><strong>Blog professionnel ↗</strong>Articles et ressources techniques</a><a href="{E(GITHUB)}"><strong>GitHub ↗</strong>Projets et contributions Open Source</a><a href="https://www.nuget.org/profiles/ahmedoumezzine"><strong>NuGet ↗</strong>Bibliothèques et packages</a><a href="{E(PROFILE)}"><strong>LinkedIn ↗</strong>Parcours et communauté</a></div><h2>Notre engagement</h2><p>Un magazine gratuit, lisible sans inscription, avec des sources identifiables et un processus de correction. L’indépendance éditoriale reste prioritaire.</p><p><a href="charte.html">Consulter la charte éditoriale.</a></p>'''),
'contact.html':('COMMUNAUTÉ','Contact','Une suggestion de sujet, une correction ou une proposition de collaboration ?',f'''<h2>Échanger avec le fondateur</h2><p>Pour proposer un sujet, signaler une erreur ou discuter d’une contribution, contacte Ahmed Oumezzine via LinkedIn. Pour les questions liées au code et au site, tu peux également consulter son profil GitHub.</p><div class="contact-links"><a href="{E(PROFILE)}"><strong>LinkedIn ↗</strong>Contact professionnel</a><a href="{E(GITHUB)}"><strong>GitHub ↗</strong>Projets et contributions</a></div><h2>Signaler une correction</h2><p>Indique le numéro, la page, le passage concerné, la correction proposée et si possible une source vérifiable.</p><p><a href="errata.html">Consulter la page des corrections.</a></p><p class="note">Ne transmets pas de données confidentielles ou personnelles inutiles. Aucun formulaire ni abonnement n’est encore activé sur le site.</p>'''),
'charte.html':('NOS PRINCIPES','Charte éditoriale','Les engagements qui guident la rédaction et la publication du magazine.','''<h2>Exactitude et transparence</h2><p>Nous vérifions les dates, versions, statuts de disponibilité et affirmations techniques. Les sources sont identifiées et les liens sont fournis dans les éditions lorsque cela est pertinent.</p><h2>Indépendance</h2><p>La sélection des sujets repose sur leur utilité pour les développeurs. Les liens d’intérêt, les partenariats éventuels et les projets appartenant au fondateur sont identifiés.</p><h2>Valeur pratique</h2><p>Nous recherchons des contenus originaux, pédagogiques, techniquement précis et accompagnés, lorsque pertinent, d’exemples testés. Les limites et les conditions d’utilisation sont explicitées.</p><h2>Intelligence artificielle</h2><p>Des outils d’IA peuvent assister la recherche, la rédaction, la traduction et la production graphique. Ils ne remplacent ni la vérification des faits ni la responsabilité humaine. Les illustrations générées sont signalées lorsque leur nature est susceptible d’influencer l’interprétation du contenu.</p><h2>Corrections</h2><p>Les erreurs significatives sont corrigées et documentées. Les lecteurs peuvent signaler les erreurs à la direction éditoriale.</p><p><a href="errata.html">Consulter les corrections.</a></p>'''),
'errata.html':('TRANSPARENCE','Corrections','Le registre public des corrections significatives apportées aux éditions.','''<h2>Registre des errata</h2><p>Les corrections significatives seront documentées ici : numéro, page, date, information corrigée et source de référence.</p><p class="empty">Aucune correction enregistrée pour le moment.</p><h2>Signaler une erreur</h2><p>Les retours des lecteurs contribuent à améliorer la qualité du magazine. <a href="contact.html">Contacter la rédaction</a>.</p>'''),
'privacy.html':('INFORMATIONS','Confidentialité','Informations sur le fonctionnement technique de cette version du site.','''<h2>Fonctionnement du site</h2><p>Cette version ne contient ni formulaire, ni compte utilisateur, ni outil de suivi d’audience, ni script publicitaire. Aucun abonnement n’est proposé pour le moment.</p><h2>Hébergement</h2><p>Le site est conçu pour GitHub Pages. Le prestataire d’hébergement peut traiter certaines données techniques nécessaires à la fourniture et à la sécurité de son service. Pour en savoir plus, consulte la <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">déclaration de confidentialité de GitHub</a>.</p><h2>Liens externes</h2><p>Le site renvoie notamment vers GitHub, LinkedIn et le blog du fondateur. Ces services disposent de leurs propres règles de confidentialité.</p><h2>Contact</h2><p>Pour toute question relative au magazine, consulte la <a href="contact.html">page de contact</a>.</p>''')}
for p,(k,t,d,content) in pages.items():
    save(p,shell(p,t+' | '+BRAND,d,pagehero(p,k,t,d)+f'<section class="section"><div class="wrap prose">{content}</div></section>'))

# Custom 404: absolute links so it works at any missing nested path.
p='404.html'
html=f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>Page introuvable | {BRAND}</title><style>body{{margin:0;background:#111216;color:#fff;font:16px/1.6 Arial,sans-serif}}main{{max-width:700px;margin:auto;padding:12vh 24px}}h1{{font-size:clamp(3rem,10vw,6rem);line-height:1;margin:20px 0}}a{{color:#fff;background:#DC1921;padding:13px 20px;display:inline-block;margin-top:18px;text-decoration:none;font-weight:bold}}a:focus-visible{{outline:3px solid white;outline-offset:4px}}img{{width:min(340px,90%);height:auto}}</style></head><body><main><img src="{E(BASE)}assets/logos/tpm-dark.svg" alt="{BRAND}"><p>ERREUR 404</p><h1>Page introuvable.</h1><p>Le lien a peut-être changé. Retrouve le magazine depuis la page d’accueil.</p><a href="{E(BASE)}">Retour à l’accueil →</a></main></body></html>'''
save(p,html)

# Index only real public pages, not errors or missing PDFs.
urls=['index.html','editions/index.html','about.html','contact.html','charte.html','errata.html','privacy.html']+[issue_path(e) for e in editions]
save('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+E(absolute(u))+'</loc></url>\n' for u in urls)+'</urlset>\n')
save('robots.txt','User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
save('.nojekyll','')
print(f'Site généré : {len(urls)} pages indexables, {len(published)} édition(s) publiée(s).')
