/*
  Comportements du site ABHYNK :
  1. menu sur mobile, sous-menu « Missions », ouverture des questions fréquentes ;
  2. bandeau de consentement, puis chargement de HubSpot et de Google Analytics
     seulement après l'accord du visiteur ;
  3. envoi des formulaires vers HubSpot (API publique de soumission de formulaires) ;
  4. filtres de la page Actualités ;
  5. lien de prise de rendez-vous et courriel public, lus dans config.js.
*/
(function () {
  "use strict";

  var config = window.ABHYNK_CONFIG || {};
  var doc = document;
  doc.documentElement.classList.add("js");
  doc.querySelectorAll("[data-avec-js]").forEach(function (element) { element.hidden = false; });

  /* 1. Menu sur mobile */
  var boutonMenu = doc.querySelector(".bouton-menu");
  var nav = doc.getElementById("nav-principale");
  if (boutonMenu && nav) {
    nav.setAttribute("data-ouvert", "false");
    boutonMenu.addEventListener("click", function () {
      var ouvert = boutonMenu.getAttribute("aria-expanded") === "true";
      boutonMenu.setAttribute("aria-expanded", String(!ouvert));
      nav.setAttribute("data-ouvert", String(!ouvert));
    });
  }

  /* Sous-menu « Missions » : clic pour ouvrir ou fermer, Échap ou clic ailleurs pour fermer */
  var boutonMissions = doc.querySelector(".nav-missions__bouton");
  if (boutonMissions) {
    var blocMissions = boutonMissions.parentNode;
    var ouvrirMissions = function (ouvert) { boutonMissions.setAttribute("aria-expanded", String(ouvert)); };
    boutonMissions.addEventListener("click", function () {
      ouvrirMissions(boutonMissions.getAttribute("aria-expanded") !== "true");
    });
    doc.addEventListener("click", function (evenement) {
      if (!blocMissions.contains(evenement.target)) { ouvrirMissions(false); }
    });
    blocMissions.addEventListener("focusout", function (evenement) {
      if (evenement.relatedTarget && !blocMissions.contains(evenement.relatedTarget)) { ouvrirMissions(false); }
    });
    doc.addEventListener("keydown", function (evenement) {
      if (evenement.key === "Escape" && boutonMissions.getAttribute("aria-expanded") === "true") {
        ouvrirMissions(false);
        boutonMissions.focus();
      }
    });
  }

  /* Un lien vers une question fréquente (#…) ouvre sa réponse */
  function ouvrirQuestion() {
    var cible = window.location.hash.length > 1 ? doc.getElementById(window.location.hash.slice(1)) : null;
    if (cible && cible.tagName === "DETAILS") { cible.open = true; cible.scrollIntoView(); }
  }
  window.addEventListener("hashchange", ouvrirQuestion);
  ouvrirQuestion();

  /* 2. Consentement */
  var CLE_CHOIX = "abhynk-consentement";
  var DUREE_CHOIX = 182 * 24 * 60 * 60 * 1000; // le choix est redemandé au bout de six mois

  function lireChoix() {
    try {
      var choix = JSON.parse(window.localStorage.getItem(CLE_CHOIX));
      if (choix && typeof choix.date === "number" && Date.now() - choix.date < DUREE_CHOIX) {
        return choix;
      }
    } catch (erreur) { /* stockage indisponible : on redemande */ }
    return null;
  }

  function enregistrerChoix(choix) {
    choix.date = Date.now();
    try { window.localStorage.setItem(CLE_CHOIX, JSON.stringify(choix)); } catch (erreur) { /* sans effet */ }
  }

  function chargerScript(src, id) {
    if (id && doc.getElementById(id)) { return; }
    var script = doc.createElement("script");
    script.src = src;
    script.async = true;
    if (id) { script.id = id; }
    doc.head.appendChild(script);
  }

  function activerMesure(choix) {
    if (choix.hubspot && config.hubspotPortalId) {
      var hoteSuivi = config.hubspotRegion === "eu1" ? "js-eu1.hs-scripts.com" : "js.hs-scripts.com";
      chargerScript("https://" + hoteSuivi + "/" + encodeURIComponent(config.hubspotPortalId) + ".js", "hs-script-loader");
    }
    if (choix.ga4 && config.ga4MeasurementId) {
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag("js", new Date());
      // Cookies Google Analytics limités à 13 mois, durée maximale admise par la CNIL.
      window.gtag("config", config.ga4MeasurementId, { cookie_expires: 13 * 30 * 24 * 60 * 60 });
      chargerScript("https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(config.ga4MeasurementId), "ga4-loader");
    }
  }

  function effacerCookiesDeMesure() {
    var noms = ["hubspotutk", "__hstc", "__hssc", "__hssrc", "_ga"];
    doc.cookie.split(";").forEach(function (morceau) {
      var nom = morceau.split("=")[0].trim();
      if (nom.indexOf("_ga_") === 0) { noms.push(nom); }
    });
    var hote = window.location.hostname;
    var domaines = ["", hote, "." + hote, "." + hote.replace(/^www\./, "")];
    noms.forEach(function (nom) {
      domaines.forEach(function (domaine) {
        doc.cookie = nom + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/" + (domaine ? "; domain=" + domaine : "");
      });
    });
  }

  var bandeau = doc.getElementById("consentement");
  if (bandeau) {
    var details = bandeau.querySelector(".consentement__details");
    var caseHubspot = doc.getElementById("consentement-hubspot");
    var caseGa4 = doc.getElementById("consentement-ga4");
    var choixActuel = lireChoix();

    var ouvrirBandeau = function (avecDetails) {
      var choix = lireChoix() || { hubspot: false, ga4: false };
      if (caseHubspot) { caseHubspot.checked = !!choix.hubspot; }
      if (caseGa4) { caseGa4.checked = !!choix.ga4; }
      if (details) { details.hidden = !avecDetails; }
      bandeau.hidden = false;
      var premier = bandeau.querySelector("button");
      if (avecDetails && premier) { premier.focus(); }
    };

    var appliquerChoix = function (choix) {
      var avant = lireChoix();
      enregistrerChoix(choix);
      bandeau.hidden = true;
      var retrait = avant && ((avant.hubspot && !choix.hubspot) || (avant.ga4 && !choix.ga4));
      if (retrait) {
        effacerCookiesDeMesure();
        window.location.reload();
        return;
      }
      activerMesure(choix);
      afficherAgenda();
    };

    bandeau.addEventListener("click", function (evenement) {
      var cible = evenement.target.closest("[data-consentement]");
      if (!cible) { return; }
      var action = cible.getAttribute("data-consentement");
      if (action === "refuser") { appliquerChoix({ hubspot: false, ga4: false }); }
      if (action === "accepter") { appliquerChoix({ hubspot: true, ga4: true }); }
      if (action === "personnaliser") { details.hidden = false; if (caseHubspot) { caseHubspot.focus(); } }
      if (action === "enregistrer") {
        appliquerChoix({ hubspot: !!(caseHubspot && caseHubspot.checked), ga4: !!(caseGa4 && caseGa4.checked) });
      }
    });

    doc.querySelectorAll("[data-gerer-cookies]").forEach(function (lien) {
      lien.addEventListener("click", function (evenement) {
        evenement.preventDefault();
        ouvrirBandeau(true);
      });
    });

    if (choixActuel) {
      activerMesure(choixActuel);
    } else {
      ouvrirBandeau(false);
    }
  }

  /* 3. Formulaires envoyés à HubSpot */
  function lireCookie(nom) {
    var trouve = doc.cookie.match(new RegExp("(?:^|; )" + nom + "=([^;]*)"));
    return trouve ? decodeURIComponent(trouve[1]) : null;
  }

  function hubspotPret(guid) {
    return Boolean(config.hubspotPortalId && guid);
  }

  function envoyerHubSpot(guid, champs, consentement) {
    var hote = config.hubspotRegion === "eu1" ? "api-eu1.hsforms.com" : "api.hsforms.com";
    var url = "https://" + hote + "/submissions/v3/integration/submit/" +
      encodeURIComponent(config.hubspotPortalId) + "/" + encodeURIComponent(guid);
    var contexte = { pageUri: window.location.href, pageName: doc.title };
    var choix = lireChoix();
    var hutk = choix && choix.hubspot ? lireCookie("hubspotutk") : null;
    if (hutk) { contexte.hutk = hutk; } // relie la demande à la visite, seulement avec l'accord du visiteur
    return window.fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(consentement
        ? { fields: champs, context: contexte, legalConsentOptions: consentement }
        : { fields: champs, context: contexte })
    }).then(function (reponse) {
      if (!reponse.ok) { throw new Error("Réponse HubSpot " + reponse.status); }
      return reponse;
    });
  }

  function afficherStatut(zone, type, texte) {
    zone.className = "statut statut--" + type;
    zone.textContent = texte;
    if (type === "erreur" && config.contactPhone) {
      zone.appendChild(doc.createTextNode(" Appelez le "));
      var tel = doc.createElement("a");
      tel.href = "tel:+33" + config.contactPhone.replace(/\s/g, "").replace(/^0/, "");
      tel.textContent = config.contactPhone;
      zone.appendChild(tel);
      if (config.contactEmail) {
        zone.appendChild(doc.createTextNode(" ou écrivez à "));
        var courriel = doc.createElement("a");
        courriel.href = "mailto:" + config.contactEmail;
        courriel.textContent = config.contactEmail;
        zone.appendChild(courriel);
      }
      zone.appendChild(doc.createTextNode("."));
    }
    zone.focus();
  }

  function brancherFormulaire(formulaire, guid, construireChamps, messageOk, construireConsentement) {
    var zone = doc.getElementById(formulaire.getAttribute("data-statut"));
    var bouton = formulaire.querySelector('button[type="submit"]');
    var libelle = bouton ? bouton.textContent : "";

    formulaire.addEventListener("submit", function (evenement) {
      evenement.preventDefault();
      var piege = formulaire.querySelector(".piege input");
      if (piege && piege.value) { return; } // champ invisible rempli : envoi automatique ignoré

      if (!hubspotPret(guid)) {
        afficherStatut(zone, "erreur", "L’envoi en ligne n’est pas encore ouvert.");
        return;
      }
      if (bouton) { bouton.disabled = true; bouton.textContent = "Envoi en cours…"; }
      var donnees = new FormData(formulaire);
      envoyerHubSpot(guid, construireChamps(donnees), construireConsentement ? construireConsentement(donnees) : null)
        .then(function () {
          formulaire.hidden = true;
          afficherStatut(zone, "ok", messageOk);
        })
        .catch(function () {
          afficherStatut(zone, "erreur", "L’envoi n’a pas abouti.");
        })
        .then(function () {
          if (bouton) { bouton.disabled = false; bouton.textContent = libelle; }
        });
    });
  }

  function champ(nom, valeur) {
    return { objectTypeId: "0-1", name: nom, value: String(valeur || "").trim() };
  }

  var formulaireContact = doc.getElementById("formulaire-contact");
  if (formulaireContact) {
    var enjeuDemande = new URLSearchParams(window.location.search).get("enjeu");
    if (enjeuDemande && /^[a-z]+$/.test(enjeuDemande)) {
      var radio = formulaireContact.querySelector('input[name="enjeu"][value="' + enjeuDemande + '"]');
      if (radio) { radio.checked = true; }
    }
    // Résumé joint depuis le simulateur KREANCIA (/kreancia/simulateur.html).
    var messageDemande = new URLSearchParams(window.location.search).get("message");
    var zoneMessage = formulaireContact.querySelector('textarea[name="message"]');
    if (messageDemande && zoneMessage && !zoneMessage.value) { zoneMessage.value = messageDemande.slice(0, 2000); }
    brancherFormulaire(formulaireContact, config.hubspotContactFormGuid, function (donnees) {
      var champs = [
        champ("firstname", donnees.get("prenom")),
        champ("lastname", donnees.get("nom")),
        champ("email", donnees.get("email")),
        champ("company", donnees.get("entreprise")),
        champ(config.hubspotEnjeuProperty || "enjeu_abhynk", donnees.get("enjeu"))
      ];
      var message = String(donnees.get("message") || "").trim();
      if (message) { champs.push(champ("message", message)); }
      return champs;
    }, "Merci, votre demande est bien envoyée. Yann Hallosserie vous répond personnellement.");
  }

  var formulaireArticles = doc.getElementById("formulaire-articles");
  if (formulaireArticles) {
    var texteAccord = formulaireArticles.querySelector('input[name="accord"]');
    texteAccord = texteAccord ? texteAccord.parentNode.textContent.replace(/\s+/g, " ").trim() : "";
    brancherFormulaire(formulaireArticles, config.hubspotNewsletterFormGuid, function (donnees) {
      return [champ("email", donnees.get("email"))];
    }, "Inscription enregistrée. Le prochain article arrivera dans votre boîte de réception.", function (donnees) {
      if (!config.hubspotNewsletterSubscriptionId || donnees.get("accord") !== "oui") { return null; }
      return {
        consent: {
          consentToProcess: true,
          text: texteAccord,
          communications: [{
            value: true,
            subscriptionTypeId: Number(config.hubspotNewsletterSubscriptionId),
            text: texteAccord
          }]
        }
      };
    });
  }

  /* 4. Filtres des actualités */
  var filtres = doc.querySelectorAll("[data-filtre]");
  if (filtres.length) {
    var articles = doc.querySelectorAll("[data-theme]");
    filtres.forEach(function (bouton) {
      bouton.addEventListener("click", function () {
        var theme = bouton.getAttribute("data-filtre");
        filtres.forEach(function (autre) { autre.setAttribute("aria-pressed", String(autre === bouton)); });
        articles.forEach(function (article) {
          article.hidden = theme !== "tous" && article.getAttribute("data-theme") !== theme;
        });
      });
    });
  }

  /* Copier le lien d'un article */
  var boutonCopier = doc.querySelector("[data-copier-lien]");
  if (boutonCopier && navigator.clipboard) {
    var statutCopie = doc.querySelector("[data-copier-statut]");
    boutonCopier.addEventListener("click", function () {
      navigator.clipboard.writeText(window.location.href.split("#")[0]).then(function () {
        boutonCopier.textContent = "Lien copié";
        if (statutCopie) { statutCopie.textContent = "Lien de l’article copié."; }
      });
    });
  } else if (boutonCopier) {
    boutonCopier.parentNode.hidden = true;
  }

  /* 5. Rendez-vous et courriel public */
  doc.querySelectorAll("[data-lien-rdv]").forEach(function (lien) {
    var url = lienRendezVous(lien.getAttribute("data-lien-rdv"));
    if (url) { lien.href = url; }
  });
  afficherAgenda();
  if (config.contactEmail) {
    doc.querySelectorAll("[data-courriel]").forEach(function (element) {
      var lien = doc.createElement("a");
      lien.href = "mailto:" + config.contactEmail;
      lien.textContent = config.contactEmail;
      element.textContent = "";
      element.appendChild(lien);
    });
  }

  /* Agenda HubSpot intégré à la page Contact. Il est servi par HubSpot et peut déposer
     des cookies : il ne se charge qu'avec l'accord du visiteur pour HubSpot. Sinon, le lien
     ouvre l'agenda dans un nouvel onglet. */
  function lienRendezVous(cle) {
    var url = cle === "kreancia" ? config.meetingUrlKreancia : config.meetingUrl;
    return url && /^https:\/\//.test(url) ? url : "";
  }

  function afficherAgenda() {
    var choix = lireChoix();
    var accord = Boolean(choix && choix.hubspot);
    var aCharger = false;
    doc.querySelectorAll("[data-agenda]").forEach(function (bloc) {
      var lien = lienRendezVous(bloc.getAttribute("data-agenda"));
      var zone = bloc.querySelector(".agenda");
      var sansAccord = bloc.querySelector(".agenda__sans-accord");
      if (!zone || !lien) { return; }
      if (sansAccord) { sansAccord.hidden = accord; }
      if (!accord) { return; }
      aCharger = true;
      if (zone.querySelector(".meetings-iframe-container")) { return; }
      var conteneur = doc.createElement("div");
      conteneur.className = "meetings-iframe-container";
      conteneur.setAttribute("data-src", lien + (lien.indexOf("?") === -1 ? "?" : "&") + "embed=true");
      zone.appendChild(conteneur);
    });
    if (aCharger) {
      chargerScript("https://static.hsappstatic.net/MeetingsEmbed/ex/MeetingsEmbedCode.js", "hs-meetings-embed");
    }
  }
})();
