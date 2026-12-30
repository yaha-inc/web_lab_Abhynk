# Exécuté par build.py : déclare les pages du site et les fichiers annexes.
import re, datetime

ONGLETS_MISSIONS = [
    ("/performance-commerciale/", "Ventes plus prévisibles"),
    ("/go-to-market/", "Lancer une offre"),
    ("/conseil-ia-pme/", "IA contrôlée"),
]

def onglets(courant):
    lignes = []
    for href, libelle in ONGLETS_MISSIONS:
        cur = ' aria-current="page"' if href == courant else ""
        lignes.append(f'      <li><a href="{href}"{cur}>{libelle}</a></li>')
    return ('<nav class="conteneur onglets" aria-label="Les trois missions">\n    <ul>\n'
            + "\n".join(lignes) + "\n    </ul>\n</nav>")

PREREQUIS = """<div class="carte">
      <h3>Ce qu’il faut au départ</h3>
      <ul class="liste texte-doux">
        <li>Un décideur disponible</li>
        <li>Une équipe accessible</li>
        <li>Un problème économique identifiable</li>
        <li>Une mesure de départ. Si les données manquent, la première étape les reconstitue sur un échantillon.</li>
      </ul>
    </div>"""

FORMATS = """<div>
      <h2>Trois façons de travailler ensemble</h2>
      <ul class="liste" style="margin-top: 16px;">
        <li><strong>Conseil.</strong> <span class="texte-doux">Un arbitrage préparé et défendu devant la direction.</span></li>
        <li><strong>Conduite de projet.</strong> <span class="texte-doux">La coordination des métiers et des outils jusqu’à la mise en service.</span></li>
        <li><strong><a href="/direction-commerciale-externalisee/">Direction commerciale déléguée</a>.</strong> <span class="texte-doux">Un forfait de jours par mois : pilotage commercial, marketing et CRM, avec un passage de relais écrit dans le mandat.</span></li>
      </ul>
    </div>"""

def mission(nom, chemin):
    s = frag(nom)
    return s.replace("{{ONGLETS}}", onglets(chemin)).replace("{{PREREQUIS}}", PREREQUIS).replace("{{FORMATS}}", FORMATS)

def faq_ld(fragment, chemin):
    """Données FAQPage, seulement pour les questions qui ont déjà une réponse."""
    questions = []
    for q, r in re.findall(r"<summary>(.*?)</summary>\s*<p>(.*?)</p>", fragment, flags=re.S):
        if "[À COMPLÉTER" in r or "[À VALIDER" in r:
            continue
        # Question présente sur deux pages : déclarée seulement sur celle de la direction commerciale externalisée.
        if q.startswith("Recruter un directeur commercial") and chemin != "/direction-commerciale-externalisee/":
            continue
        texte = re.sub(r"<[^>]+>", "", r).strip()
        questions.append({"@type": "Question", "name": q.strip(),
                          "acceptedAnswer": {"@type": "Answer", "text": texte}})
    if not questions:
        return None
    return {"@type": "FAQPage", "@id": SITE + chemin + "#faq", "mainEntity": questions}

def service_ld(chemin, nom, description):
    return {"@type": "Service", "@id": SITE + chemin + "#service", "name": nom, "description": description,
            "provider": {"@id": SITE + "/#abhynk"}, "areaServed": "FR", "url": SITE + chemin}

def fil_ld(chemin, libelle):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": libelle, "item": SITE + chemin}]}

YANN = {
    "@type": "Person",
    "@id": SITE + "/yann-hallosserie/#yann",
    "name": "Yann Hallosserie",
    "jobTitle": "Président fondateur d’ABHYNK",
    "worksFor": {"@id": SITE + "/#abhynk"},
    "alumniOf": {"@type": "CollegeOrUniversity", "name": "HEC Paris"},
    "knowsLanguage": ["fr", "en", "es"],
    "image": SITE + "/assets/img/yann-hallosserie.jpg",
    "url": SITE + "/yann-hallosserie/",
    "sameAs": ["https://www.linkedin.com/in/yann-hallosserie-969baa/"],
    "workLocation": [{"@type": "Place", "name": "Lille"}, {"@type": "Place", "name": "Paris"}],
}

pages = []

# Accueil
pages.append(page("/", "index.html",
    "Conseil en stratégie et performance commerciale PME | ABHYNK",
    "Cabinet de conseil en stratégie et performance commerciale pour PME et ETI, à Lille et Paris. De la décision au terrain, avec le CRM et l’IA sous contrôle.",
    "accueil", frag("accueil.html") + appel(), donnees=[ORG, {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "ABHYNK", "inLanguage": "fr-FR", "publisher": {"@id": SITE + "/#abhynk"}}]))

