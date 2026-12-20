#!/usr/bin/env python3
"""Génère les pages HTML statiques du site ABHYNK.

Usage, depuis la racine du dépôt : python3 outils/generateur/build.py
Les textes de chaque page sont dans outils/generateur/pages/ ; l'en-tête, le pied de page,
les balises pour Google et le bandeau de cookies sont communs et définis ici.
Ne modifiez pas directement les fichiers index.html : ils sont réécrits à chaque génération.
"""
import json, pathlib, html, hashlib, re

SITE = "https://www.abhynk.com"
REPO = pathlib.Path(__file__).resolve().parents[2]
FRAG = pathlib.Path(__file__).parent / "pages"

NAV = [
    ("/missions/ventes-previsibles/", "Missions", "missions"),
    ("/cas-pratiques/", "Cas pratiques", "cas"),
    ("/methode/", "Méthode et outils", "methode"),
    ("/yann-hallosserie/", "Le réseau", "yann"),
    ("/kreancia/", "Solution Poste Clients", "kreancia"),
    ("/actualites/", "Actualités", "actualites"),
]

ORG = {
    "@type": "ProfessionalService",
    "@id": SITE + "/#abhynk",
    "name": "ABHYNK",
    "url": SITE + "/",
    "logo": SITE + "/assets/img/logo-abhynk.png",
    "image": SITE + "/assets/img/og-abhynk.png",
    "slogan": "Where Excellence Meets Change",
    "description": "Conseil en stratégie commerciale pour les dirigeants de PME et d’ETI, de la décision jusqu’au travail des équipes, avec le CRM et l’IA sous contrôle humain.",
    "telephone": "+33608239474",
    "address": {"@type": "PostalAddress", "streetAddress": "14 rue Desmazières", "postalCode": "59800",
                "addressLocality": "Lille", "addressCountry": "FR"},
    "areaServed": ["Lille", "Paris", "France"],
    "founder": {"@type": "Person", "@id": SITE + "/yann-hallosserie/#yann", "name": "Yann Hallosserie"},
}

def jsonld(data):
    return '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, indent=1) + "\n</script>\n"

def entete(courant):
    lignes = []
    for href, libelle, cle in NAV:
        cur = ' aria-current="page"' if cle == courant else ""
        lignes.append(f'        <li><a href="{href}"{cur}>{libelle}</a></li>')
    cur = ' aria-current="page"' if courant == "contact" else ""
    lignes.append(f'        <li><a class="bouton bouton--principal" href="/contact/"{cur}>Parler de mon enjeu</a></li>')
    return f"""<a class="lien-evitement" href="#contenu">Aller au contenu</a>
<div class="bande-couleurs" aria-hidden="true"><span></span><span></span><span></span><span></span></div>
<!-- Bandeau à retirer avant la mise en ligne, avec les mentions [À COMPLÉTER]. -->
<div class="bandeau-provisoire" role="note">Site en préparation : textes provisoires tant qu’ils ne sont pas validés</div>
<header class="entete">
  <div class="entete__ligne">
    <a class="entete__logo" href="/"><img src="/assets/img/logo-abhynk.png" alt="ABHYNK, accueil" width="220" height="240"></a>
    <button class="bouton-menu" type="button" aria-expanded="false" aria-controls="nav-principale">Menu</button>
    <nav id="nav-principale" class="nav-principale" aria-label="Navigation principale">
      <ul>
{chr(10).join(lignes)}
      </ul>
    </nav>
  </div>
</header>
"""

