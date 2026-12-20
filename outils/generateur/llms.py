"""Écrit llms-full.txt : le texte des pages publiques du site, en Markdown, pour les assistants d'IA.

Appelé par pages.py à la fin de la génération, à partir des pages HTML déjà écrites.
llms.txt (à la racine du dépôt) est rédigé à la main ; llms-full.txt reprend sa présentation
(tout ce qui précède la première rubrique « ## »), puis le texte de chaque page.

Les mentions [À COMPLÉTER : …] sont retirées. Un paragraphe qui contient [À VALIDER : …] ou
[À VÉRIFIER : …] est retiré en entier, car son contenu n'est pas encore validé.
"""
import re, datetime
from html.parser import HTMLParser

VIDES = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BLOCS = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "summary", "dt", "dd", "figcaption", "td", "th"}
IGNORES = {"script", "style", "svg", "form", "button", "nav", "img", "figure", "noscript", "template",
           "iframe", "input", "select", "textarea", "label"}
# Classes sans intérêt hors du navigateur : boutons, agendas, fil d'Ariane, numéros décoratifs, bandeau d'appel.
CLASSES_IGNOREES = {"agenda", "fil-ariane", "filtres", "sr-only", "numero", "appel", "hero__illustration",
                    "bouton-lien"}


class Noeud:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.enfants = tag, dict(attrs), parent, []

    def classes(self):
        return set((self.attrs.get("class") or "").split())