# Pages d'expertise : une requête principale par page (voir README.md, « Référencement »).
# (fichier, adresse, titre Google, description Google, nom du service, enjeu présélectionné dans le formulaire)
PAGES_EXPERTISE = [
    ("expertise-audit.html", "/audit-commercial-pme/",
     "Audit commercial PME : où vos ventes se bloquent | ABHYNK",
     "Audit commercial pour PME et ETI : dix affaires étudiées, force de vente et CRM examinés, priorités à 90 jours. Première séance de diagnostic offerte.",
     "Audit commercial PME", "ventes"),
    ("expertise-performance.html", "/performance-commerciale/",
     "Consultant performance commerciale pour PME et ETI | ABHYNK",
     "Structurer l’équipe commerciale d’une PME et rendre les ventes plus prévisibles : dix affaires étudiées, étapes de vente, CRM et revue d’affaires.",
     "Conseil en performance commerciale", "ventes"),
    ("expertise-go-to-market.html", "/go-to-market/",
     "Consultant go-to-market : lancer une offre B2B | ABHYNK",
     "Stratégie go-to-market B2B : canaux comparés, coût de service, marge du partenaire, test sur quelques comptes jusqu’au réachat. Puis étendre ou arrêter.",
     "Conseil go-to-market et lancement d’offre", "offre"),
    ("expertise-direction.html", "/direction-commerciale-externalisee/",
     "Direction commerciale externalisée pour PME | ABHYNK",
     "Un directeur commercial à temps partagé, quelques jours par mois : pilotage des ventes, coaching de l’équipe, CRM et passage de relais écrit. Lille et Paris.",
     "Direction commerciale externalisée", "ventes"),
    ("expertise-revops.html", "/conseil-revops/",
     "Consultant RevOps pour PME : ventes et marketing | ABHYNK",
     "Conseil RevOps pour PME et ETI : étapes de vente communes, données partagées, prévisions fiables et tableau de bord commercial. Lille et Paris.",
     "Conseil RevOps", "ventes"),
    ("expertise-hubspot.html", "/integration-hubspot/",
     "Intégrateur HubSpot à Lille pour PME et ETI | ABHYNK",
     "Audit CRM, intégration HubSpot, reprise des données, automatisations et formation : un CRM que vos commerciaux utilisent. Lille, Hauts-de-France, Paris.",
     "Intégration HubSpot", "ventes"),
    ("expertise-ia.html", "/conseil-ia-pme/",
     "Consultant IA pour PME : un gain de temps mesuré | ABHYNK",
     "Conseil en IA pour PME : audit des tâches, pilote mesuré, intégration aux outils et formation. Un responsable valide chaque résultat. Lille et Paris.",
     "Conseil en IA pour PME", "ia"),
    ("expertise-distribution.html", "/conseil-distribution-b2b/",
     "Consultant distribution B2B et stratégie retail | ABHYNK",
     "Conseil en stratégie de distribution B2B : marge par canal, réseau de distributeurs, gamme, omnicanal. Tester sur quelques comptes, puis étendre.",
     "Conseil en distribution B2B", "offre"),
    ("expertise-poste-client.html", "/optimisation-poste-client/",
     "Optimisation du poste client : réduire votre DSO | ABHYNK",
     "Réduire les délais de paiement et le BFR de votre PME sans perdre vos clients : mesurer, prévenir, relancer. Audit du poste client offert, 30 minutes.",
     "Optimisation du poste client", "kreancia"),
    ("cabinet-lille.html", "/cabinet-conseil-lille/",
     "Cabinet de conseil pour PME à Lille | ABHYNK",
     "Cabinet de conseil pour PME et ETI à Lille et dans les Hauts-de-France : stratégie commerciale, audit, HubSpot, RevOps et IA, sur le terrain.",
     None, None),
]
AVEC_ONGLETS = {a for a, _ in ONGLETS_MISSIONS}
for nom, chemin, titre, desc, service, enjeu in PAGES_EXPERTISE:
    corps = mission(nom, chemin)
    # Sur la page de Lille, la fiche complète du cabinet (adresse, téléphone, zone) remplace la fiche de service.
    donnees = [service_ld(chemin, service, desc)] if service else [ORG]
    if chemin not in AVEC_ONGLETS:
        donnees.append(fil_ld(chemin, EXPERTISES[chemin][0]))
    faq = faq_ld(corps, chemin)
    if faq:
        donnees.append(faq)
    lien = f"/contact/?enjeu={enjeu}" if enjeu else "/contact/"
    pages.append(page(chemin, chemin.strip("/") + "/index.html", titre, desc, "missions",
        corps + appel(href=lien), donnees=donnees))

pages.append(page("/cas-pratiques/", "cas-pratiques/index.html",
    "Cas pratiques de transformation commerciale | ABHYNK",
    "Missions du cabinet, expériences de direction de Yann Hallosserie et démonstrations : la situation, la décision, le travail réalisé, le résultat, ses limites.",
    "cas", frag("cas.html") + appel()))

pages.append(page("/methode/", "methode/index.html",
    "Méthode de conseil commercial, CRM et IA contrôlée | ABHYNK",
    "Du comité de direction au terrain, sur cinq niveaux. Le CRM HubSpot et l’IA au travail, sous contrôle humain, avec un test de sortie pour chaque mission.",
    "methode", frag("methode.html") + appel()))

