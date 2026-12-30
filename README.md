# Site abhynk.com

Version 2.6 du 30 décembre 2026 (référencement : une page par requête principale ; pages Missions reprises de la V2.4).

Site statique d’ABHYNK, pensé pour un hébergement mutualisé OVH (Apache). Pas de serveur applicatif :
les demandes de contact partent directement vers un formulaire HubSpot, et la mesure d’audience
(HubSpot, Google Analytics 4) ne se charge qu’après l’accord du visiteur.

## Pages

| Adresse | Fichier source du texte |
| --- | --- |
| `/` | `outils/generateur/pages/accueil.html` |
| `/audit-commercial-pme/` | `outils/generateur/pages/expertise-audit.html` |
| `/performance-commerciale/` | `outils/generateur/pages/expertise-performance.html` (avant la V2.5 : `/missions/ventes-previsibles/`) |
| `/go-to-market/` | `outils/generateur/pages/expertise-go-to-market.html` (avant : `/missions/lancer-une-offre/`) |
| `/direction-commerciale-externalisee/` | `outils/generateur/pages/expertise-direction.html` |
| `/conseil-revops/` | `outils/generateur/pages/expertise-revops.html` |
| `/integration-hubspot/` | `outils/generateur/pages/expertise-hubspot.html` |
| `/conseil-ia-pme/` | `outils/generateur/pages/expertise-ia.html` (avant : `/missions/ia-controlee/`) |
| `/conseil-distribution-b2b/` | `outils/generateur/pages/expertise-distribution.html` |
| `/optimisation-poste-client/` | `outils/generateur/pages/expertise-poste-client.html` |
| `/cabinet-conseil-lille/` | `outils/generateur/pages/cabinet-lille.html` |
| `/cas-pratiques/` | `outils/generateur/pages/cas.html` |
| `/methode/` | `outils/generateur/pages/methode.html` |
| `/yann-hallosserie/` | `outils/generateur/pages/yann.html` |
| `/contact/` | `outils/generateur/pages/contact.html` |
| `/kreancia/` | `outils/generateur/pages/kreancia.html` (indexée depuis la V2.4 : accord de KREANCIA reçu) |
| `/kreancia/simulateur.html` | Simulateur de gain KREANCIA, édition publique fournie par Yann (fichier autonome, hors générateur ; seuls ses liens ont été repointés vers ce site). Le formulaire de contact reprend le résumé joint par le simulateur (`?message=`). |
| `/actualites/` | `outils/generateur/pages/actualites.html` |
| `/actualites/dix-affaires-recentes/` | `outils/generateur/pages/article.html` |
| `/confidentialite/` | `outils/generateur/pages/confidentialite.html` |
| `/404.html` | `outils/generateur/pages/404.html` |

## Référencement

Une page vise une requête principale. Ne pas donner la même requête à deux pages : elles se feraient concurrence dans Google.

| Page | Requête principale | Requêtes secondaires |
| --- | --- | --- |
| `/` | conseil en stratégie et performance commerciale | cabinet de conseil en stratégie commerciale |
| `/audit-commercial-pme/` | audit commercial PME | diagnostic commercial PME, audit force de vente |
| `/performance-commerciale/` | consultant performance commerciale | structurer une équipe commerciale, accompagnement développement commercial |
| `/go-to-market/` | consultant go-to-market | lancement d’offre, mise sur le marché, nouveau marché |
| `/direction-commerciale-externalisee/` | direction commerciale externalisée | directeur commercial à temps partagé |
| `/conseil-revops/` | consultant RevOps | alignement marketing et ventes, tableau de bord commercial |
| `/integration-hubspot/` | intégrateur HubSpot (Lille) | audit CRM, automatisation des processus commerciaux |
| `/conseil-ia-pme/` | consultant IA PME | audit IA, formation IA, prospection et IA |
| `/conseil-distribution-b2b/` | consultant distribution B2B | category management, omnicanal B2B, retail |
| `/optimisation-poste-client/` | optimisation du poste client | réduire le DSO, optimiser le BFR |
| `/cabinet-conseil-lille/` | cabinet conseil PME Lille | consultant IA, RevOps, stratégie commerciale à Lille |