def pied(courant):
    def lien(href, libelle, cle):
        cur = ' aria-current="page"' if cle == courant else ""
        return f'        <li><a href="{href}"{cur}>{libelle}</a></li>'
    liens = "\n".join([
        lien("/contact/", "Contact", "contact"),
        lien("/actualites/", "Actualités", "actualites"),
        lien("/kreancia/", "Représentation KREANCIA", "kreancia"),
        lien("/confidentialite/", "Confidentialité et mentions légales", "confidentialite"),
    ])
    return f"""<footer class="pied">
  <div class="conteneur pied__ligne">
    <div class="pied__identite">
      <img src="/assets/img/logo-abhynk.png" alt="ABHYNK" width="220" height="240" loading="lazy">
      <p>Lille et Paris · Where Excellence Meets Change</p>
      <p>Téléphone : <a href="tel:+33608239474">06 08 23 94 74</a></p>
      <div class="pied__marguerite">
        <img src="/assets/img/logo-marguerite-consulting.png" alt="Marguerite Consulting" width="201" height="192" loading="lazy">
        <p>Yann Hallosserie est aussi cofondateur de Marguerite Consulting, collectif de consultants en IT, retail et tech.</p>
      </div>
    </div>
    <nav aria-label="Liens utiles">
      <ul>
{liens}
        <li hidden data-avec-js><button type="button" class="bouton-lien" data-gerer-cookies>Gérer les cookies</button></li>
      </ul>
      <a class="bouton-linkedin" href="https://www.linkedin.com/in/yann-hallosserie-969baa/" rel="noopener"><svg class="icone-linkedin" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 1 1 0-4.125 2.062 2.062 0 0 1 0 4.125zM7.119 20.452H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg><span>Yann Hallosserie sur LinkedIn</span></a>
    </nav>
  </div>
</footer>

<div id="consentement" class="consentement" role="region" aria-label="Cookies et mesure d’audience" hidden>
  <div class="consentement__ligne">
    <p class="consentement__texte">Nous mesurons la fréquentation avec HubSpot et Google Analytics seulement si vous l’acceptez. Ces outils nous disent quelles pages vous ont amené vers nous. <a href="/confidentialite/#cookies">En savoir plus</a></p>
    <div class="consentement__boutons">
      <button type="button" class="plein" data-consentement="refuser">Refuser</button>
      <button type="button" data-consentement="personnaliser">Choisir</button>
      <button type="button" class="plein" data-consentement="accepter">Accepter</button>
    </div>
  </div>
  <div class="consentement__details" hidden>
    <label class="case"><input type="checkbox" id="consentement-hubspot"> HubSpot : relie votre visite à une éventuelle demande de contact (source de la visite, pages vues).</label>
    <label class="case"><input type="checkbox" id="consentement-ga4"> Google Analytics : statistiques de fréquentation du site.</label>
    <div><button type="button" class="plein" data-consentement="enregistrer">Enregistrer mon choix</button></div>
  </div>
</div>
"""

def appel(titre="Parlons de votre enjeu", texte="Décrivez votre situation en quelques lignes pour accéder à une première séance de diagnostic, offerte.", href="/contact/"):
    return f"""
<section class="appel">
  <div class="conteneur appel__ligne">
    <div class="appel__texte">
      <h2>{titre}</h2>
      <p>{texte}</p>
    </div>
    <a class="bouton bouton--principal" href="{href}">Parler de mon enjeu</a>
  </div>
</section>
"""

def version(fichier):
    """Empreinte courte du fichier, ajoutée à son adresse pour que les navigateurs prennent la nouvelle version."""
    return hashlib.sha256((REPO / fichier).read_bytes()).hexdigest()[:8]

def page(chemin, sortie, titre, description, nav, corps, donnees=None, robots=None, og_type="website"):
    assert len(titre) <= 65, (titre, len(titre))
    assert len(description) <= 160, (chemin, len(description))
    t, d = html.escape(titre), html.escape(description)
    ld = ""
    if donnees:
        ld = jsonld({"@context": "https://schema.org", "@graph": donnees} if isinstance(donnees, list) else dict({"@context": "https://schema.org"}, **donnees))
    rob = f'<meta name="robots" content="{robots}">\n' if robots else ""
    canon = f'<link rel="canonical" href="{SITE}{chemin}">\n' if chemin else ""
    doc = f"""<!doctype html>
<html lang="fr">
<!-- Fichier généré par outils/generateur/build.py : modifier les textes dans outils/generateur/pages/ (voir README.md). -->
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
{canon}{rob}<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="ABHYNK">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{SITE}{chemin or '/'}">
<meta property="og:image" content="{SITE}/assets/img/og-abhynk.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/barlow-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/barlow-condensed-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/style.css?v={version('assets/css/style.css')}">
<script src="/assets/js/config.js?v={version('assets/js/config.js')}" defer></script>
<script src="/assets/js/site.js?v={version('assets/js/site.js')}" defer></script>
{ld}</head>
<body>
{entete(nav)}
<main id="contenu">
{corps.strip()}
</main>

{pied(nav)}</body>
</html>
"""
    cible = REPO / sortie
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_text(doc, encoding="utf-8")
    return chemin

ILLUS = pathlib.Path(__file__).parent / "illustrations"

def illustration(m):
    """Remplace {{ILLUSTRATION:nom}} par l'illustration SVG du même nom, placée en haut à gauche de la page."""
    svg = (ILLUS / (m.group(1) + ".svg")).read_text(encoding="utf-8").strip()
    return f'<figure class="hero__illustration">{svg}</figure>'

def frag(nom):
    texte = (FRAG / nom).read_text(encoding="utf-8")
    return re.sub(r"\{\{ILLUSTRATION:([a-z0-9-]+)\}\}", illustration, texte)

if __name__ == "__main__":
    exec((pathlib.Path(__file__).parent / "pages.py").read_text(encoding="utf-8"))