pages.append(page("/yann-hallosserie/", "yann-hallosserie/index.html",
    "Yann Hallosserie, fondateur d’ABHYNK | Lille et Paris",
    "Yann Hallosserie, fondateur d’ABHYNK : direction générale, commerciale, achats et marketing, puis conseil outillé par le CRM et l’IA. Lille et Paris.",
    "yann", frag("yann.html") + appel(), donnees=[YANN], og_type="profile"))

pages.append(page("/contact/", "contact/index.html",
    "Contact : parlons de votre enjeu commercial | ABHYNK",
    "Décrivez votre enjeu commercial en quelques lignes (ventes, nouvelle offre ou IA) pour accéder à une première séance de diagnostic, offerte.",
    "contact", frag("contact.html")))

pages.append(page("/kreancia/", "kreancia/index.html",
    "KREANCIA en Hauts-de-France et Île-de-France | ABHYNK",
    "ABHYNK représente KREANCIA en Hauts-de-France et en Île-de-France : relance, recouvrement et gestion du poste client pour encaisser vos factures échues.",
    "kreancia", frag("kreancia.html") + appel(
        titre="Des factures échues à encaisser ?",
        texte="Décrivez votre situation en quelques lignes. ABHYNK regarde avec vous si une solution KREANCIA convient.",
        href="/contact/?enjeu=kreancia")))

pages.append(page("/actualites/", "actualites/index.html",
    "Actualités : stratégie commerciale, CRM et IA | ABHYNK",
    "Articles courts tirés du terrain sur la stratégie commerciale des PME, le CRM et l’IA sous contrôle humain, et nouvelles du cabinet ABHYNK.",
    "actualites", frag("actualites.html") + appel(titre="Un article vous parle de votre situation ?",
        texte="Décrivez-la en quelques lignes pour accéder à une première séance de diagnostic, offerte."),
    donnees=[{"@type": "Blog", "@id": SITE + "/actualites/#blog", "name": "Actualités ABHYNK", "url": SITE + "/actualites/",
              "inLanguage": "fr-FR", "publisher": {"@id": SITE + "/#abhynk"}}]))

pages.append(page("/actualites/dix-affaires-recentes/", "actualites/dix-affaires-recentes/index.html",
    "Partir de dix affaires pour comprendre vos ventes | ABHYNK",
    "Quand les ventes ne suivent pas, l’activité ne dit pas où les affaires se bloquent. Dix affaires récentes le disent : la méthode, ce qu’on en tire, ses limites.",
    "actualites", frag("article.html") + appel(),
    donnees=[{"@type": "BlogPosting", "@id": SITE + "/actualites/dix-affaires-recentes/#article",
              "headline": "Pourquoi partir de dix affaires récentes pour comprendre vos ventes",
              "author": {"@id": SITE + "/yann-hallosserie/#yann", "@type": "Person", "name": "Yann Hallosserie"},
              "publisher": {"@id": SITE + "/#abhynk"},
              "image": SITE + "/assets/img/og-abhynk.png",
              "inLanguage": "fr-FR",
              "isPartOf": {"@id": SITE + "/actualites/#blog"},
              "mainEntityOfPage": SITE + "/actualites/dix-affaires-recentes/"},
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
                 {"@type": "ListItem", "position": 2, "name": "Actualités", "item": SITE + "/actualites/"},
                 {"@type": "ListItem", "position": 3, "name": "Partir de dix affaires récentes"}]}],
    og_type="article"))

pages.append(page("/confidentialite/", "confidentialite/index.html",
    "Confidentialité et mentions légales | ABHYNK",
    "Mentions légales du site abhynk.com, données personnelles du formulaire de contact, cookies et mesure d’audience soumis à votre accord.",
    "confidentialite", frag("confidentialite.html")))

page(None, "404.html", "Page introuvable | ABHYNK",
     "Cette page n’existe pas ou plus. Retrouvez les missions, les cas pratiques et le contact d’ABHYNK.",
     "", frag("404.html"), robots="noindex")

# Plan du site : toutes les pages indexables.
EXCLUES = set()
aujourdhui = datetime.date.today().isoformat()
urls = "\n".join(f"  <url><loc>{SITE}{c}</loc><lastmod>{aujourdhui}</lastmod></url>" for c in pages if c not in EXCLUES)
(REPO / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + urls + "\n</urlset>\n", encoding="utf-8")

(REPO / "robots.txt").write_text(f"""User-agent: *
Allow: /

Sitemap: {SITE}/sitemap.xml
""", encoding="utf-8")

# Texte intégral pour les assistants d'IA (llms.txt est rédigé à la main, à la racine du dépôt).
import sys
sys.dont_write_bytecode = True
import llms
llms.ecrire_llms_full(SITE, REPO, pages, exclues={"/actualites/", "/confidentialite/"})

print("Pages générées :", len(pages) + 1)