- Une seule page locale : des pages presque identiques par ville peuvent être traitées par Google comme des pages satellites.
- Les volumes de recherche ne sont pas mesurés (unités API Semrush insuffisantes en décembre 2026).
- Douze questions de dirigeants ont leur réponse dans ces pages ; la page Actualités les réunit. Un lien `…/#identifiant` ouvre la bonne réponse.
- Pages Missions (V2.6, demande de Yann) : `/performance-commerciale/`, `/go-to-market/` et `/conseil-ia-pme/` affichent les titres et les textes de la V2.4, avec leurs trois onglets. Seuls l’adresse, le titre et la description pour Google visent la requête principale.
- « Missions » dans le menu mène à `/performance-commerciale/`. Les autres expertises sont liées depuis l’accueil, le pied de page et les liens « À voir aussi » (`{{VOISINES:…}}`), dont les listes sont en tête de `outils/generateur/build.py`.
- Adresse changée ou page retirée : ajouter une redirection permanente dans `.htaccess`.

## Modifier une page

Les fichiers `index.html` sont générés : ne les modifiez pas à la main.

1. Modifier le texte dans `outils/generateur/pages/`.
2. Titres Google, descriptions et données structurées : `outils/generateur/pages.py`.
   En-tête, pied de page, bandeau de cookies et balises communes : `outils/generateur/build.py`.
   Illustrations du haut de page (V2.1) : `outils/generateur/illustrations/`, une par page, insérée par `{{ILLUSTRATION:nom}}`. Le texte de la balise `<title>` de chaque fichier décrit l’illustration aux lecteurs d’écran.
3. Depuis la racine du dépôt : `python3 outils/generateur/build.py` (Python 3, sans dépendance).
   Le script régénère toutes les pages, `sitemap.xml`, `robots.txt` et `llms-full.txt`.
4. Aperçu local : `python3 -m http.server 8000`, puis http://localhost:8000.
   Les redirections de `.htaccess` ne fonctionnent qu’avec Apache.

## Fichiers pour les assistants d’IA : `llms.txt` et `llms-full.txt`

