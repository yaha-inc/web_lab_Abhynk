/*
  Réglages du site ABHYNK, regroupés ici pour être remplis sans toucher aux pages.
  Tant qu'un identifiant est vide, la fonction correspondante reste inactive :
  - sans portail ni formulaire HubSpot, le formulaire de contact affiche le téléphone au lieu d'envoyer ;
  - sans identifiant Google Analytics, Google Analytics n'est jamais chargé.
  Rien n'est chargé avant l'accord du visiteur dans le bandeau de consentement.
*/
window.ABHYNK_CONFIG = {
  // Identifiant numérique du portail HubSpot d'ABHYNK, confirmé par Yann le 20/12/2026.
  // Attention : jamais le portail d'un client.
  hubspotPortalId: "143619199",

  // Région du portail HubSpot : "eu1" pour un compte hébergé en Europe, "na1" sinon.
  hubspotRegion: "eu1",

  // Identifiant (GUID) du formulaire HubSpot qui reçoit les demandes de contact. [À COMPLÉTER]
  // Champs attendus dans ce formulaire : firstname, lastname, email, company, message
  // et la propriété de contact indiquée dans hubspotEnjeuProperty.
  hubspotContactFormGuid: "",

  // Identifiant (GUID) du formulaire HubSpot d'inscription aux articles (champ email). [À COMPLÉTER]
  hubspotNewsletterFormGuid: "",

  // Identifiant du type d'abonnement HubSpot « Articles » (Paramètres > Marketing > E-mail >
  // Types d'abonnement). S'il est renseigné, l'accord coché sur la page Actualités est
  // transmis à HubSpot avec l'inscription. Laisser vide si le portail n'utilise pas les
  // options de consentement RGPD. [À COMPLÉTER]
  hubspotNewsletterSubscriptionId: "",

  // Nom interne de la propriété de contact HubSpot qui reçoit l'enjeu choisi
  // (valeurs : ventes, offre, ia, kreancia, autre). À créer dans HubSpot.
  hubspotEnjeuProperty: "enjeu_abhynk",

  // Lien de prise de rendez-vous HubSpot (outil « Réunions ») : agenda par défaut de Yann,
  // « Echange Visio Yann », fourni le 20/12/2026 après le passage du site chez OVH.
  // L'agenda s'affiche dans la page Contact seulement si le visiteur accepte les cookies HubSpot.
  meetingUrl: "https://meetings-eu1.hubspot.com/yhallosserie",

  // Agenda de la page KREANCIA (audit offert du poste client), fourni par Yann le 20/12/2026.
  meetingUrlKreancia: "https://meetings-eu1.hubspot.com/yhallosserie/kreancia-par-abhynkl",

  // Identifiant Google Analytics 4, de la forme G-XXXXXXXXXX. Facultatif.
  ga4MeasurementId: "",

  // Coordonnées proposées quand l'envoi du formulaire est impossible.
  contactPhone: "06 08 23 94 74",
  contactEmail: "" // [À COMPLÉTER : courriel public choisi]
};