class Arbre(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.racine = self.courant = Noeud("racine", [], None)

    def handle_starttag(self, tag, attrs):
        n = Noeud(tag, attrs, self.courant)
        self.courant.enfants.append(n)
        if tag not in VIDES:
            self.courant = n

    def handle_startendtag(self, tag, attrs):
        self.courant.enfants.append(Noeud(tag, attrs, self.courant))

    def handle_endtag(self, tag):
        n = self.courant
        while n is not self.racine and n.tag != tag:
            n = n.parent
        if n is not self.racine:
            self.courant = n.parent

    def handle_data(self, data):
        self.courant.enfants.append(data)


def ignore(n):
    if n.tag in IGNORES or "hidden" in n.attrs or n.attrs.get("aria-hidden") == "true" or n.classes() & CLASSES_IGNOREES:
        return True
    parent = n.parent.classes() if n.parent else set()
    # Boutons : seuls ceux qui mènent hors du site (agenda, LinkedIn) ou vers un fichier (simulateur) sont gardés.
    if "bouton" in n.classes():
        href = n.attrs.get("href", "")
        return not (href.startswith("http") or href.endswith(".html"))
    # Bouton de partage, texte d'attente de l'agenda, mot « représente » entre deux logos.
    if "/sharing/" in n.attrs.get("href", ""):
        return True
    return ("agenda__sans-accord" in parent and n.tag == "p") or ("logos-partenaires" in parent and n.tag == "span")


def est_bloc(n):
    return isinstance(n, Noeud) and (n.tag in BLOCS or n.tag in {"div", "section", "article", "ul", "ol",
                                                                  "details", "dl", "table", "tbody", "thead",
                                                                  "tr", "header", "footer", "aside", "blockquote"})


class Texte:
    """Texte d'un bloc, avec l'état des mentions à compléter ou à valider qu'il contenait."""
    def __init__(self):
        self.morceaux, self.a_valider = [], False


def en_ligne(n, site, t):
    """Texte en ligne d'un nœud, en Markdown."""
    if isinstance(n, str):
        t.morceaux.append(re.sub(r"\s+", " ", n))
        return
    if ignore(n):
        return
    cl = n.classes()
    if "a-completer" in cl:
        contenu = "".join(x for x in n.enfants if isinstance(x, str))
        if contenu.strip().startswith(("[À VALIDER", "[À VÉRIFIER")):
            t.a_valider = True
        return
    if n.tag == "br":
        t.morceaux.append(" ")
        return
    sous = Texte()
    for e in n.enfants:
        en_ligne(e, site, sous)
    t.a_valider |= sous.a_valider
    texte = "".join(sous.morceaux)
    nu = texte.strip()
    if not nu:
        t.morceaux.append(texte)
        return
    if "etiquette" in cl:
        t.morceaux.append(f" Étiquette : {nu}. ")
    elif "carte__meta" in cl and n.tag == "span":
        t.morceaux.append(f" Thème : {nu}. ")
    elif n.tag in ("strong", "b"):
        t.morceaux.append(f"**{nu}** " if texte.endswith(" ") else f"**{nu}**")
    elif n.tag in ("em", "i"):
        t.morceaux.append(f"*{nu}*")
    elif n.tag == "a":
        href = n.attrs.get("href", "")
        if href.startswith("/"):
            href = site + href
        if href.startswith(("http://", "https://")):
            t.morceaux.append(f"[{nu}]({href})")
        else:
            t.morceaux.append(nu)
    else:
        t.morceaux.append(texte)


def nettoyer(texte):
    texte = re.sub(r"\s+", " ", texte).strip()
    texte = re.sub(r"\s+([.,)])", r"\1", texte)
    texte = re.sub(r"\.\s*\.", ".", texte)
    return texte


def bloc_texte(n, site):
    t = Texte()
    for e in n.enfants:
        en_ligne(e, site, t)
    texte = nettoyer("".join(t.morceaux))
    if t.a_valider or not texte or texte.endswith(":"):
        return None
    return texte


TITRES = {"h1": "##", "h2": "###", "h3": "####", "h4": "#####", "h5": "#####", "h6": "#####"}


def blocs(n, site):
    """Liste des blocs Markdown d'un conteneur."""
    sortie, en_cours = [], Texte()

    def vider():
        texte = nettoyer("".join(en_cours.morceaux))
        if texte and not en_cours.a_valider and not texte.endswith(":"):
            sortie.append(texte)
        en_cours.morceaux, en_cours.a_valider = [], False

    valeur = None  # chiffre clé en attente de son libellé
    for e in n.enfants:
        if isinstance(e, Noeud) and ignore(e):
            continue
        if not est_bloc(e):
            en_ligne(e, site, en_cours)
            continue
        vider()
        if e.tag in TITRES:
            texte = bloc_texte(e, site)
            if texte:
                sortie.append(f"{TITRES[e.tag]} {texte}")
        elif e.tag in ("ul", "ol"):
            puces = []
            for li in e.enfants:
                if not isinstance(li, Noeud) or li.tag != "li" or ignore(li):
                    continue
                if any(est_bloc(x) for x in li.enfants if isinstance(x, Noeud) and not ignore(x)):
                    sortie.extend(blocs(li, site))
                else:
                    texte = bloc_texte(li, site)
                    if texte:
                        puces.append(f"- {texte}")
            if puces:
                sortie.append("\n".join(puces))
        elif e.tag == "details":
            question = next((bloc_texte(x, site) for x in e.enfants
                             if isinstance(x, Noeud) and x.tag == "summary"), None)
            reste = Noeud("div", [], e)
            reste.enfants = [x for x in e.enfants if not (isinstance(x, Noeud) and x.tag == "summary")]
            reponse = blocs(reste, site)
            if question and reponse:
                sortie.append(f"**{question}**")
                sortie.extend(reponse)
        elif e.tag in BLOCS:
            texte = bloc_texte(e, site)
            if not texte:
                continue
            if "chiffre__valeur" in e.classes():
                valeur = texte
                continue
            if valeur:
                texte, valeur = f"**{valeur}** {texte}", None
            sortie.append(texte)
        else:
            sortie.extend(blocs(e, site))
    vider()
    return sortie


def page_markdown(html_page, site):
    arbre = Arbre()
    arbre.feed(html_page)

    def trouver(n, tag):
        for e in n.enfants:
            if isinstance(e, Noeud):
                if e.tag == tag:
                    return e
                r = trouver(e, tag)
                if r:
                    return r
        return None

    main = trouver(arbre.racine, "main")
    lignes = blocs(main, site)
    # Un intertitre dont tout le contenu a été retiré disparaît aussi.
    niveau = lambda l: len(l) - len(l.lstrip("#")) if l.startswith("#") else 99
    gardees = []
    for i, l in enumerate(lignes):
        suivante = lignes[i + 1] if i + 1 < len(lignes) else None
        if niveau(l) < 99 and (suivante is None or niveau(suivante) <= niveau(l)):
            continue
        gardees.append(l)
    lignes = gardees
    # Le titre de la page passe en tête, une seule fois.
    titre = next((l for l in lignes if l.startswith("## ")), None)
    if titre:
        lignes.remove(titre)
    return titre, lignes


def ecrire_llms_full(site, repo, chemins, exclues=()):
    presentation = (repo / "llms.txt").read_text(encoding="utf-8").split("\n## ", 1)[0].strip()
    presentation = re.sub(r"^# .*", "# ABHYNK : texte intégral du site", presentation, count=1)
    parties = [presentation, (
        f"Ce fichier reprend le texte des pages publiques de {site}/, généré le "
        f"{datetime.date.today().isoformat()} à partir du site. Les mentions encore à compléter "
        f"ou à valider en sont retirées. Résumé et liens : {site}/llms.txt")]
    for chemin in chemins:
        if chemin in exclues:
            continue
        fichier = repo / (chemin.strip("/") + "/index.html" if chemin != "/" else "index.html")
        titre, lignes = page_markdown(fichier.read_text(encoding="utf-8"), site)
        parties.append("---")
        if chemin == "/" and titre:
            titre = "## Accueil : " + titre[3:]
        parties.append((titre or "## " + chemin) + f"\n\nAdresse : {site}{chemin}")
        parties.extend(lignes)
    texte = "\n\n".join(parties) + "\n"
    texte = re.sub(r"\n{3,}", "\n\n", texte)
    (repo / "llms-full.txt").write_text(texte, encoding="utf-8")