Deux fichiers à la racine du site aident les assistants d’IA (ChatGPT, Claude, Perplexity, Gemini…) à présenter ABHYNK sans erreur. Ils suivent la proposition [llms.txt](https://llmstxt.org/) (version 2.1, novembre 2026).

- `llms.txt` est **rédigé à la main** : présentation du cabinet, faits clés, règles de lecture des chiffres (mission du cabinet, expérience de direction de Yann, démonstration sur données fictives) et liens vers les pages. À relire chaque fois qu’un chiffre, une offre ou un nom change sur le site.
- `llms-full.txt` est **généré** par `build.py` (module `outils/generateur/llms.py`) : il reprend la présentation de `llms.txt` (tout ce qui précède la première rubrique `##`), puis le texte de chaque page publique. Les mentions `[À COMPLÉTER : …]` en sont retirées ; un paragraphe qui contient `[À VALIDER : …]` ou `[À VÉRIFIER : …]` est retiré en entier. Les pages Actualités (liste) et Confidentialité n’y figurent pas.

Les deux fichiers se déposent à la racine du dossier `www` chez OVH, avec `.htaccess` (qui les sert en UTF-8).

## Réglages : `assets/js/config.js`

| Réglage | Rôle |
| --- | --- |
| `hubspotPortalId` | Identifiant du portail HubSpot **d’ABHYNK** (pas celui d’un client). |
| `hubspotRegion` | `eu1` si le portail est hébergé en Europe (adresse `app-eu1.hubspot.com`), sinon `na1`. |
| `hubspotContactFormGuid` | Formulaire de contact : champs `firstname`, `lastname`, `email`, `company`, la propriété d’enjeu et `message`. |
| `hubspotNewsletterFormGuid` | Formulaire d’inscription aux articles : champ `email`. |
| `hubspotNewsletterSubscriptionId` | Type d’abonnement « Articles », si le portail utilise les options de consentement. |
| `hubspotEnjeuProperty` | Propriété de contact qui reçoit l’enjeu : `ventes`, `offre`, `ia`, `kreancia`, `autre`. |
| `meetingUrl` | Agenda HubSpot de la page Contact (échange en visio). |
| `meetingUrlKreancia` | Agenda HubSpot de la page KREANCIA (audit offert du poste client). |
| `ga4MeasurementId` | Identifiant Google Analytics 4 (`G-…`), facultatif. |
| `contactPhone`, `contactEmail` | Coordonnées affichées si l’envoi échoue ; le courriel remplace aussi les emplacements `[À COMPLÉTER : courriel public]`. |

Tant que le portail ou le formulaire n’est pas renseigné, le formulaire n’envoie rien et affiche le téléphone.

### Formulaires HubSpot

- Créer les formulaires dans le portail ABHYNK. L’envoi passe par l’interface publique de soumission
  (`api-eu1.hsforms.com/submissions/v3/integration/submit/…`), sans clé secrète.
- Désactiver le reCAPTCHA de ces formulaires : il bloque les envois par cette interface.
  La protection contre les robots repose sur un champ invisible.
- Si un envoi est refusé, tester un formulaire de type « hérité » (legacy) : certains nouveaux
  formulaires n’acceptent pas cette interface. À vérifier au premier essai.
- Créer la propriété de contact de l’enjeu (liste déroulante avec les cinq valeurs ci-dessus).

## Mesure d’audience et consentement

- Bandeau à la première visite : Refuser et Accepter ont le même poids visuel ; Choisir permet de régler HubSpot et GA4 séparément.
- Le choix est gardé six mois dans le navigateur (`localStorage`, clé `abhynk-consentement`).
- HubSpot et GA4 ne se chargent qu’après accord ; GA4 limite ses cookies à 13 mois.
- Le bouton « Gérer les cookies » du pied de page rouvre le bandeau. Un retrait d’accord efface les cookies de mesure.
- Le jeton de visite HubSpot (`hutk`) n’est joint à une demande de contact que si le visiteur a accepté HubSpot.
- Les agendas de rendez-vous HubSpot ne s’affichent dans la page qu’avec l’accord HubSpot ; sinon, un bouton les ouvre dans un nouvel onglet.
- Les agendas sont servis par HubSpot sous meetings-eu1.hubspot.com : abhynk.com et www.abhynk.com pointent vers OVH, le domaine personnalisé des réunions a été retiré dans HubSpot (20/12/2026).

## Hébergement OVH

- Le site est relié au dossier `www` de l’hébergement : c’est dans ce dossier, et non à la racine du FTP, qu’il faut déposer les fichiers.
- Si `config.js` ou `style.css` change, le numéro `?v=` change dans toutes les pages : renvoyer aussi tous les fichiers `index.html` et `404.html`.

## Avant la mise en ligne

- [ ] Rechercher `[À COMPLÉTER`, `[À VALIDER` et `[À VÉRIFIER` dans `outils/generateur/` et traiter chaque mention.
- [x] Retirer le bandeau « Site en préparation » et les mentions « Texte provisoire » (V2.4).
- [ ] Renseigner `assets/js/config.js`, puis tester un envoi réel des deux formulaires.
- [x] Accords de principe des clients et marques cités, dont KREANCIA (V2.4) : la page KREANCIA est indexée et dans le plan du site.
- [ ] Faire relire la page Confidentialité et mentions légales par un juriste.
- [ ] Choisir l’outil de publication des articles (HubSpot, WordPress…) : le site statique impose de passer par ce dépôt.
- [x] HTTPS et adresse avec www : activés dans `.htaccess` (V2.5). Certificat de www.abhynk.com vérifié le 30/12/2026.
- [ ] Déposer le contenu dans le dossier `www` de l’hébergement OVH, sans les dossiers `.git` et `outils` (ce dernier est de toute façon bloqué par `.htaccess`).
- [ ] Déclarer `sitemap.xml` dans Google Search Console.

## Polices et images

Barlow et Barlow Condensed sont servies depuis `assets/fonts/` (licence SIL Open Font License, fichiers `OFL-*.txt`),
sans appel à Google Fonts. Le logo KREANCIA est un fichier de 200 px : demander une version vectorielle.
