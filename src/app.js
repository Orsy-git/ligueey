import { api, hasAccessToken, setAccessToken } from "./api.js?v=20261215-mobile-input-v1";
const STATUS = {
  draft: "Brouillon", submitted: "Soumis", review: "En instruction",
  needs_info: "Complément requis", approved: "Validé", transmitted: "Transmis",
  rejected: "Refusé", received: "Reçue", qualification: "En qualification",
  in_progress: "En accompagnement", ready: "Dossier prêt", transferred: "Convertie",
  closed: "Clôturée"
};
const PROJECT_STATUS_ORDER = ["draft", "submitted", "review", "needs_info", "approved", "transmitted", "rejected"];
const SUPPORT_STATUS_ORDER = ["received", "qualification", "in_progress", "ready", "transferred", "closed", "rejected"];
const ACCOMPANYMENT = { creation: "Création d'entreprise", strategy: "Accompagnement stratégique", both: "Création + stratégie", job_search: "Recherche d'emploi" };
const EMPLOYMENT_SECTORS = [
  "Administration / gestion", "Agriculture / agroalimentaire", "Artisanat",
  "Bâtiment et travaux publics", "Commerce / vente", "Éducation / formation",
  "Finance / assurance", "Hôtellerie / restauration", "Industrie",
  "Numérique / télécommunications", "Santé / social", "Transport / logistique",
  "Autre"
];
const JOB_SEARCH_NEEDS = [
  "Créer ou améliorer mon CV", "Rédiger une lettre de motivation",
  "Trouver des offres d'emploi", "Préparer un entretien",
  "Identifier une formation", "Définir mon projet professionnel", "Autre"
];
const STRATEGY_NEEDS = [
  "Business plan", "Recherche de financement", "Commercial et marketing",
  "Gestion administrative et comptable", "Numérique", "Ressources humaines"
];
const CREATION_NEEDS = [
  "Formalités de création", "Choix du statut juridique",
  "Étude de marché", "Business plan", "Recherche de financement"
];
const APPLICANT_SEX_OPTIONS = ["Femme", "Homme", "Préfère ne pas répondre"];
const PROFESSIONAL_SITUATION_OPTIONS = ["Entrepreneur / indépendant", "Salarié", "Étudiant", "Sans emploi", "Autre"];
const BUSINESS_SECTORS = [
  "Agriculture et élevage", "Agroalimentaire et transformation", "Artisanat",
  "Bâtiment et travaux publics", "Commerce et distribution", "Culture et communication",
  "Éducation et formation", "Énergie et environnement", "Finance et assurance",
  "Industrie et production", "Numérique et télécommunications", "Pêche et aquaculture",
  "Santé et bien-être", "Services aux entreprises", "Transport et logistique",
  "Tourisme, hôtellerie et restauration"
];
const PROJECT_DOCUMENT_CATEGORIES = [
  { value: "identity", label: "Pièce d'identité (CNI)", description: "Recto et verso, si possible dans un seul fichier.", required: true },
  { value: "business_plan", label: "Business plan", description: "Plan d'affaires ou étude de projet.", required: true },
  { value: "rccm", label: "RCCM", description: "Registre du commerce et du crédit mobilier.", required: true },
  { value: "ninea", label: "NINEA", description: "Document d'immatriculation fiscale.", required: true },
  { value: "company_statutes", label: "Statuts de l'entreprise", description: "Statuts signés ou document de constitution.", required: true },
  { value: "financial_statements", label: "Documents financiers", description: "Bilans, compte de résultat ou relevés utiles.", required: true },
  { value: "quotes", label: "Devis et factures pro forma", description: "Justificatifs des dépenses ou équipements demandés.", required: false },
  { value: "other", label: "Autres documents de la société", description: "Tout document complémentaire utile à l'étude.", required: false }
];
const REQUIRED_PROJECT_DOCUMENT_CATEGORIES = PROJECT_DOCUMENT_CATEGORIES.filter((category) => category.required);
const SUPPORT_DETAIL_LABELS = {
  business_stage: "Avancement du projet",
  company_formalized: "Entreprise déjà créée",
  creation_support_needs: "Besoins pour la création",
  strategy_needs: "Besoins stratégiques",
  job_title: "Métier recherché",
  employment_sectors: "Secteurs d'emploi recherchés",
  employment_sector_other: "Autre secteur d'emploi",
  job_city: "Ville souhaitée",
  experience_level: "Expérience",
  has_cv: "Dispose d'un CV",
  job_support_needs: "Aide à la recherche d'emploi",
  job_support_other: "Autre besoin pour l'emploi"
};
const SUPPORT_DETAIL_VALUE_LABELS = {
  business_stage: {
    idea: "J'ai une idée",
    preparation: "Je prépare le lancement",
    existing: "Mon entreprise existe déjà"
  },
  experience_level: {
    beginner: "Débutant(e)",
    junior: "Moins de 2 ans",
    intermediate: "2 à 5 ans",
    experienced: "Plus de 5 ans",
    no_experience: "Sans expérience"
  }
};
const ICON_PATHS = {
  home: '<path d="m3 10 9-7 9 7"/><path d="M5 9v11h14V9"/><path d="M9 20v-6h6v6"/>',
  folder: '<path d="M3 6h7l2 2h9v10H3z"/><path d="M3 11h18"/>',
  support: '<path d="M4 13v-2a8 8 0 0 1 16 0v2"/><path d="M4 12H3a2 2 0 0 0-2 2v2a2 2 0 0 0 2 2h2v-6z"/><path d="M20 12h1a2 2 0 0 1 2 2v2a2 2 0 0 1-2 2h-2v-6z"/><path d="M18 19c-.8 1.3-2.2 2-4 2"/>',
  message: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>',
  user: '<circle cx="12" cy="8" r="3.5"/><path d="M5 21v-2a7 7 0 0 1 14 0v2z"/>',
  users: '<circle cx="9" cy="8" r="3"/><path d="M3 20v-1a6 6 0 0 1 12 0v1z"/><path d="M16 5.5a3 3 0 0 1 0 5.8M18 15a5 5 0 0 1 3 4v1"/>',
  admin: '<path d="M12 3 20 6v5c0 5-3.4 8.5-8 10-4.6-1.5-8-5-8-10V6z"/><path d="m9 12 2 2 4-4"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  trend: '<path d="m4 16 6-6 4 4 6-7"/><path d="M14 7h6v6"/>',
  check: '<path d="m5 12 4 4L19 6"/>',
  location: '<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
  search: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
  document: '<path d="M6 3h8l5 5v13H6z"/><path d="M14 3v6h5M9 13h7M9 17h7"/>',
  alert: '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>'
};
function iconSvg(name) {
  if (!Object.hasOwn(ICON_PATHS, name)) throw new Error(`Icône inconnue : ${name}`);
  return `<svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true">${ICON_PATHS[name]}</svg>`;
}
const NAV_APPLICANT = [
  ["dashboard", "home", "Vue d'ensemble"], ["projects", "folder", "Mes dossiers"],
  ["support", "support", "Accompagnement"], ["messages", "message", "Messages"], ["profile", "user", "Mon profil"]
];
const NAV_CANDIDATE = [
  ["dashboard", "home", "Mon espace emploi"], ["profile", "user", "Mon profil"]
];
const NAV_RECRUITER = [
  ["dashboard", "home", "Mon espace recrutement"], ["candidates", "users", "Rechercher des candidats"]
];
const NAV_ADMIN = [
  ["dashboard", "home", "Vue d'ensemble"], ["projects", "folder", "Dossiers financement"],
  ["support", "support", "Accompagnements"], ["users", "users", "Clients inscrits"], ["recruiters", "users", "Recruteurs"],
  ["admin_accounts", "admin", "Comptes administrateurs"]
];
const PERMISSION_LABELS = {
  finance: "Instruction des dossiers de financement",
  support: "Accompagnement des porteurs",
  users: "Gestion des comptes demandeurs"
};
const state = {
  user: null, profile: null, isAdmin: false, isSuperAdmin: false, adminPermissions: [],
  page: "dashboard", authMode: "login", signupStep: 0, projects: [], supports: [],
  locationOptions: null, locationOptionsPromise: null, locationLoadError: null
};
let draftSaveTimer = null;
let draftSaveQueue = Promise.resolve();
const $ = (selector, root = document) => root.querySelector(selector);
const esc = (value = "") => String(value).replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
const formatMoney = (amount) => new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 0 }).format(Number(amount) || 0) + " FCFA";
const formatDate = (date) => date ? new Intl.DateTimeFormat("fr-FR", { day: "2-digit", month: "short", year: "numeric" }).format(new Date(date)) : "-";

function toast(message, error = false) {
  const item = document.createElement("div");
  item.className = `toast${error ? " error" : ""}`;
  item.textContent = message;
  $("#toast-region").append(item);
  setTimeout(() => item.remove(), 3600);
}

function showAuthError(message) {
  const error = $("#auth-error");
  error.textContent = message;
  error.classList.remove("hidden");
}

function bindPasswordToggles(root = document) {
  root.querySelectorAll("[data-toggle-password]").forEach((button) => {
    if (button.dataset.bound) return;
    button.dataset.bound = "true";
    button.addEventListener("click", () => {
      const input = button.closest(".password-input-wrap").querySelector("input");
      const isVisible = input.type === "text";
      input.type = isVisible ? "password" : "text";
      button.setAttribute("aria-label", isVisible ? "Afficher le mot de passe" : "Masquer le mot de passe");
      button.setAttribute("aria-pressed", String(!isVisible));
      input.focus({ preventScroll: true });
      button.innerHTML = isVisible
        ? `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"></path><circle cx="12" cy="12" r="3"></circle></svg>`
        : `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m3 3 18 18M10.6 10.6a2 2 0 0 0 2.8 2.8"></path><path d="M9.9 5.2A10.8 10.8 0 0 1 12 5c6.4 0 10 7 10 7a16 16 0 0 1-3.1 3.8M6.2 6.2C3.5 8 2 12 2 12s3.6 7 10 7a10 10 0 0 0 4.1-.9"></path></svg>`;
    });
  });
}

function resetPasswordToggles(root = document) {
  root.querySelectorAll(".password-input-wrap").forEach((wrapper) => {
    const input = $("input", wrapper);
    const button = $("[data-toggle-password]", wrapper);
    if (!input || !button) return;
    input.type = "password";
    button.setAttribute("aria-label", "Afficher le mot de passe");
    button.setAttribute("aria-pressed", "false");
    button.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"></path><circle cx="12" cy="12" r="3"></circle></svg>`;
  });
}

function updatePasswordFeedback() {
  const passwordInput = $("#signup-password");
  const confirmationInput = $("#signup-confirm-password");
  const password = passwordInput.value;
  const confirmation = confirmationInput.value;
  const strength = $("#password-strength");
  const match = $("#password-match");
  const strongEnough = password.length >= 8 && /[A-Za-z]/.test(password) && /\d/.test(password);
  const passwordsMatch = Boolean(confirmation) && confirmation === password;
  passwordInput.setCustomValidity(state.authMode === "signup" && password && !strongEnough
    ? "Le mot de passe doit contenir au moins 8 caractères, une lettre et un chiffre."
    : "");
  confirmationInput.required = state.authMode === "signup";
  confirmationInput.setCustomValidity(state.authMode === "signup" && confirmation && !passwordsMatch
    ? "Les deux mots de passe ne correspondent pas."
    : "");
  strength.classList.toggle("valid", strongEnough);
  strength.classList.toggle("invalid", Boolean(password) && !strongEnough);
  strength.textContent = strongEnough
    ? "Mot de passe suffisamment fort."
    : "Le mot de passe doit contenir au moins 8 caractères, une lettre et un chiffre.";
  match.classList.toggle("valid", passwordsMatch);
  match.classList.toggle("invalid", Boolean(confirmation) && !passwordsMatch);
  match.textContent = passwordsMatch
    ? "Les mots de passe correspondent."
    : confirmation ? "Les mots de passe ne correspondent pas." : "Confirmez votre mot de passe.";
}

function showSignupSuccess(email) {
  const form = $("#auth-form");
  const success = $("#auth-success");
  const tabs = $(".auth-tabs");
  form.classList.add("hidden");
  tabs.classList.add("hidden");
  success.classList.remove("hidden");
  $("#auth-title").textContent = "Compte créé !";
  $("#auth-subtitle").textContent = "Votre espace LIGUËËY est prêt.";
  window.setTimeout(() => {
    success.classList.add("hidden");
    form.reset();
    form.classList.remove("hidden");
    tabs.classList.remove("hidden");
    setAuthMode("login");
    $("#login-email").value = email;
    resetPasswordToggles(form);
    $("#login-password").focus();
  }, 1400);
}

function passwordInput(name, autocomplete) {
  return `<span class="password-input-wrap"><input name="${name}" type="password" minlength="8" required autocomplete="${autocomplete}"><button class="password-toggle" type="button" data-toggle-password aria-label="Afficher le mot de passe" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"></path><circle cx="12" cy="12" r="3"></circle></svg></button></span>`;
}

function forcePasswordChange() {
  const currentPasswordField = state.user.must_change_password
    ? ""
    : `<label class="field">Mot de passe actuel${passwordInput("current_password", "current-password")}</label>`;
  openDialog(`${dialogHeader("SÉCURITÉ DU COMPTE", "Choisissez votre mot de passe", "Pour protéger votre compte, remplacez le mot de passe provisoire avant de continuer.")}<form id="forced-password-form" class="application-form">${currentPasswordField}<label class="field full-width">Nouveau mot de passe${passwordInput("new_password", "new-password")}</label><label class="field full-width">Confirmer le mot de passe${passwordInput("confirm_password", "new-password")}</label><div class="form-actions"><button class="button button-primary" type="submit">Enregistrer et continuer <span>↗</span></button><button class="button button-ghost" type="button" id="forced-password-logout">Se déconnecter</button></div></form>`);
  const dialog = $("#app-dialog");
  $(".dialog-close", dialog)?.remove();
  dialog.oncancel = (event) => event.preventDefault();
  $("#forced-password-logout").addEventListener("click", async () => {
    dialog.oncancel = null;
    dialog.close();
    setAccessToken(null);
    state.user = null;
    state.profile = null;
    state.isAdmin = false;
    state.isSuperAdmin = false;
    state.adminPermissions = [];
    $("#app-view").classList.add("hidden");
    $("#auth-view").classList.remove("hidden");
  });
  $("#forced-password-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const password = String(form.get("new_password"));
    if (password !== String(form.get("confirm_password"))) return toast("Les deux mots de passe ne correspondent pas.", true);
    const submit = event.currentTarget.querySelector("[type=submit]");
    submit.disabled = true;
    try {
      await api.changePassword({
        current_password: form.get("current_password") || null,
        new_password: password
      });
      dialog.close();
      dialog.oncancel = null;
      toast("Mot de passe modifié.");
      await loadUser();
    } catch (error) {
      toast(error.message, true);
    } finally {
      submit.disabled = false;
    }
  });
}

function setAuthMode(mode) {
  state.authMode = mode;
  resetPasswordToggles($("#auth-form"));
  document.querySelectorAll("[data-auth-mode]").forEach((button) => button.classList.toggle("active", button.dataset.authMode === mode));
  const isSignup = mode === "signup";
  $("#login-fields").classList.toggle("hidden", isSignup);
  $("#signup-carousel").classList.toggle("hidden", !isSignup);
  $("#auth-form").querySelectorAll("#login-fields input, #login-fields button").forEach((field) => {
    field.disabled = isSignup;
  });
  $("#auth-form").querySelectorAll(".signup-step input, .signup-step select, .signup-step button").forEach((field) => {
    field.disabled = true;
  });
  if (isSignup) setSignupStep(state.signupStep);
  $("#auth-submit").classList.toggle("hidden", isSignup);
  $("#auth-title").textContent = mode === "login" ? "Bienvenue" : "Créer mon espace";
  $("#auth-subtitle").textContent = mode === "login" ? "Connectez-vous pour retrouver vos dossiers." : "Quelques informations pour démarrer votre projet.";
  $("#auth-eyebrow").textContent = mode === "login" ? "VOTRE ESPACE ENTREPRENEUR" : "REJOIGNEZ L'ESPACE LIGUËËY";
  $("#auth-error").classList.add("hidden");
  if (isSignup && state.locationLoadError) showAuthError(state.locationLoadError);
  $("#login-password").autocomplete = mode === "login" ? "current-password" : "off";
  updatePasswordFeedback();
}

function populateSignupProfileChoices() {
  const domainSelect = $("#signup-employment-domain");
  const recruiterSector = $("#signup-recruiter-sector");
  EMPLOYMENT_SECTORS.filter((sector) => sector !== "Autre").forEach((sector) => {
    domainSelect.add(new Option(sector, sector));
    recruiterSector.add(new Option(sector, sector));
  });
  recruiterSector.add(new Option("Autre", "Autre"));
  $("#signup-profile-type").addEventListener("change", () => setSignupStep(state.signupStep));
}

function setSignupStep(index) {
  state.signupStep = Math.max(0, Math.min(2, index));
  const profileType = $("#signup-profile-type").value;
  document.querySelectorAll("[data-signup-profile]").forEach((profileFields) => {
    profileFields.classList.toggle("hidden", profileFields.dataset.signupProfile !== profileType);
  });
  document.querySelectorAll(".signup-step").forEach((step) => {
    const active = Number(step.dataset.signupStep) === state.signupStep;
    step.classList.toggle("hidden", !active);
    step.setAttribute("aria-hidden", String(!active));
    step.querySelectorAll("input, select, button").forEach((field) => {
      const needsCustomCity = field.id === "signup-city-custom"
        && $("#signup-city").value !== "__other__";
      const wrongProfile = field.closest("[data-signup-profile]")
        && field.closest("[data-signup-profile]").dataset.signupProfile !== profileType;
      field.disabled = !active || state.authMode !== "signup" || needsCustomCity || wrongProfile;
    });
    step.querySelectorAll("textarea").forEach((field) => {
      const wrongProfile = field.closest("[data-signup-profile]")
        && field.closest("[data-signup-profile]").dataset.signupProfile !== profileType;
      field.disabled = !active || state.authMode !== "signup" || wrongProfile;
    });
  });
  document.querySelectorAll("[data-progress-step]").forEach((marker) => {
    const markerStep = Number(marker.dataset.progressStep);
    marker.classList.toggle("active", markerStep === state.signupStep);
    marker.classList.toggle("complete", markerStep < state.signupStep);
  });
  $("#signup-progress-label").textContent = `Étape ${state.signupStep + 1} sur 3`;
  updatePasswordFeedback();
}

function populateSignupChoices() {
  const previousCity = $("#signup-city").value === "__other__"
    ? $("#signup-city-custom").value.trim()
    : $("#signup-city").value;
  const previousNeighborhood = $("#signup-neighborhood").value;
  const yearSelect = $("#signup-birth-year");
  yearSelect.replaceChildren(new Option("Choisir une année", ""));
  for (let year = 2008; year >= 1940; year -= 1) {
    yearSelect.add(new Option(String(year), String(year)));
  }
  populateCityOptions(
    $("#signup-city"),
    $("#signup-city-custom"),
    $("#signup-neighborhood"),
    $("#signup-neighborhood-options"),
    previousCity
  );
  $("#signup-neighborhood").value = previousNeighborhood;
}

function loadLocationOptions() {
  if (state.locationOptions) return Promise.resolve(state.locationOptions);
  if (!state.locationOptionsPromise) {
    state.locationOptionsPromise = api.locations()
      .then((options) => {
        state.locationOptions = options;
        state.locationLoadError = null;
        populateSignupChoices();
        return options;
      })
      .catch((error) => {
        state.locationLoadError = `Impossible de charger les villes et quartiers : ${error.message}`;
        state.locationOptionsPromise = null;
        throw error;
      });
  }
  return state.locationOptionsPromise;
}

function populateCityOptions(select, customInput, neighborhoodInput, datalist, selectedCity = "") {
  const cities = Object.keys(state.locationOptions?.cities || {});
  select.replaceChildren(new Option("Choisir une ville", ""));
  cities.forEach((city) => select.add(new Option(city, city)));
  select.add(new Option("Autre ville…", "__other__"));
  const isCustomCity = Boolean(selectedCity) && !cities.includes(selectedCity);
  select.value = isCustomCity ? "__other__" : selectedCity;
  customInput.value = isCustomCity ? selectedCity : "";
  customInput.required = isCustomCity;
  customInput.disabled = !isCustomCity;
  customInput.closest(".field").classList.toggle("hidden", !isCustomCity);
  neighborhoodInput.value = "";
  datalist.replaceChildren();
  if (!isCustomCity) {
    (state.locationOptions?.cities?.[select.value] || [])
      .forEach((neighborhood) => datalist.append(new Option(neighborhood, neighborhood)));
  }
}

function bindSignupLocationControls() {
  $("#signup-city").addEventListener("change", () => {
    const citySelect = $("#signup-city");
    const isCustomCity = citySelect.value === "__other__";
    const customInput = $("#signup-city-custom");
    customInput.required = isCustomCity;
    customInput.disabled = !isCustomCity;
    customInput.closest(".field").classList.toggle("hidden", !isCustomCity);
    $("#signup-neighborhood").value = "";
    $("#signup-neighborhood-options").replaceChildren();
    if (!isCustomCity) {
      (state.locationOptions?.cities?.[citySelect.value] || [])
        .forEach((neighborhood) => $("#signup-neighborhood-options").append(new Option(neighborhood, neighborhood)));
    }
  });
}

function validateSignupStep(stepIndex) {
  const step = $(`.signup-step[data-signup-step="${stepIndex}"]`);
  const invalidField = [...step.querySelectorAll("input, select, textarea")]
    .find((field) => !field.checkValidity());
  if (!invalidField) return true;
  invalidField.reportValidity();
  return false;
}

async function handleAuth(event) {
  event.preventDefault();
  updatePasswordFeedback();
  const isSignup = state.authMode === "signup";
  if (isSignup) {
    for (let step = 0; step < 3; step += 1) {
      setSignupStep(step);
      if (!validateSignupStep(step)) return;
    }
    setSignupStep(2);
  }
  const email = isSignup ? $("#signup-email").value.trim() : $("#login-email").value.trim();
  const password = isSignup ? $("#signup-password").value : $("#login-password").value;
  const submitButton = isSignup ? $("#signup-submit") : $("#auth-submit");
  submitButton.disabled = true;
  try {
    if (!isSignup) {
      const result = await api.login({ email, password });
      setAccessToken(result.access_token);
      await loadUser();
    } else {
      await api.signup({
        email, password,
        profile_type: $("#signup-profile-type").value,
        confirm_password: $("#signup-confirm-password").value,
        full_name: $("#signup-full-name").value.trim(),
        phone: $("#signup-phone").value.trim(),
        sex: $("#signup-sex").value || null,
        birth_year: $("#signup-birth-year").value ? Number($("#signup-birth-year").value) : null,
        city: $("#signup-city").value === "__other__"
          ? $("#signup-city-custom").value.trim()
          : $("#signup-city").value,
        neighborhood: $("#signup-neighborhood").value.trim(),
        professional_situation: $("#signup-professional-situation").value || null,
        employment_domain: $("#signup-employment-domain").value || null,
        desired_job_title: $("#signup-job-title").value.trim() || null,
        skills: $("#signup-skills").value.trim(),
        experience_level: $("#signup-experience").value,
        availability: $("#signup-availability").value,
        publish_profile: $("#signup-publish-profile").checked,
        recruiter_company: $("#signup-recruiter-company").value.trim() || null,
        recruiter_sector: $("#signup-recruiter-sector").value || null
      });
      setAccessToken(null);
      showSignupSuccess(email);
    }
  } catch (error) {
    showAuthError(error.message || "Une erreur est survenue. Réessayez.");
  } finally {
    submitButton.disabled = false;
  }
}

function canAdmin(permission) {
  return state.isSuperAdmin || state.adminPermissions.includes(permission);
}

async function loadUser() {
  const account = await api.me();
  state.user = account;
  state.profile = account;
  state.profile.company_name = account.company?.name || "";
  state.isAdmin = account.role === "admin" || account.role === "super_admin";
  state.isSuperAdmin = account.role === "super_admin";
  state.profileType = account.profile_type || "entrepreneur";
  state.adminPermissions = account.admin_permissions || [];
  $("#auth-view").classList.add("hidden");
  $("#app-view").classList.remove("hidden");
  $("#workspace-role").textContent = state.isSuperAdmin ? "SUPER-ADMIN" : state.isAdmin ? "ADMINISTRATION" : ({
    entrepreneur: "ENTREPRENEUR",
    job_seeker: "DEMANDEUR D'EMPLOI",
    recruiter: "RECRUTEUR"
  }[state.profileType] || "ENTREPRENEUR");
  $("#user-name").textContent = account.full_name || account.email;
  $("#user-email").textContent = account.email;
  $("#user-avatar").textContent = (account.full_name || account.email).charAt(0).toUpperCase();
  if (account.must_change_password) {
    forcePasswordChange();
    return;
  }
  state.page = "dashboard";
  renderNav();
  await navigate(state.page);
}

function renderNav() {
  const items = state.isSuperAdmin
    ? NAV_ADMIN
    : state.isAdmin
      ? NAV_ADMIN.filter(([id]) => id === "dashboard" ||
        (id === "projects" && canAdmin("finance")) ||
        (id === "support" && canAdmin("support")) ||
        (id === "users" && canAdmin("users")) ||
        (id === "recruiters" && canAdmin("users")))
      : state.profileType === "job_seeker"
        ? NAV_CANDIDATE
        : state.profileType === "recruiter"
          ? (state.user?.recruiter_approved ? NAV_RECRUITER : NAV_RECRUITER.filter(([id]) => id === "dashboard"))
          : NAV_APPLICANT;
  $("#main-nav").innerHTML = items.map(([id, icon, label]) =>
    `<button class="nav-item${state.page === id ? " active" : ""}" data-page="${id}"><span class="nav-icon">${iconSvg(icon)}</span><span>${label}</span></button>`
  ).join("");
  $("#main-nav").querySelectorAll("[data-page]").forEach((button) => button.addEventListener("click", () => navigate(button.dataset.page)));
}

async function navigate(page) {
  if (state.isAdmin && (
    (page === "projects" && !canAdmin("finance")) ||
    (page === "support" && !canAdmin("support")) ||
    (page === "users" && !canAdmin("users")) ||
    (page === "recruiters" && !canAdmin("users")) ||
    (page === "admin_accounts" && !state.isSuperAdmin)
  )) page = "dashboard";
  if (!state.isAdmin && state.profileType === "job_seeker" && !["dashboard", "profile"].includes(page)) page = "dashboard";
  if (!state.isAdmin && state.profileType === "recruiter"
      && !["dashboard", ...(state.user?.recruiter_approved ? ["candidates"] : [])].includes(page)) page = "dashboard";
  if (!state.isAdmin && state.profileType === "recruiter" && !state.user?.recruiter_approved && page !== "dashboard") page = "dashboard";
  state.page = page;
  renderNav();
  const labels = { dashboard: "Vue d'ensemble", projects: state.isAdmin ? "Dossiers financement" : "Mes demandes de financement", support: "Accompagnement", messages: "Messages", profile: "Mon profil", users: "Clients inscrits", recruiters: "Validation des recruteurs", candidates: "Recherche de candidats", admin_accounts: "Comptes administrateurs" };
  $("#page-label").textContent = labels[page] || "Vue d'ensemble";
  const target = $("#page-content");
  target.innerHTML = `<div class="empty-state"><strong>Chargement de votre espace…</strong></div>`;
  try {
    if (page === "dashboard") await renderDashboard(target);
    else if (page === "projects") await renderProjects(target);
    else if (page === "support") await renderSupport(target);
    else if (page === "messages") await renderMessages(target);
    else if (page === "profile" && !state.isAdmin && state.profileType === "job_seeker") await renderCandidateProfile(target);
    else if (page === "profile") await renderProfile(target);
    else if (page === "users" && state.isAdmin) await renderUsers(target);
    else if (page === "recruiters" && state.isAdmin && canAdmin("users")) await renderRecruiters(target);
    else if (page === "candidates" && !state.isAdmin && state.profileType === "recruiter") await renderCandidateSearch(target);
    else if (page === "admin_accounts" && state.isSuperAdmin) await renderAdminAccounts(target);
    animateContent();
  } catch (error) {
    console.error(error);
    target.innerHTML = `<div class="panel empty-state"><div class="empty-icon">${iconSvg("alert")}</div><strong>Impossible de charger cette page</strong><p>${esc(error.message)}</p><button class="button button-secondary button-small" id="retry-page">Réessayer</button></div>`;
    $("#retry-page").addEventListener("click", () => navigate(page));
  }
}

function animateContent() {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches || !window.gsap) return;
  if (window.ScrollTrigger) gsap.registerPlugin(ScrollTrigger);
  gsap.from("#page-content > *", { y: 12, opacity: 0, duration: .38, stagger: .07, ease: "power2.out", clearProps: "all" });
  if (window.ScrollTrigger) {
    ScrollTrigger.getAll().forEach((trigger) => trigger.kill());
    gsap.utils.toArray(".panel, .stat-card").forEach((element) => {
      gsap.from(element, { scrollTrigger: { trigger: element, start: "top 92%" }, y: 10, opacity: .5, duration: .35, clearProps: "all" });
    });
  }
}

async function fetchProjects() {
  state.projects = await api.projects();
  return state.projects;
}

async function fetchSupports() {
  state.supports = await api.supports();
  return state.supports;
}

function pageHeader(kicker, title, description, action = "") {
  return `<div class="page-heading"><div><span class="eyebrow">${esc(kicker)}</span><h1>${esc(title)}</h1><p>${esc(description)}</p></div>${action ? `<div class="heading-actions">${action}</div>` : ""}</div>`;
}

function statsCards(items) {
  return `<div class="stats-grid">${items.map(([label, value, foot, icon]) => `<article class="stat-card"><div class="stat-top"><span>${esc(label)}</span><span class="stat-icon">${iconSvg(icon)}</span></div><div class="stat-value">${esc(String(value))}</div><div class="stat-foot">${esc(foot)}</div></article>`).join("")}</div>`;
}

function statusPill(status) {
  return `<span class="status-pill" data-status="${esc(status)}">${esc(STATUS[status] || status)}</span>`;
}

function statusSelector(currentStatus, availableStatuses = [], statusOrder = [], selectorId) {
  const statuses = availableStatuses.length ? availableStatuses : [currentStatus];
  const orderedStatuses = [
    ...statusOrder.filter((status) => statuses.includes(status)),
    ...statuses.filter((status) => !statusOrder.includes(status))
  ];
  const nextStatuses = orderedStatuses.filter((status) => status !== currentStatus);
  const hint = nextStatuses.length
    ? `Statut actuel : ${STATUS[currentStatus] || currentStatus}. Étapes possibles ensuite : ${nextStatuses.map((status) => STATUS[status] || status).join(" · ")}.`
    : `Statut actuel : ${STATUS[currentStatus] || currentStatus}. Aucune étape suivante : ce statut est final.`;
  return `<select class="control" id="${selectorId}">${orderedStatuses.map((status) =>
    `<option value="${esc(status)}"${status === currentStatus ? " selected" : ""}>${esc(STATUS[status] || status)}</option>`
  ).join("")}</select><small class="status-hint">${esc(hint)}</small>`;
}

function projectsTable(projects, admin = false, limit = 0) {
  const rows = limit ? projects.slice(0, limit) : projects;
  if (!rows.length) return `<div class="empty-state"><div class="empty-icon">${iconSvg("folder")}</div><strong>Aucune demande de financement pour le moment</strong><p>Commencez ici pour déposer votre demande de financement.</p>${admin ? "" : `<button class="button button-secondary button-small" data-action="new-project">Nouvelle demande de financement</button>`}</div>`;
  return `<div class="table-wrap"><table class="data-table"><thead><tr><th>PROJET</th>${admin ? "<th>PORTEUR</th>" : ""}<th>MONTANT</th><th>STATUT</th><th>MODIFIÉ</th><th></th></tr></thead><tbody>${rows.map((project) => `<tr><td><div class="table-primary">${esc(project.title)}</div><div class="table-secondary">${esc(project.sector || "Secteur non précisé")}</div></td>${admin ? `<td>${esc(project.profiles?.full_name || project.companies?.name || "Porteur")}</td>` : ""}<td>${formatMoney(project.amount_requested)}</td><td>${statusPill(project.status)}</td><td>${formatDate(project.updated_at)}</td><td><button class="detail-button" data-project-id="${esc(project.id)}">Détails ↗</button></td></tr>`).join("")}</tbody></table></div>`;
}

function supportSummary(supports) {
  const active = supports.find((item) => !["closed", "rejected", "transferred"].includes(item.status));
  const supportIcon = `<span class="support-promo-icon" aria-hidden="true">${iconSvg("support")}</span>`;
  const content = active
    ? `<div class="support-active-card"><div class="support-active-top">${supportIcon}<div><span class="support-eyebrow">VOTRE DEMANDE EN COURS</span><strong>${esc(ACCOMPANYMENT[active.support_type] || "Accompagnement")}</strong><small>${esc(STATUS[active.status] || active.status)} · ${formatDate(active.updated_at)}</small></div></div><p>${esc(active.project_description || "Votre demande est suivie par l'équipe LIGUËËY.")}</p><button class="button support-cta" data-page-link="support">Suivre mon accompagnement <span>↗</span></button></div>`
    : `<div class="support-promo">${supportIcon}<span class="support-eyebrow">UN COUP DE POUCE POUR VOTRE PROJET</span><h3>On avance ensemble ?</h3><p>Création d'entreprise, stratégie ou recherche d'emploi : notre équipe vous aide à passer à la prochaine étape.</p><button class="button support-cta" data-action="new-support">Découvrir l'accompagnement <span>↗</span></button><small>Un premier échange pour faire le point sur vos besoins.</small></div>`;
  return `<article class="panel support-panel"><div class="panel-header"><h2 class="panel-title">Votre accompagnement</h2><span class="stat-icon">${iconSvg("support")}</span></div>${content}</article>`;
}

async function renderDashboard(target) {
  if (!state.isAdmin && state.profileType === "job_seeker") {
    const profile = await api.candidateProfile();
    target.innerHTML = `${pageHeader("ESPACE CANDIDAT", `Bonjour ${state.profile?.full_name?.split(" ")[0] || "et bienvenue"}`, "Valorisez vos compétences et préparez votre prochaine opportunité.")}<section class="welcome-banner"><div class="welcome-copy"><span class="eyebrow">${profile.published ? "PROFIL PUBLIÉ" : "VOTRE PROFIL EST PRIVÉ"}</span><h2>${profile.published ? "Votre profil peut être découvert." : "Faites-vous repérer par les recruteurs."}</h2><p>${profile.published ? "Les recruteurs vérifiés peuvent consulter votre profil." : "Publiez-le quand vous êtes prêt. Vous gardez le contrôle de sa visibilité."}</p></div><button class="button" data-page-link="profile">Compléter mon profil <span>↗</span></button></section>${statsCards([["Domaine", profile.employment_domain, "Domaine recherché", "search"], ["Poste recherché", profile.desired_job_title, "Votre prochaine opportunité", "trend"], ["CV", profile.has_cv ? "Ajouté" : "À ajouter", "PDF privé jusqu'à publication", "document"], ["Visibilité", profile.published ? "Publié" : "Privé", profile.published ? "Visible par les recruteurs vérifiés" : "Vous seul voyez ce profil", "user"]])}<article class="panel"><div class="panel-header"><h2 class="panel-title">Votre profil professionnel</h2><button class="subtle-link" data-page-link="profile">Modifier mon profil ↗</button></div><p><strong>${esc(profile.desired_job_title)}</strong> · ${esc(profile.employment_domain)}</p><p class="helper-text">${esc(profile.skills || "Ajoutez vos compétences dans Mon profil pour mieux valoriser votre candidature.")}</p></article>`;
    bindPageActions(target);
    return;
  }
  if (!state.isAdmin && state.profileType === "recruiter") {
    const pending = !state.user?.recruiter_approved;
    target.innerHTML = pending
      ? `${pageHeader("ESPACE RECRUTEUR", "Validation en cours", "Votre demande d'accès est bien enregistrée.")}<article class="panel approval-card"><span class="approval-icon">${iconSvg("clock")}</span><h2>Nous vérifions votre compte</h2><p>L'équipe LIGUËËY validera les informations de votre organisation avant d'ouvrir la recherche de candidats. Vous pourrez ensuite filtrer les profils publiés par domaine et ville.</p><span class="status-pill" data-status="review">En attente de validation</span></article>`
      : `${pageHeader("ESPACE RECRUTEUR", `Bienvenue ${state.profile?.full_name?.split(" ")[0] || ""}`, "Trouvez des profils qui correspondent à vos besoins de recrutement.")}<section class="welcome-banner"><div class="welcome-copy"><span class="eyebrow">RECRUTEMENT</span><h2>Le bon talent, au bon endroit.</h2><p>Parcourez les profils que les candidats ont choisi de partager.</p></div><button class="button" data-page-link="candidates">Rechercher des candidats <span>↗</span></button></section><article class="panel"><h2 class="panel-title">Des profils publiés, un accès vérifié</h2><p class="helper-text">La recherche affiche uniquement les personnes ayant explicitement publié leur profil. Les CV restent protégés et accessibles aux recruteurs validés.</p></article>`;
    bindPageActions(target);
    return;
  }
  const [projects, supports] = state.isAdmin
    ? await Promise.all([
        canAdmin("finance") ? fetchProjects() : Promise.resolve([]),
        canAdmin("support") ? fetchSupports() : Promise.resolve([])
      ])
    : await Promise.all([fetchProjects(), fetchSupports()]);
  const openProjects = projects.filter((p) => !["approved", "transmitted", "rejected"].includes(p.status)).length;
  const inProgress = supports.filter((s) => !["closed", "transferred", "rejected"].includes(s.status)).length;
  if (state.isAdmin) {
    const stats = [];
    const panels = [];
    const analyticsPanels = [];
    let dashboardHeader = null;
    let registeredUsers = [];
    let adminAccounts = [];
    let analytics = null;
    if (canAdmin("users")) registeredUsers = await api.users();
    if (state.isSuperAdmin) {
      [adminAccounts, analytics] = await Promise.all([api.adminAccounts(), api.adminAnalytics()]);
    }
    if (canAdmin("finance")) {
      const total = projects.reduce((sum, project) => sum + Number(project.amount_requested || 0), 0);
      stats.push(["Dossiers reçus", projects.length, "Depuis l'ouverture de la plateforme", "folder"]);
      stats.push(["À instruire", projects.filter((p) => ["submitted", "review", "needs_info"].includes(p.status)).length, "Dossiers en cours de traitement", "clock"]);
      stats.push(["Montant sollicité", formatMoney(total), "Cumul des demandes reçues", "trend"]);
      panels.push(`<article class="panel"><div class="panel-header"><h2 class="panel-title">Derniers dossiers reçus</h2><button class="subtle-link" data-page-link="projects">Tous les dossiers ↗</button></div>${projectsTable(projects, true, 6)}</article>`);
    }
    if (canAdmin("support")) {
      stats.push(["Accompagnements", supports.length, `${inProgress} en cours`, "support"]);
      panels.push(`<article class="panel"><div class="panel-header"><h2 class="panel-title">Demandes d'accompagnement</h2><button class="subtle-link" data-page-link="support">Tout voir ↗</button></div>${supportCards(supports.slice(0, 4), true)}</article>`);
    }
    if (canAdmin("users")) {
      stats.push(["Clients inscrits", registeredUsers.length, "Comptes demandeurs créés", "users"]);
      stats.push(["Clients actifs", registeredUsers.filter((user) => user.is_active).length, "Accès actuellement actifs", "check"]);
      if (state.isSuperAdmin) {
        const recentUsers = registeredUsers.slice(0, 5);
        panels.push(`<article class="panel"><div class="panel-header"><h2 class="panel-title">Derniers clients inscrits</h2><button class="subtle-link" data-page-link="users">Tous les clients ↗</button></div><div class="table-wrap"><table class="data-table"><thead><tr><th>CLIENT</th><th>ENTREPRISE</th><th>INSCRIPTION</th></tr></thead><tbody>${recentUsers.length ? recentUsers.map((user) => `<tr><td><div class="table-primary">${esc(user.full_name || "Sans nom")}</div><div class="table-secondary">${esc(user.email)}</div></td><td>${esc(user.companies?.[0]?.name || "Non formalisée")}</td><td>${formatDate(user.created_at)}</td></tr>`).join("") : `<tr><td colspan="3">Aucun client inscrit.</td></tr>`}</tbody></table></div></article>`);
      }
    }
    if (state.isSuperAdmin) {
      const exportButton = `<button class="button button-secondary" data-action="export-analytics">Télécharger les statistiques Excel <span>↓</span></button>`;
      dashboardHeader = pageHeader(
        "ESPACE SUPER-ADMIN",
        "Vue d'ensemble",
        "Suivez l'activité de la plateforme et les indicateurs correspondant à vos rôles.",
        exportButton
      );
      stats.push(["Administrateurs actifs", adminAccounts.filter((account) => account.is_active).length, `${adminAccounts.length} compte${adminAccounts.length === 1 ? "" : "s"} au total`, "admin"]);
      if (analytics) {
        stats.push(["Localisation renseignée", analytics.location_profiles, "Profils avec ville et quartier", "location"]);
        analyticsPanels.push(analyticsChart("Répartition par sexe", "Réponses déclarées lors de l'inscription.", analytics.sexes));
        analyticsPanels.push(analyticsChart("Tranches d'âge estimées", "Estimation basée sur l'année de naissance renseignée.", analytics.age_groups));
        analyticsPanels.push(analyticsChart("Répartition par région", "Effectifs par région de résidence déclarée.", analytics.regions));
        analyticsPanels.push(analyticsChart("Villes", "Principales villes déclarées.", analytics.cities.slice(0, 8)));
        analyticsPanels.push(analyticsChart("Quartiers", "Quartiers les plus déclarés.", analytics.neighborhoods.slice(0, 8)));
        analyticsPanels.push(analyticsChart("Situation professionnelle", "Répartition des profils inscrits.", analytics.professional_situations));
        analyticsPanels.push(analyticsChart(
          "Inscriptions sur 12 mois",
          "Évolution mensuelle du nombre de comptes créés.",
          analytics.registrations_by_month.map((item) => ({
            label: new Intl.DateTimeFormat("fr-FR", { month: "short", year: "2-digit" })
              .format(new Date(`${item.month}-01T00:00:00`)),
            count: item.count
          }))
        ));
      }
    }
    if (analyticsPanels.length) {
      panels.push(`<section class="analytics-grid" aria-label="Indicateurs démographiques et géographiques">${analyticsPanels.join("")}</section>`);
    }
    target.innerHTML = `${dashboardHeader || pageHeader("ESPACE ADMINISTRATEUR", "Vue d'ensemble", "Suivez l'activité de la plateforme et les indicateurs correspondant à vos rôles.")}${statsCards(stats)}${panels.length ? `<div class="content-grid">${panels.join("")}</div>` : `<article class="panel empty-state"><strong>Choisissez une section dans le menu.</strong><p>Votre compte n'a pas encore de rôle métier attribué.</p></article>`}`;
  } else {
    const total = projects.reduce((sum, project) => sum + Number(project.amount_requested || 0), 0);
    target.innerHTML = `${pageHeader("VOTRE ESPACE ENTREPRENEUR", "Bonjour " + (state.profile?.full_name?.split(" ")[0] || "et bienvenue"), "Chaque étape vous rapproche de la concrétisation de votre projet.")}<section class="welcome-banner"><div class="welcome-copy"><span class="eyebrow">VOTRE PROCHAINE ÉTAPE</span><h2>Une idée en tête ? Construisons-la ensemble.</h2><p>Déposez votre demande de financement ou faites-vous accompagner par notre équipe.</p></div><button class="button" data-action="new-project">Démarrer une demande de financement <span>↗</span></button></section>${statsCards([["Mes dossiers", projects.length, `${openProjects} en cours`, "folder"], ["Montant sollicité", formatMoney(total), "Toutes vos demandes de financement", "trend"], ["Accompagnements", supports.length, `${inProgress} en cours`, "support"], ["Profil", state.profile?.company_name || "À compléter", "Informations entreprise", "user"]])}<div class="content-grid"><article class="panel"><div class="panel-header"><h2 class="panel-title">Mes demandes de financement récentes</h2><button class="subtle-link" data-page-link="projects">Voir toutes mes demandes ↗</button></div>${projectsTable(projects, false, 5)}</article>${supportSummary(supports)}</div>`;
  }
  bindPageActions(target);
}

function analyticsChart(title, description, items) {
  const maximum = Math.max(1, ...items.map((item) => item.count));
  const content = items.length
    ? `<div class="analytics-chart" role="list">${items.map((item) => {
      const percent = Math.round((item.count / maximum) * 100);
      return `<div class="analytics-row" role="listitem" aria-label="${esc(item.label)} : ${item.count}"><span class="analytics-label">${esc(item.label)}</span><span class="analytics-track" role="progressbar" aria-label="${esc(item.label)}" aria-valuemin="0" aria-valuemax="${maximum}" aria-valuenow="${item.count}"><span class="analytics-fill" style="width:${percent}%"></span></span><strong class="analytics-count">${item.count}</strong></div>`;
    }).join("")}</div>`
    : `<div class="empty-state"><p>Aucune donnée disponible pour le moment.</p></div>`;
  return `<article class="panel analytics-panel"><div class="panel-header"><div><h2 class="panel-title">${esc(title)}</h2><p class="analytics-description">${esc(description)}</p></div></div>${content}</article>`;
}

function supportCards(supports, admin = false) {
  if (!supports.length) return `<div class="empty-state"><div class="empty-icon">${iconSvg("support")}</div><strong>Aucune demande d'accompagnement</strong><p>Les nouvelles demandes apparaîtront ici.</p></div>`;
  return `<div>${supports.map((item) => `<div class="request-card"><div><strong>${esc(ACCOMPANYMENT[item.support_type] || "Accompagnement")}</strong><p>${admin ? `${esc(item.profiles?.full_name || "Porteur")} · ` : ""}${formatDate(item.created_at)}</p></div><div class="inline-actions">${statusPill(item.status)}<button class="detail-button" data-support-id="${esc(item.id)}">Détails ↗</button></div></div>`).join("")}</div>`;
}

async function renderProjects(target) {
  const projects = await fetchProjects();
  const action = state.isAdmin
    ? `<button class="button button-secondary" data-action="export-projects">Exporter les dossiers <span>↗</span></button>`
    : `<button class="button button-primary" data-action="new-project">Nouvelle demande de financement <span>↗</span></button>`;
  target.innerHTML = `${pageHeader(state.isAdmin ? "INSTRUCTION" : "VOTRE ACTIVITÉ", state.isAdmin ? "Dossiers de financement" : "Mes demandes de financement", state.isAdmin ? "Consultez et instruisez les demandes reçues." : "Retrouvez vos brouillons et suivez l'avancement de vos demandes de financement.", action)}<div class="toolbar"><div class="toolbar-controls"><input class="control search-control" id="project-search" placeholder="Rechercher un projet…" aria-label="Rechercher un projet"><select class="control filter-select" id="project-filter"><option value="">Tous les statuts</option>${["draft","submitted","review","needs_info","approved","transmitted","rejected"].map((s) => `<option value="${s}">${STATUS[s]}</option>`).join("")}</select></div><span class="helper-text">${projects.length} demande${projects.length > 1 ? "s" : ""}</span></div><article class="panel" id="projects-panel">${projectsTable(projects, state.isAdmin)}</article>`;
  const update = () => {
    const search = $("#project-search").value.toLowerCase();
    const status = $("#project-filter").value;
    const filtered = projects.filter((project) => (!status || project.status === status) && `${project.title} ${project.sector || ""} ${project.companies?.name || ""}`.toLowerCase().includes(search));
    $("#projects-panel").innerHTML = projectsTable(filtered, state.isAdmin);
    bindPageActions($("#projects-panel"));
  };
  $("#project-search").addEventListener("input", update);
  $("#project-filter").addEventListener("change", update);
  bindPageActions(target);
}

async function renderSupport(target) {
  const supports = await fetchSupports();
  const action = state.isAdmin ? "" : `<button class="button button-primary" data-action="new-support">Nouvelle demande <span>↗</span></button>`;
  target.innerHTML = `${pageHeader(state.isAdmin ? "SUIVI DES PORTEURS" : "UN PROJET, UN ACCOMPAGNEMENT", state.isAdmin ? "Accompagnements" : "Mes accompagnements", state.isAdmin ? "Qualifiez les besoins et accompagnez les porteurs." : "Préparez votre projet avec l'appui de l'équipe LIGUËËY.", action)}${!state.isAdmin ? `<section class="welcome-banner"><div class="welcome-copy"><span class="eyebrow">VOUS N'AVEZ PAS TOUS LES DOCUMENTS ?</span><h2>Ce n'est pas un frein pour commencer.</h2><p>Création d'entreprise, business plan ou prévisionnel : faisons le point ensemble.</p></div><button class="button" data-action="new-support">Parler à un conseiller <span>↗</span></button></section>` : ""}<div class="toolbar"><div class="toolbar-controls"><select class="control filter-select" id="support-filter"><option value="">Tous les statuts</option>${["received","qualification","in_progress","ready","transferred","closed","rejected"].map((s) => `<option value="${s}">${STATUS[s]}</option>`).join("")}</select></div><span class="helper-text">${supports.length} demande${supports.length > 1 ? "s" : ""}</span></div><article class="panel" id="support-panel">${supportCards(supports, state.isAdmin)}</article>`;
  $("#support-filter").addEventListener("change", (event) => {
    const filtered = supports.filter((item) => !event.target.value || item.status === event.target.value);
    $("#support-panel").innerHTML = supportCards(filtered, state.isAdmin);
    bindPageActions($("#support-panel"));
  });
  bindPageActions(target);
}

async function renderMessages(target) {
  const messages = await api.messages();
  target.innerHTML = `${pageHeader("ÉCHANGES", "Messages", "Les échanges avec l'équipe LIGUËËY concernant vos demandes.")}<article class="panel">${messages?.length ? `<div class="message-list">${messages.map((message) => `<div class="message-item"><strong>${esc(message.subject || (message.project_id ? "Dossier de financement" : "Échange avec LIGUËËY"))}</strong><p>${esc(message.body)}</p><small>${esc(message.sender_name || "")} · ${formatDate(message.created_at)}</small></div>`).join("")}</div>` : `<div class="empty-state"><div class="empty-icon">${iconSvg("message")}</div><strong>Pas encore de message</strong><p>Les demandes de compléments et les réponses de l'équipe apparaîtront ici.</p></div>`}</article>`;
}

async function renderProfile(target) {
  if (!state.locationOptions) await loadLocationOptions();
  const profile = await api.profile();
  const company = state.isAdmin ? null : await api.company();
  const personalDetails = state.isAdmin ? "" : `<h2 class="form-section-title">Informations complémentaires</h2><label class="field">Sexe<select name="sex">${selectOptions(APPLICANT_SEX_OPTIONS, profile.sex, "Non renseigné")}</select></label><label class="field">Année de naissance<select name="birth_year"><option value="">Non renseignée</option>${Array.from({ length: 69 }, (_, index) => 2008 - index).map((year) => `<option value="${year}"${Number(profile.birth_year) === year ? " selected" : ""}>${year}</option>`).join("")}</select></label><label class="field">Ville<select name="city_choice" id="profile-city"></select></label><label class="field hidden" id="profile-city-custom-field">Précisez la ville<input name="city_custom" id="profile-city-custom" maxlength="120"></label><label class="field full-width">Quartier<input name="neighborhood" id="profile-neighborhood" list="profile-neighborhood-options" maxlength="120" value="${esc(profile.neighborhood || "")}"><datalist id="profile-neighborhood-options"></datalist><small class="helper-text">Les suggestions dépendent de la ville ; vous pouvez saisir un autre quartier.</small></label><label class="field">Situation professionnelle<select name="professional_situation">${selectOptions(PROFESSIONAL_SITUATION_OPTIONS, profile.professional_situation, "Non renseignée")}</select></label>`;
  target.innerHTML = `${pageHeader("VOS INFORMATIONS", "Mon profil", "Maintenez vos coordonnées et les informations de votre entreprise à jour.")}<article class="panel"><form id="profile-form" class="application-form"><h2 class="form-section-title">Informations personnelles</h2><label class="field">Nom complet<input name="full_name" required value="${esc(profile.full_name || "")}"></label><label class="field">Téléphone<input name="phone" type="tel" value="${esc(profile.phone || "")}"></label><label class="field">E-mail<input value="${esc(state.user.email)}" disabled></label>${personalDetails}${state.isAdmin ? "" : `<h2 class="form-section-title">Entreprise (si déjà formalisée)</h2><label class="field">Raison sociale<input name="company_name" value="${esc(company?.name || "")}"></label><label class="field">NINEA<input name="ninea" value="${esc(company?.ninea || "")}"></label><label class="field">RCCM<input name="rccm" value="${esc(company?.rccm || "")}"></label>${sectorField(company?.sector || "")}<label class="field full-width">Adresse<input name="address" value="${esc(company?.address || "")}"></label>`}<div class="form-actions"><button class="button button-primary" type="submit">Enregistrer les modifications <span>↗</span></button></div></form></article>`;
  bindSectorFields(target);
  if (!state.isAdmin) {
    const citySelect = $("#profile-city");
    const cityCustom = $("#profile-city-custom");
    const neighborhood = $("#profile-neighborhood");
    const suggestions = $("#profile-neighborhood-options");
    const setProfileCity = (selectedCity) => populateCityOptions(citySelect, cityCustom, neighborhood, suggestions, selectedCity);
    setProfileCity(profile.city || "");
    neighborhood.value = profile.neighborhood || "";
    citySelect.addEventListener("change", () => {
      const isCustomCity = citySelect.value === "__other__";
      cityCustom.disabled = !isCustomCity;
      cityCustom.closest(".field").classList.toggle("hidden", !isCustomCity);
      neighborhood.value = "";
      suggestions.replaceChildren();
      if (!isCustomCity) {
        (state.locationOptions?.cities?.[citySelect.value] || [])
          .forEach((item) => suggestions.append(new Option(item, item)));
      }
    });
  }
  $("#profile-form").addEventListener("submit", saveProfile);
}

async function renderCandidateProfile(target) {
  const profile = await api.candidateProfile();
  target.innerHTML = `${pageHeader("ESPACE CANDIDAT", "Mon profil professionnel", "Gérez les informations que vous souhaitez partager avec les recruteurs.")}<article class="panel"><form id="candidate-profile-form" class="application-form"><h2 class="form-section-title">Votre recherche</h2><label class="field">Domaine<select name="employment_domain" required>${EMPLOYMENT_SECTORS.filter((sector) => sector !== "Autre").map((sector) => `<option value="${esc(sector)}"${profile.employment_domain === sector ? " selected" : ""}>${esc(sector)}</option>`).join("")}</select></label><label class="field">Poste recherché<input name="desired_job_title" required maxlength="150" value="${esc(profile.desired_job_title)}"></label><label class="field full-width">Compétences principales<textarea name="skills" maxlength="3000" placeholder="Ex. Excel, accueil, gestion de stock">${esc(profile.skills || "")}</textarea></label><label class="field">Expérience<select name="experience_level">${[["no_experience","Sans expérience"],["beginner","Débutant(e)"],["junior","Moins de 2 ans"],["intermediate","2 à 5 ans"],["experienced","Plus de 5 ans"]].map(([value,label]) => `<option value="${value}"${profile.experience_level === value ? " selected" : ""}>${label}</option>`).join("")}</select></label><label class="field">Disponibilité<select name="availability">${[["immediate","Immédiate"],["one_month","Sous un mois"],["flexible","À convenir"]].map(([value,label]) => `<option value="${value}"${profile.availability === value ? " selected" : ""}>${label}</option>`).join("")}</select></label><label class="role-option full-width"><input name="published" type="checkbox"${profile.published ? " checked" : ""}><span><strong>Publier mon profil et mon CV auprès des recruteurs vérifiés</strong><small>Vous pouvez retirer votre accord à tout moment. Votre CV reste privé tant que cette option n'est pas activée.</small></span></label><div class="form-actions"><button class="button button-primary" type="submit">Enregistrer mon profil <span>↗</span></button></div></form></article><article class="panel cv-panel"><div class="panel-header"><h2 class="panel-title">Mon CV</h2><span class="status-pill">${profile.has_cv ? "CV ajouté" : "Facultatif"}</span></div><p class="helper-text">${profile.has_cv ? `Fichier actuel : ${esc(profile.cv_name || "CV PDF")}` : "Ajoutez votre CV au format PDF (10 Mo maximum). Il ne sera partagé que si vous publiez votre profil."}</p>${profile.has_cv ? `<button class="button button-secondary button-small" data-candidate-cv="${esc(state.user.id)}">Télécharger mon CV <span>↓</span></button>` : ""}<form id="candidate-cv-form" class="application-form"><label class="field full-width">Choisir un fichier PDF<input name="cv" type="file" accept="application/pdf,.pdf" required></label><div class="form-actions"><button class="button button-secondary" type="submit">${profile.has_cv ? "Remplacer mon CV" : "Ajouter mon CV"} <span>↗</span></button></div></form></article>`;
  $("#candidate-profile-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    try {
      await api.updateCandidateProfile({
        employment_domain: String(form.get("employment_domain")),
        desired_job_title: String(form.get("desired_job_title")).trim(),
        skills: String(form.get("skills")).trim(),
        experience_level: String(form.get("experience_level")),
        availability: String(form.get("availability")),
        published: form.has("published")
      });
      toast("Votre profil professionnel a été enregistré.");
      await renderCandidateProfile(target);
    } catch (error) {
      toast(error.message, true);
    }
  });
  $("#candidate-cv-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const file = new FormData(event.currentTarget).get("cv");
    if (!(file instanceof File) || !file.size) return toast("Choisissez un fichier PDF.", true);
    try {
      await api.uploadCandidateCv(file);
      toast("Votre CV a été enregistré de manière privée.");
      await renderCandidateProfile(target);
    } catch (error) {
      toast(error.message, true);
    }
  });
  bindCandidateCvLinks(target);
}

function candidateCards(candidates) {
  if (!candidates.length) return `<div class="empty-state"><div class="empty-icon">${iconSvg("search")}</div><strong>Aucun profil correspondant</strong><p>Essayez un autre domaine ou une autre ville.</p></div>`;
  return `<div class="candidate-grid">${candidates.map((candidate) => `<article class="candidate-card"><div class="candidate-card-top"><span class="candidate-avatar">${esc((candidate.full_name || "C").slice(0,1).toUpperCase())}</span><span class="status-pill" data-status="approved">${esc(candidate.availability === "immediate" ? "Disponible immédiatement" : candidate.availability === "one_month" ? "Disponible sous un mois" : "Disponibilité à convenir")}</span></div><h3>${esc(candidate.full_name)}</h3><p class="candidate-job">${esc(candidate.desired_job_title)}</p><p class="helper-text">${esc(candidate.employment_domain)} · ${esc(candidate.city || "Ville non précisée")}</p><p class="candidate-skills">${esc(candidate.skills || "Compétences non précisées")}</p><div class="candidate-card-footer"><span>${esc(({no_experience:"Sans expérience",beginner:"Débutant(e)",junior:"Moins de 2 ans",intermediate:"2 à 5 ans",experienced:"Plus de 5 ans"})[candidate.experience_level] || candidate.experience_level)}</span>${candidate.has_cv ? `<button class="detail-button" data-candidate-cv="${esc(candidate.user_id)}">Voir le CV ↓</button>` : `<span class="helper-text">Pas de CV partagé</span>`}</div></article>`).join("")}</div>`;
}

async function renderCandidateSearch(target) {
  target.innerHTML = `${pageHeader("TALENTS LIGUËËY", "Rechercher des candidats", "Filtrez les profils publiés selon le domaine et la ville.")}<article class="panel"><form id="candidate-search-form" class="candidate-search-form"><label class="field">Domaine<select class="control" name="domain"><option value="">Tous les domaines</option>${EMPLOYMENT_SECTORS.filter((sector) => sector !== "Autre").map((sector) => `<option>${esc(sector)}</option>`).join("")}</select></label><label class="field">Ville<input class="control" name="city" maxlength="120" placeholder="Ex. Dakar"></label><button class="button button-primary" type="submit">Rechercher ${iconSvg("search")}</button></form></article><section id="candidate-results" aria-live="polite"></section>`;
  const search = async (filters = {}) => {
    const results = $("#candidate-results");
    results.innerHTML = `<article class="panel empty-state"><strong>Recherche des profils…</strong></article>`;
    try {
      const candidates = await api.searchCandidates(filters);
      results.innerHTML = `<article class="panel"><div class="panel-header"><h2 class="panel-title">Profils publiés</h2><span class="helper-text">${candidates.length} résultat${candidates.length === 1 ? "" : "s"}</span></div>${candidateCards(candidates)}</article>`;
      bindCandidateCvLinks(results);
    } catch (error) {
      results.innerHTML = `<article class="panel empty-state"><strong>Impossible de charger les profils</strong><p>${esc(error.message)}</p></article>`;
    }
  };
  $("#candidate-search-form").addEventListener("submit", (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    search({ domain: String(form.get("domain")), city: String(form.get("city")).trim() });
  });
  await search();
}

function bindCandidateCvLinks(root) {
  root.querySelectorAll("[data-candidate-cv]").forEach((button) => button.addEventListener("click", async () => {
    try {
      const blob = await api.downloadCandidateCv(button.dataset.candidateCv);
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "cv-candidat.pdf";
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 30_000);
    } catch (error) {
      toast(error.message, true);
    }
  }));
}

function selectOptions(options, selectedValue, placeholder) {
  return `<option value="">${esc(placeholder)}</option>${options.map((option) => `<option value="${esc(option)}"${option === selectedValue ? " selected" : ""}>${esc(option)}</option>`).join("")}`;
}

function sectorField(currentValue = "") {
  const isKnownSector = BUSINESS_SECTORS.includes(currentValue);
  const selectedSector = currentValue && !isKnownSector ? "__other__" : currentValue;
  const otherValue = selectedSector === "__other__" ? currentValue : "";
  return `<label class="field">Secteur d'activité<select name="sector_choice" data-sector-select><option value="">Choisir un secteur</option>${BUSINESS_SECTORS.map((sector) => `<option value="${esc(sector)}"${selectedSector === sector ? " selected" : ""}>${esc(sector)}</option>`).join("")}<option value="__other__"${selectedSector === "__other__" ? " selected" : ""}>Autre</option></select></label><label class="field hidden" data-sector-other-field>Précisez votre secteur<input name="sector_other" data-sector-other maxlength="150" value="${esc(otherValue)}" placeholder="Saisissez votre secteur"></label>`;
}

function supportCheckboxGroup(name, label, options) {
  const choices = options.map((option) => `<label class="role-option"><input type="checkbox" name="${esc(name)}" value="${esc(option)}"><span><strong>${esc(option)}</strong></span></label>`).join("");
  const otherField = options.includes("Autre")
    ? `<label class="field hidden" data-support-other-field="${esc(name)}">Précisez<input name="${esc(name)}_other" data-support-other-input="${esc(name)}" maxlength="150"></label>`
    : "";
  return `<fieldset class="field full-width role-fieldset support-checkbox-group" data-checkbox-group="${esc(name)}"><legend>${esc(label)} <small>Choisissez une ou plusieurs réponses.</small></legend>${choices}</fieldset>${otherField}`;
}

function supportTypeFields(type, project = null) {
  if (type === "job_search") {
    return `<h3 class="form-section-title full-width">Votre recherche d'emploi</h3><label class="field full-width">Métier ou poste recherché<input name="job_title" required maxlength="200" placeholder="Ex. Assistante comptable, développeur web…"></label>${supportCheckboxGroup("employment_sectors", "Secteurs qui vous intéressent", EMPLOYMENT_SECTORS)}<label class="field">Ville souhaitée<input name="job_city" maxlength="120" placeholder="Ex. Dakar"></label><label class="field">Votre expérience<select name="experience_level" required><option value="">Sélectionnez</option><option value="beginner">Débutant(e)</option><option value="junior">Moins de 2 ans</option><option value="intermediate">2 à 5 ans</option><option value="experienced">Plus de 5 ans</option><option value="no_experience">Sans expérience</option></select></label><fieldset class="field full-width role-fieldset cv-availability"><legend>Avez-vous déjà un CV ?</legend><label class="role-option"><input type="radio" name="has_cv" value="yes" required><span><strong>Oui</strong></span></label><label class="role-option"><input type="radio" name="has_cv" value="no" required><span><strong>Non, j'ai besoin d'aide pour en créer un</strong></span></label></fieldset><label class="field full-width hidden" data-cv-upload-field>Joindre votre CV (facultatif)<input type="file" name="job_cv" accept=".pdf,.png,.jpg,.jpeg,.webp"><small class="helper-text">Vous pourrez aussi le transmettre plus tard.</small></label>${supportCheckboxGroup("job_support_needs", "Quel type d'aide souhaitez-vous ?", JOB_SEARCH_NEEDS)}`;
  }

  const hasCreation = type === "creation" || type === "both";
  const hasStrategy = type === "strategy" || type === "both";
  return `${sectorField(project?.sector || "")}${hasCreation ? `<h3 class="form-section-title full-width">Création d'entreprise</h3><label class="field">Avancement du projet<select name="business_stage" required><option value="">Sélectionnez</option><option value="idea">J'ai une idée</option><option value="preparation">Je prépare le lancement</option><option value="existing">Mon entreprise existe déjà</option></select></label><fieldset class="field role-fieldset"><legend>Votre entreprise est-elle déjà formalisée ?</legend><label class="role-option"><input type="radio" name="company_formalized" value="yes" required><span><strong>Oui</strong></span></label><label class="role-option"><input type="radio" name="company_formalized" value="no" required><span><strong>Non</strong></span></label></fieldset>${supportCheckboxGroup("creation_support_needs", "Sur quels sujets souhaitez-vous être accompagné(e) ?", CREATION_NEEDS)}` : ""}${hasStrategy ? `<h3 class="form-section-title full-width">Accompagnement stratégique</h3>${supportCheckboxGroup("strategy_needs", "Quels sont vos besoins prioritaires ?", STRATEGY_NEEDS)}` : ""}`;
}

function bindSectorFields(root = document) {
  root.querySelectorAll("[data-sector-select]").forEach((select) => {
    const field = select.closest("form").querySelector("[data-sector-other-field]");
    const input = field.querySelector("[data-sector-other]");
    const update = () => {
      const otherSelected = select.value === "__other__";
      field.classList.toggle("hidden", !otherSelected);
      input.disabled = !otherSelected;
      input.required = otherSelected;
    };
    select.addEventListener("change", update);
    update();
  });
}

function bindSupportConditionalFields(root) {
  bindSectorFields(root);
  root.querySelectorAll("[data-checkbox-group]").forEach((group) => {
    const inputs = [...group.querySelectorAll('input[type="checkbox"]')];
    const updateValidity = () => {
      const hasSelection = inputs.some((input) => input.checked);
      inputs[0].required = false;
      inputs[0].setCustomValidity(hasSelection ? "" : "Choisissez au moins une réponse.");
    };
    inputs.forEach((input) => input.addEventListener("change", () => {
      updateValidity();
      const otherField = root.querySelector(`[data-support-other-field="${CSS.escape(group.dataset.checkboxGroup)}"]`);
      if (otherField) {
        const otherSelected = inputs.some((item) => item.checked && item.value === "Autre");
        otherField.classList.toggle("hidden", !otherSelected);
        const otherInput = otherField.querySelector("input");
        otherInput.disabled = !otherSelected;
        otherInput.required = otherSelected;
      }
    }));
    updateValidity();
  });
  root.querySelectorAll('input[name="has_cv"]').forEach((input) => input.addEventListener("change", () => {
    const uploadField = root.querySelector("[data-cv-upload-field]");
    const hasCv = root.querySelector('input[name="has_cv"]:checked')?.value === "yes";
    uploadField.classList.toggle("hidden", !hasCv);
    uploadField.querySelector("input").disabled = !hasCv;
  }));
}

function selectedSector(form) {
  const choice = String(form.get("sector_choice") || "");
  if (choice === "__other__") return String(form.get("sector_other") || "").trim() || null;
  return choice || null;
}

function projectDocumentFields(existingDocuments = []) {
  return PROJECT_DOCUMENT_CATEGORIES.map(({ value, label, description, required }) => {
    const uploaded = existingDocuments.filter((document) => document.category === value);
    const uploadedText = uploaded.length
      ? `<small class="helper-text">Déjà transmis : ${uploaded.map((document) => esc(document.name)).join(", ")}</small>`
      : "";
    return `<label class="field full-width">${esc(label)} <span class="document-requirement${required ? " required" : ""}">${required ? "Requis pour le dépôt" : "Facultatif"}</span><input type="file" name="documents_${value}" accept=".pdf,.png,.jpg,.jpeg,.webp" multiple><small class="helper-text">${esc(description)} · PDF ou image, 10 Mo maximum par fichier.</small>${uploadedText}</label>`;
  }).join("");
}

function projectDocumentsMarkup(documents = []) {
  if (!documents.length) return `<p class="helper-text">Aucune pièce jointe pour le moment.</p>`;
  const categories = new Map(PROJECT_DOCUMENT_CATEGORIES.map(({ value, label }) => [value, label]));
  const groups = new Map();
  for (const document of documents) {
    const category = categories.get(document.category) || "Pièces non classées";
    if (!groups.has(category)) groups.set(category, []);
    groups.get(category).push(document);
  }
  return [...groups].map(([category, items]) =>
    `<section class="document-category"><h4>${esc(category)}</h4>${items.map((document) => `<button class="document-link" data-document-path="${esc(document.storage_path)}"><strong>${iconSvg("document")} ${esc(document.name)}</strong><span>Télécharger ↗</span></button>`).join("")}</section>`
  ).join("");
}

async function saveProfile(event) {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  const profileData = {
    full_name: String(form.get("full_name")).trim(),
    phone: String(form.get("phone")).trim(),
    sex: String(form.get("sex") || "") || null,
    birth_year: String(form.get("birth_year") || "") ? Number(form.get("birth_year")) : null,
    city: String(form.get("city_choice") || "") === "__other__"
      ? String(form.get("city_custom") || "").trim() || null
      : String(form.get("city_choice") || "") || null,
    neighborhood: String(form.get("neighborhood") || "").trim() || null,
    professional_situation: String(form.get("professional_situation") || "") || null
  };
  let profile;
  try {
    profile = await api.updateProfile(profileData);
  } catch (error) {
    return toast(error.message, true);
  }
  state.profile = profile;
  $("#user-name").textContent = profile.full_name;
  if (!state.isAdmin) {
    const name = String(form.get("company_name")).trim();
    const companyData = { name: name || null, ninea: String(form.get("ninea")).trim() || null, rccm: String(form.get("rccm")).trim() || null, sector: selectedSector(form), address: String(form.get("address")).trim() || null };
    try {
      await api.saveCompany(companyData);
    } catch (error) {
      return toast(error.message, true);
    }
  }
  toast("Profil mis à jour.");
}

async function renderUsers(target) {
  const users = await api.users();
  const profileLabels = { entrepreneur: "Entrepreneur", job_seeker: "Demandeur d'emploi", recruiter: "Recruteur" };
  target.innerHTML = `${pageHeader("COMMUNAUTÉ LIGUËËY", "Clients inscrits", "Consultez les profils entrepreneurs, candidats et recruteurs.")}<article class="panel"><div class="table-wrap"><table class="data-table"><thead><tr><th>CLIENT</th><th>PROFIL</th><th>ENTREPRISE</th><th>SECTEUR</th><th>INSCRIPTION</th></tr></thead><tbody>${users?.length ? users.map((user) => `<tr><td><div class="table-primary">${esc(user.full_name || "Sans nom")}</div><div class="table-secondary">${esc(user.phone || "Téléphone non renseigné")}</div></td><td>${esc(profileLabels[user.profile_type] || "Entrepreneur")}</td><td>${esc(user.companies?.[0]?.name || "-")}</td><td>${esc(user.companies?.[0]?.sector || "-")}</td><td>${formatDate(user.created_at)}</td></tr>`).join("") : `<tr><td colspan="5">Aucun compte client inscrit.</td></tr>`}</tbody></table></div></article>`;
}

async function renderRecruiters(target) {
  const recruiters = await api.recruiters();
  target.innerHTML = `${pageHeader("CONTRÔLE DES ACCÈS", "Validation des recruteurs", "Vérifiez les organisations avant d'ouvrir l'accès à la recherche de candidats.")}<article class="panel"><div class="table-wrap"><table class="data-table"><thead><tr><th>CONTACT</th><th>ORGANISATION</th><th>SECTEUR</th><th>ÉTAT</th><th>INSCRIPTION</th><th></th></tr></thead><tbody>${recruiters.length ? recruiters.map((recruiter) => `<tr><td><div class="table-primary">${esc(recruiter.full_name)}</div><div class="table-secondary">${esc(recruiter.email)} · ${esc(recruiter.phone || "Téléphone non renseigné")}</div></td><td>${esc(recruiter.company_name)}</td><td>${esc(recruiter.sector)}</td><td>${recruiter.approved ? `<span class="status-pill" data-status="approved">Validé</span>` : `<span class="status-pill" data-status="review">À valider</span>`}</td><td>${formatDate(recruiter.created_at)}</td><td><button class="button button-small ${recruiter.approved ? "button-secondary" : "button-primary"}" data-recruiter-approval="${esc(recruiter.id)}" data-approved="${!recruiter.approved}">${recruiter.approved ? "Révoquer" : "Valider"}</button></td></tr>`).join("") : `<tr><td colspan="6">Aucune demande recruteur.</td></tr>`}</tbody></table></div></article>`;
  target.querySelectorAll("[data-recruiter-approval]").forEach((button) => button.addEventListener("click", async () => {
    button.disabled = true;
    try {
      await api.reviewRecruiter(button.dataset.recruiterApproval, button.dataset.approved === "true");
      toast(button.dataset.approved === "true" ? "Compte recruteur validé." : "Accès recruteur révoqué.");
      await renderRecruiters(target);
    } catch (error) {
      button.disabled = false;
      toast(error.message, true);
    }
  }));
}

async function renderAdminAccounts(target) {
  const accounts = await api.adminAccounts();
  target.innerHTML = `${pageHeader("GESTION DES ACCÈS", "Comptes administrateurs", "Créez des comptes à droits limités et gérez leurs accès.")}<div class="content-grid"><article class="panel"><div class="panel-header"><h2 class="panel-title">Créer un compte admin</h2></div><form id="admin-account-form" class="application-form"><label class="field full-width">Nom complet<input name="full_name" required maxlength="200"></label><label class="field full-width">Adresse e-mail<input name="email" type="email" required></label><label class="field full-width">Téléphone<input name="phone" type="tel"></label><fieldset class="field full-width role-fieldset"><legend>Rôles à attribuer <small>Choisissez un ou plusieurs accès.</small></legend>${Object.entries(PERMISSION_LABELS).map(([key, label]) => `<label class="role-option"><input type="checkbox" name="admin_permissions" value="${key}"><span><strong>${esc(label)}</strong><small>${roleDescription(key)}</small></span></label>`).join("")}</fieldset><p class="helper-text full-width">Un mot de passe provisoire sera généré automatiquement. Il ne sera affiché qu'une seule fois et devra être changé à la première connexion.</p><div class="form-actions"><button class="button button-primary" type="submit">Créer le compte admin <span>↗</span></button></div></form></article><article class="panel"><div class="panel-header"><h2 class="panel-title">Rôles disponibles</h2></div><div class="message-list">${Object.entries(PERMISSION_LABELS).map(([key, label]) => `<div class="message-item"><strong>${esc(label)}</strong><p>${esc(roleDescription(key))}</p></div>`).join("")}<div class="message-item"><strong>Super-admin</strong><p>Tous les droits et gestion des comptes administrateurs. Ce rôle est réservé au compte d'amorçage.</p></div></div></article></div><article class="panel admin-account-list"><div class="panel-header"><h2 class="panel-title">Administrateurs créés</h2><span class="helper-text">${accounts.length} compte${accounts.length === 1 ? "" : "s"}</span></div><div class="table-wrap"><table class="data-table"><thead><tr><th>ADMINISTRATEUR</th><th>RÔLES</th><th>ÉTAT</th><th>INSCRIPTION</th><th></th></tr></thead><tbody>${accounts.length ? accounts.map((account) => `<tr><td><div class="table-primary">${esc(account.full_name)}</div><div class="table-secondary">${esc(account.email)}</div></td><td>${account.admin_permissions.map((role) => `<span class="status-pill">${esc(PERMISSION_LABELS[role] || role)}</span>`).join(" ")}</td><td>${account.is_active ? `<span class="status-pill" data-status="approved">Actif</span>` : `<span class="status-pill" data-status="rejected">Désactivé</span>`}</td><td>${formatDate(account.created_at)}</td><td><button class="detail-button" data-edit-admin="${esc(account.id)}">Gérer ↗</button></td></tr>`).join("") : `<tr><td colspan="5">Aucun admin métier créé.</td></tr>`}</tbody></table></div></article>`;
  $("#admin-account-form").addEventListener("submit", createAdminAccount);
  target.querySelectorAll("[data-edit-admin]").forEach((button) => button.addEventListener("click", () => {
    const account = accounts.find((item) => item.id === button.dataset.editAdmin);
    if (account) editAdminAccount(account);
  }));
}

function roleDescription(role) {
  return {
    finance: "Consulter et instruire les dossiers, noter, demander des compléments et exporter les dossiers validés.",
    support: "Consulter et traiter les demandes d'accompagnement, échanger avec les porteurs et les convertir en dossiers.",
    users: "Consulter la liste des comptes demandeurs inscrits."
  }[role] || "";
}

async function createAdminAccount(event) {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  const permissions = form.getAll("admin_permissions");
  if (!permissions.length) return toast("Attribuez au moins un rôle à ce compte.", true);
  const submit = event.currentTarget.querySelector("[type=submit]");
  submit.disabled = true;
  try {
    const result = await api.createAdminAccount({
      email: String(form.get("email")).trim(),
      full_name: String(form.get("full_name")).trim(),
      phone: String(form.get("phone")).trim() || null,
      admin_permissions: permissions
    });
    openDialog(`${dialogHeader("COMPTE CRÉÉ", "Communiquez ces accès", "Le mot de passe provisoire ne sera plus disponible après fermeture de cette fenêtre.")}<div class="detail-grid"><div class="detail-item"><small>ADMINISTRATEUR</small><strong>${esc(result.user.full_name)} · ${esc(result.user.email)}</strong></div><div class="detail-item"><small>RÔLES</small><strong>${result.user.admin_permissions.map((role) => esc(PERMISSION_LABELS[role] || role)).join(", ")}</strong></div><div class="detail-item"><small>MOT DE PASSE PROVISOIRE</small><strong id="temporary-password">${esc(result.temporary_password)}</strong></div></div><div class="form-actions"><button class="button button-secondary" type="button" id="copy-admin-password">Copier le mot de passe</button><button class="button button-primary" type="button" data-dialog-close>Terminé <span>↗</span></button></div>`);
    $("#copy-admin-password").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(result.temporary_password);
        toast("Mot de passe copié.");
      } catch {
        toast("Copie impossible sur ce navigateur. Sélectionnez le mot de passe pour le copier.", true);
      }
    });
    $("[data-dialog-close]").addEventListener("click", () => $("#app-dialog").close());
    await renderAdminAccounts($("#page-content"));
  } catch (error) {
    toast(error.message, true);
  } finally {
    submit.disabled = false;
  }
}

function editAdminAccount(account) {
  openDialog(`${dialogHeader("GESTION DES ACCÈS", account.full_name, account.email)}<form id="edit-admin-form" class="application-form"><fieldset class="field full-width role-fieldset"><legend>Rôles métier <small>Vous pouvez cumuler plusieurs accès.</small></legend>${Object.entries(PERMISSION_LABELS).map(([key, label]) => `<label class="role-option"><input type="checkbox" name="admin_permissions" value="${key}"${account.admin_permissions.includes(key) ? " checked" : ""}><span><strong>${esc(label)}</strong><small>${roleDescription(key)}</small></span></label>`).join("")}</fieldset><label class="field full-width role-option"><input type="checkbox" name="is_active"${account.is_active ? " checked" : ""}><span><strong>Compte actif</strong><small>Décochez pour suspendre immédiatement cet accès.</small></span></label><div class="form-actions"><button class="button button-primary" type="submit">Enregistrer les droits <span>↗</span></button></div></form>`);
  $("#edit-admin-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const permissions = form.getAll("admin_permissions");
    if (!permissions.length) return toast("Un admin doit conserver au moins un rôle.", true);
    try {
      await api.updateAdminAccount(account.id, { admin_permissions: permissions, is_active: form.has("is_active") });
      $("#app-dialog").close();
      toast("Droits du compte mis à jour.");
      await navigate("admin_accounts");
    } catch (error) {
      toast(error.message, true);
    }
  });
}

function openDialog(content) {
  const contentHost = $("#dialog-content");
  contentHost.innerHTML = `<div class="dialog-body">${content}</div>`;
  bindPasswordToggles(contentHost);
  const dialog = $("#app-dialog");
  dialog.showModal();
  dialog.addEventListener("close", () => {
    if (!dialog.open) contentHost.replaceChildren();
  }, { once: true });
  $(".dialog-close", dialog).addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (event) => { if (event.target === dialog) dialog.close(); }, { once: true });
}

function dialogHeader(kicker, title, description) {
  return `<div class="dialog-header"><div><span class="eyebrow">${esc(kicker)}</span><h2>${esc(title)}</h2><p>${esc(description)}</p></div><button class="dialog-close" aria-label="Fermer">×</button></div>`;
}

function projectForm(project = null) {
  const value = (key) => esc(project?.[key] ?? "");
  const needOptions = ["equipment","working_capital","both","other"].map((need) => `<option value="${need}"${project?.funding_need === need ? " selected" : ""}>${{equipment:"Équipement",working_capital:"Fonds de roulement",both:"Les deux",other:"Autre"}[need]}</option>`).join("");
  openDialog(`${dialogHeader("DEMANDE DE FINANCEMENT", project ? "Reprendre ma demande de financement" : "Nouvelle demande de financement", "Enregistrez un brouillon et complétez votre demande de financement à votre rythme.")}<form id="project-form" class="application-form dialog-scroll" data-project-id="${esc(project?.id || "")}"><h3 class="form-section-title">Présentation du projet</h3><label class="field full-width">Titre du projet<input name="title" required value="${value("title")}" placeholder="Ex. Développement de mon atelier de transformation"></label>${sectorField(project?.sector || "")}<label class="field">Montant sollicité (FCFA)<input name="amount_requested" type="number" min="0" step="1000" required value="${value("amount_requested")}" placeholder="0"></label><label class="field full-width">Résumé du projet<textarea name="summary" required placeholder="Présentez votre projet en quelques lignes…">${value("summary")}</textarea></label><label class="field full-width">Objectifs<textarea name="objectives" placeholder="Quels résultats souhaitez-vous atteindre ?">${value("objectives")}</textarea></label><h3 class="form-section-title">Votre besoin financier</h3><label class="field">Apport personnel (FCFA)<input name="equity_amount" type="number" min="0" step="1000" value="${value("equity_amount") || 0}"></label><label class="field">Besoin principal<select name="funding_need">${needOptions}</select></label><h3 class="form-section-title">Pièces justificatives</h3><p class="helper-text full-width">La CNI, le business plan, le RCCM, le NINEA, les statuts et les documents financiers sont requis pour le dépôt. Les devis et autres documents sont facultatifs.</p>${projectDocumentFields(project?.project_documents || [])}<label class="role-option full-width no-documents-option"><input type="checkbox" name="no_required_documents" data-no-documents><span><strong>Je n'ai pas encore les documents requis</strong><small>Un accompagnement peut vous aider à les réunir pour finaliser le dépôt.</small></span></label><section class="missing-documents-notice full-width hidden" data-no-documents-help aria-live="polite"><strong>Vous pouvez demander un accompagnement pour préparer les pièces requises.</strong><p>Votre dossier de financement sera sauvegardé en brouillon et transmis à l'accompagnateur avec les documents manquants à réunir.</p><div class="form-actions"><button class="button button-primary" type="button" data-request-document-help>Demander un accompagnement</button></div></section><div class="form-actions"><button class="button button-ghost" type="button" data-dialog-close>Annuler</button><button class="button button-secondary" type="button" data-save-draft>Enregistrer le brouillon</button><button class="button button-primary" type="submit">Soumettre ma demande <span>↗</span></button></div><section class="missing-documents-notice full-width hidden" data-missing-documents aria-live="polite"></section><small class="helper-text full-width" id="draft-save-status">Les modifications sont sauvegardées automatiquement.</small></form>`);
  const projectFormElement = $("#project-form");
  bindSectorFields(projectFormElement);
  projectFormElement.addEventListener("click", (event) => {
    const closeButton = event.target.closest("[data-dialog-close]");
    if (closeButton) $("#app-dialog").close();
    if (event.target.closest("[data-request-document-help]")) {
      requestDocumentHelp(projectFormElement);
    }
  });
  projectFormElement.addEventListener("change", (event) => {
    if (event.target.matches("[data-no-documents]")) {
      $("[data-no-documents-help]", projectFormElement).classList.toggle("hidden", !event.target.checked);
    }
  });
  projectFormElement.addEventListener("submit", (event) => saveProject(event, "submitted"));
  const scheduleDraftSave = () => {
    clearTimeout(draftSaveTimer);
    draftSaveTimer = setTimeout(() => {
      draftSaveQueue = draftSaveQueue.then(() => autosaveProjectDraft(projectFormElement)).catch((error) => {
        const status = $("#draft-save-status");
        if (status && $("#project-form") === projectFormElement) status.textContent = `Sauvegarde automatique impossible : ${error.message}`;
      });
    }, 900);
  };
  projectFormElement.addEventListener("input", scheduleDraftSave);
  projectFormElement.addEventListener("change", scheduleDraftSave);
  $("[data-save-draft]").addEventListener("click", () => saveProject(new Event("submit", { cancelable: true }), "draft"));
}

function showMissingDocumentsNotice(formElement, project, missingCategories) {
  const notice = $("[data-missing-documents]", formElement);
  const missingLabels = missingCategories.map((category) => category.label);
  notice.innerHTML = `<strong>Votre dossier est enregistré en brouillon.</strong><p>Pour terminer le dépôt, ajoutez les pièces requises suivantes :</p><ul>${missingLabels.map((label) => `<li>${esc(label)}</li>`).join("")}</ul><p>Vous pouvez demander un accompagnement pour être aidé à les réunir.</p><div class="form-actions"><button class="button button-primary" type="button" data-request-accompaniment>Demander un accompagnement</button><button class="button button-ghost" type="button" data-dialog-close>Compléter plus tard</button></div>`;
  notice.classList.remove("hidden");
  notice.querySelector("[data-request-accompaniment]").addEventListener("click", () => {
    $("#app-dialog").close();
    setTimeout(() => supportForm(project, missingCategories), 0);
  });
  notice.querySelector("[data-dialog-close]").addEventListener("click", () => $("#app-dialog").close());
}

async function requestDocumentHelp(formElement) {
  const title = String(new FormData(formElement).get("title") || "").trim();
  if (!title) {
    toast("Donnez d'abord un titre à votre projet pour sauvegarder le brouillon.", true);
    $('input[name="title"]', formElement).focus();
    return;
  }
  const sectorChoice = String(new FormData(formElement).get("sector_choice") || "");
  const sectorOther = String(new FormData(formElement).get("sector_other") || "").trim();
  if (sectorChoice === "__other__" && !sectorOther) {
    toast("Précisez votre secteur d'activité pour continuer.", true);
    $("[data-sector-other]", formElement).focus();
    return;
  }
  clearTimeout(draftSaveTimer);
  await draftSaveQueue;
  let project;
  try {
    await autosaveProjectDraft(formElement);
    const projectId = formElement.dataset.projectId;
    if (!projectId) throw new Error("Le brouillon n'a pas pu être sauvegardé.");
    const form = new FormData(formElement);
    for (const category of PROJECT_DOCUMENT_CATEGORIES) {
      const input = formElement.querySelector(`[name="documents_${category.value}"]`);
      const files = Array.from(form.getAll(`documents_${category.value}`)).filter((file) => file.size > 0);
      for (const file of files) {
        await api.uploadProjectDocument(projectId, file, category.value);
      }
      if (files.length) input.value = "";
    }
    project = await api.project(projectId);
  } catch (error) {
    return toast(`Impossible de préparer l'accompagnement : ${error.message}`, true);
  }
  const uploadedCategories = new Set((project.project_documents || []).map((document) => document.category));
  const missingCategories = REQUIRED_PROJECT_DOCUMENT_CATEGORIES.filter(({ value }) => !uploadedCategories.has(value));
  $("#app-dialog").close();
  setTimeout(() => supportForm(project, missingCategories), 0);
}

async function autosaveProjectDraft(formElement) {
  if ($("#project-form") !== formElement) return;
  const form = new FormData(formElement);
  const title = String(form.get("title")).trim();
  if (!title) return;
  if (form.get("sector_choice") === "__other__" && !String(form.get("sector_other") || "").trim()) return;
  const company = await api.company();
  const projectData = {
    company_id: company?.id || null,
    title, sector: selectedSector(form),
    amount_requested: Number(form.get("amount_requested")) || 0,
    summary: String(form.get("summary")).trim(), objectives: String(form.get("objectives")).trim() || null,
    equity_amount: Number(form.get("equity_amount")) || 0, funding_need: form.get("funding_need")
  };
  const id = formElement.dataset.projectId;
  const result = id
    ? await api.updateProject(id, projectData)
    : await api.createProject(projectData);
  if (!id) formElement.dataset.projectId = result.id;
  const status = $("#draft-save-status");
  if (status && $("#project-form") === formElement) status.textContent = `Brouillon enregistré automatiquement · ${new Intl.DateTimeFormat("fr-FR", { hour: "2-digit", minute: "2-digit" }).format(new Date())}`;
}

async function saveProject(event, status) {
  event.preventDefault();
  const formElement = $("#project-form");
  if (!formElement.reportValidity()) return;
  clearTimeout(draftSaveTimer);
  await draftSaveQueue;
  const form = new FormData(formElement);
  let company;
  try {
    company = await api.company();
  } catch (error) {
    return toast(error.message, true);
  }
  const project = {
    company_id: company?.id || null,
    title: String(form.get("title")).trim(), sector: selectedSector(form),
    amount_requested: Number(form.get("amount_requested")), summary: String(form.get("summary")).trim(),
    objectives: String(form.get("objectives")).trim() || null, equity_amount: Number(form.get("equity_amount")) || 0,
    funding_need: form.get("funding_need")
  };
  const existingId = formElement.dataset.projectId;
  let saved;
  try {
    saved = existingId ? await api.updateProject(existingId, project) : await api.createProject(project);
  } catch (error) {
    return toast(error.message, true);
  }
  formElement.dataset.projectId = saved.id;
  for (const category of PROJECT_DOCUMENT_CATEGORIES) {
    const files = Array.from(form.getAll(`documents_${category.value}`)).filter((file) => file.size > 0);
    for (const file of files) {
      try {
        await api.uploadProjectDocument(saved.id, file, category.value);
      } catch (error) {
        return toast(`Dossier enregistré, mais échec du téléversement de « ${category.label} » : ${error.message}`, true);
      }
    }
  }
  if (status === "submitted") {
    let projectDetails;
    try {
      projectDetails = await api.project(saved.id);
    } catch (error) {
      return toast(error.message, true);
    }
    const uploadedCategories = new Set((projectDetails.project_documents || []).map((document) => document.category));
    const missingCategories = REQUIRED_PROJECT_DOCUMENT_CATEGORIES.filter(({ value }) => !uploadedCategories.has(value));
    if (missingCategories.length) {
      showMissingDocumentsNotice(formElement, projectDetails, missingCategories);
      return;
    }
    try {
      await api.submitProject(saved.id);
    } catch (error) {
      return toast(`Dossier enregistré en brouillon, mais la soumission a échoué : ${error.message}`, true);
    }
  }
  $("#app-dialog").close();
  toast(status === "draft" ? "Brouillon enregistré." : "Votre dossier a été soumis.");
  await navigate("projects");
}

function supportForm(project = null, missingCategories = []) {
  const projectTitle = project?.title || "votre projet";
  const missingLabels = missingCategories.map(({ label }) => label);
  const availableDocuments = (project?.project_documents || [])
    .map((document) => {
      const category = PROJECT_DOCUMENT_CATEGORIES.find((item) => item.value === document.category);
      return `${category?.label || "Pièce jointe"} : ${document.name}`;
    })
    .join("\n");
  const projectDescription = project
    ? `Je souhaite un accompagnement pour compléter le dossier de financement « ${projectTitle} ».`
    : "";
  const needsText = project
    ? `Je souhaite être aidé à réunir les pièces manquantes pour finaliser ma demande de financement${missingLabels.length ? ` : ${missingLabels.join(", ")}` : ""}.`
    : "";
  const supportTypes = Object.entries(ACCOMPANYMENT)
    .map(([value, label]) => `<option value="${esc(value)}"${value === "strategy" ? " selected" : ""}>${esc(label)}</option>`)
    .join("");
  openDialog(`${dialogHeader("ACCOMPAGNEMENT LIGUËËY", "Faisons le point ensemble", project ? `Un conseiller vous aidera à compléter le dossier « ${projectTitle} ».` : "Le formulaire s'adapte au type d'accompagnement choisi.")}<form id="support-form" class="application-form dialog-scroll"><input type="hidden" name="related_project_id" value="${esc(project?.id || "")}"><h3 class="form-section-title">Votre demande</h3><label class="field full-width">Type d'accompagnement<select name="support_type">${supportTypes}</select></label><div class="full-width support-type-fields" data-support-type-fields></div><label class="field full-width">Décrivez votre projet<textarea name="project_description" required placeholder="Présentez votre projet ou votre recherche…">${esc(projectDescription)}</textarea></label><label class="field full-width">Votre situation et vos besoins<textarea name="needs" required placeholder="Expliquez ce dont vous avez besoin…">${esc(needsText)}</textarea></label><label class="field full-width">Documents déjà disponibles<textarea name="available_documents" placeholder="Ex. pièce d'identité, devis, CV…">${esc(availableDocuments)}</textarea></label>${project ? `<p class="helper-text full-width">Cette demande sera reliée à votre dossier de financement pour que le conseiller puisse suivre les pièces à réunir.</p>` : ""}<label class="field full-width"><span>Autres pièces jointes (facultatif)</span><input type="file" name="documents" accept=".pdf,.png,.jpg,.jpeg,.webp" multiple><small class="helper-text">PDF ou image, 10 Mo maximum par fichier.</small></label><div class="form-actions"><button class="button button-ghost" type="button" data-dialog-close>Annuler</button><button class="button button-primary" type="submit">Envoyer ma demande <span>↗</span></button></div></form>`);
  const supportFormElement = $("#support-form");
  const typeSelect = supportFormElement.querySelector('[name="support_type"]');
  const fieldsContainer = $("[data-support-type-fields]", supportFormElement);
  const renderTypeFields = (restoreData = null) => {
    fieldsContainer.innerHTML = supportTypeFields(typeSelect.value, project);
    bindSupportConditionalFields(fieldsContainer);
    if (restoreData) {
      for (const control of fieldsContainer.querySelectorAll("input, select, textarea")) {
        if (control.type === "file") continue;
        const values = restoreData.getAll(control.name).map(String);
        if (control.type === "checkbox" || control.type === "radio") {
          control.checked = values.includes(control.value);
        } else if (values.length) {
          control.value = values[0];
        }
      }
      fieldsContainer.querySelectorAll("[data-sector-select]").forEach((select) => select.dispatchEvent(new Event("change")));
      fieldsContainer.querySelectorAll("[data-checkbox-group]").forEach((group) => {
        group.querySelectorAll('input[type="checkbox"]').forEach((input) => input.dispatchEvent(new Event("change")));
      });
      fieldsContainer.querySelectorAll('input[name="has_cv"]:checked').forEach((input) => input.dispatchEvent(new Event("change")));
    }
  };
  renderTypeFields();
  typeSelect.addEventListener("change", () => renderTypeFields(new FormData(supportFormElement)));
  supportFormElement.addEventListener("click", (event) => {
    if (event.target.closest("[data-dialog-close]")) $("#app-dialog").close();
  });
  supportFormElement.addEventListener("submit", saveSupport);
}

function supportDetailsFromForm(form, supportType) {
  const checkedValues = (name) => form.getAll(name).map(String);
  if (supportType === "job_search") {
    return {
      job_title: String(form.get("job_title") || "").trim(),
      employment_sectors: checkedValues("employment_sectors"),
      employment_sector_other: String(form.get("employment_sector_other") || "").trim() || null,
      job_city: String(form.get("job_city") || "").trim() || null,
      experience_level: String(form.get("experience_level") || ""),
      has_cv: form.get("has_cv") === "yes",
      job_support_needs: checkedValues("job_support_needs"),
      job_support_other: String(form.get("job_support_needs_other") || "").trim() || null
    };
  }
  const details = {};
  if (supportType === "creation" || supportType === "both") {
    details.business_stage = String(form.get("business_stage") || "");
    details.company_formalized = form.get("company_formalized") === "yes";
    details.creation_support_needs = checkedValues("creation_support_needs");
  }
  if (supportType === "strategy" || supportType === "both") {
    details.strategy_needs = checkedValues("strategy_needs");
  }
  return details;
}

function supportDetailsMarkup(details = {}) {
  const entries = Object.entries(details)
    .map(([key, rawValue]) => {
      if (rawValue == null || rawValue === "") return "";
      const value = Array.isArray(rawValue)
        ? rawValue.join(", ")
        : typeof rawValue === "boolean"
          ? rawValue ? "Oui" : "Non"
          : SUPPORT_DETAIL_VALUE_LABELS[key]?.[rawValue] || String(rawValue);
      return `<div class="detail-item"><small>${esc(SUPPORT_DETAIL_LABELS[key] || key)}</small><strong>${esc(value)}</strong></div>`;
    })
    .filter(Boolean);
  return entries.length ? `<h3 class="form-section-title">Informations complémentaires</h3><div class="detail-grid">${entries.join("")}</div>` : "";
}

async function saveSupport(event) {
  event.preventDefault();
  const formElement = event.currentTarget;
  if (!formElement.reportValidity()) return;
  const form = new FormData(formElement);
  const supportType = String(form.get("support_type") || "");
  const details = supportDetailsFromForm(form, supportType);
  const employmentSectors = Array.isArray(details.employment_sectors) ? details.employment_sectors : [];
  const otherEmploymentSector = String(details.employment_sector_other || "");
  const sector = supportType === "job_search"
    ? employmentSectors.map((item) => item === "Autre" ? otherEmploymentSector : item).filter(Boolean).join(", ").slice(0, 150) || null
    : selectedSector(form);
  let support;
  try {
    support = await api.createSupport({
      support_type: supportType,
      sector,
      details,
      related_project_id: String(form.get("related_project_id") || "").trim() || null,
      project_description: String(form.get("project_description")).trim(),
      needs: String(form.get("needs")).trim(),
      available_documents: String(form.get("available_documents")).trim() || null
    });
  } catch (error) {
    return toast(error.message, true);
  }
  const files = [...form.getAll("documents"), ...form.getAll("job_cv")].filter((file) => file.size > 0);
  try {
    await uploadSupportDocuments(support.id, files);
  } catch (uploadError) {
    $("#app-dialog").close();
    toast(`Demande envoyée, mais une pièce n'a pas pu être enregistrée : ${uploadError.message}`, true);
    return navigate("support");
  }
  $("#app-dialog").close();
  toast(form.get("related_project_id")
    ? "Votre demande d'accompagnement est envoyée et liée à votre dossier de financement."
    : "Votre demande d'accompagnement a bien été envoyée.");
  await navigate("support");
}

async function uploadSupportDocuments(supportId, files) {
  for (const file of files) {
    await api.uploadSupportDocument(supportId, file);
  }
}

function bindPageActions(root = document) {
  root.querySelectorAll("[data-action='new-project']").forEach((button) => button.addEventListener("click", projectForm));
  root.querySelectorAll("[data-action='new-support']").forEach((button) => button.addEventListener("click", supportForm));
  root.querySelectorAll("[data-page-link]").forEach((button) => button.addEventListener("click", () => navigate(button.dataset.pageLink)));
  root.querySelectorAll("[data-project-id]").forEach((button) => button.addEventListener("click", () => showProject(button.dataset.projectId)));
  root.querySelectorAll("[data-support-id]").forEach((button) => button.addEventListener("click", () => showSupport(button.dataset.supportId)));
  root.querySelectorAll("[data-action='export-projects']").forEach((button) => button.addEventListener("click", () => exportProjects()));
  root.querySelectorAll("[data-action='export-analytics']").forEach((button) => button.addEventListener("click", exportAnalytics));
}

async function showProject(id) {
  let project;
  try {
    project = await api.project(id);
  } catch (error) {
    return toast(error.message, true);
  }
  const review = project;
  const canOpenSupport = !state.isAdmin || state.isSuperAdmin || state.adminPermissions.includes("support");
  const linkedSupportRequests = project.linked_support_requests || [];
  const linkedSupportMarkup = linkedSupportRequests.length
    ? `<h3 class="form-section-title">Accompagnement lié</h3><div class="document-list">${linkedSupportRequests.map((item) => canOpenSupport ? `<button class="document-link" data-support-request="${esc(item.id)}"><strong>${esc(ACCOMPANYMENT[item.support_type] || "Demande d'accompagnement")}</strong><span>${esc(STATUS[item.status] || item.status)} · Ouvrir ↗</span></button>` : `<div class="document-link"><strong>${esc(ACCOMPANYMENT[item.support_type] || "Demande d'accompagnement")}</strong><span>${esc(STATUS[item.status] || item.status)}</span></div>`).join("")}</div>`
    : "";
  openDialog(`${dialogHeader("DOSSIER DE FINANCEMENT", project.title, `${project.companies?.name || "Entreprise non renseignée"} · Créé le ${formatDate(project.created_at)}`)}<div class="dialog-scroll"><div class="detail-grid"><div class="detail-item"><small>STATUT</small><strong>${STATUS[project.status] || project.status}</strong></div><div class="detail-item"><small>MONTANT SOLLICITÉ</small><strong>${formatMoney(project.amount_requested)}</strong></div><div class="detail-item"><small>SECTEUR</small><strong>${esc(project.sector || "-")}</strong></div><div class="detail-item"><small>APPORT PERSONNEL</small><strong>${formatMoney(project.equity_amount)}</strong></div><div class="detail-item"><small>RÉSUMÉ</small><strong>${esc(project.summary || "-")}</strong></div><div class="detail-item"><small>OBJECTIFS</small><strong>${esc(project.objectives || "-")}</strong></div>${state.isAdmin ? `<div class="detail-item"><small>NOTE INTERNE</small><strong>${review?.score == null ? "Non noté" : `${review.score}/100`}</strong></div><div class="detail-item"><small>AVIS INTERNE</small><strong>${esc(review?.internal_review || "Aucun avis")}</strong></div>` : ""}</div><h3 class="form-section-title">Pièces justificatives (${project.project_documents?.length || 0})</h3><div class="document-list">${projectDocumentsMarkup(project.project_documents || [])}</div>${linkedSupportMarkup}${state.isAdmin ? `<div class="inline-actions"><button class="button button-secondary button-small" data-export-project="${esc(project.id)}">Exporter PDF</button><button class="button button-secondary button-small" data-export-zip="${esc(project.id)}">Exporter ZIP</button></div>${adminProjectActions(project, review)}` : project.status === "draft" ? `<div class="form-actions"><button class="button button-primary" id="edit-draft">Reprendre mon brouillon <span>↗</span></button></div>` : project.status === "needs_info" ? `<h3 class="form-section-title">Répondre à une demande de complément</h3><form id="reply-form" class="application-form"><label class="field full-width">Votre message<textarea name="body" required placeholder="Répondez à l'équipe LIGUËËY…"></textarea></label><div class="field full-width"><input type="file" name="documents" accept=".pdf,.png,.jpg,.jpeg,.webp" multiple></div><div class="form-actions"><button class="button button-primary" type="submit">Envoyer ma réponse <span>↗</span></button></div></form>` : ""}</div>`);
  bindDocumentLinks();
  if (canOpenSupport) {
    document.querySelectorAll("[data-support-request]").forEach((button) => {
      button.addEventListener("click", () => showSupport(button.dataset.supportRequest));
    });
  }
  if (state.isAdmin) {
    bindAdminProjectActions(project);
    $("[data-export-project]").addEventListener("click", () => exportProjects([project.id], "pdf"));
    $("[data-export-zip]").addEventListener("click", () => exportProjects([project.id], "zip"));
  }
  else if (project.status === "draft") $("#edit-draft").addEventListener("click", () => projectForm(project));
  else if (project.status === "needs_info") $("#reply-form").addEventListener("submit", (event) => replyToProject(event, project));
}

async function exportProjects(projectIds, format = "zip") {
  const ids = projectIds || state.projects.filter((project) => ["approved", "transmitted"].includes(project.status)).map((project) => project.id);
  if (!ids.length) return toast("Aucun dossier à exporter.", true);
  if (ids.length > 25) return toast("L'export groupé est limité à 25 dossiers par archive.", true);
  try {
    const blob = await api.exportProjects(ids, format);
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `ligueey-dossiers.${format === "pdf" ? "pdf" : "zip"}`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 30_000);
  } catch (error) {
    toast(error.message, true);
  }
}

async function exportAnalytics() {
  const button = $("[data-action='export-analytics']");
  if (button) button.disabled = true;
  try {
    const blob = await api.exportAdminAnalytics();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `ligueey-statistiques-${new Date().toISOString().slice(0, 10)}.xlsx`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 30_000);
    toast("Le fichier Excel des statistiques est téléchargé.");
  } catch (error) {
    toast(`Échec de l'export Excel : ${error.message}`, true);
  } finally {
    if (button) button.disabled = false;
  }
}

function adminProjectActions(project, review) {
  return `<h3 class="form-section-title">Instruction du dossier</h3><div class="application-form"><label class="field">Statut${statusSelector(project.status, project.available_statuses, PROJECT_STATUS_ORDER, "admin-project-status")}</label><label class="field">Note / 100<input class="control" id="admin-project-score" type="number" min="0" max="100" value="${review?.score ?? ""}" placeholder="-"></label><label class="field full-width">Avis interne<textarea id="admin-project-review">${esc(review?.internal_review || "")}</textarea></label><label class="field full-width">Message au porteur<textarea id="admin-project-message" placeholder="Message visible par le porteur, facultatif…"></textarea></label><div class="form-actions"><button class="button button-primary" id="save-project-review">Enregistrer l'instruction <span>↗</span></button></div></div>`;
}

async function bindAdminProjectActions(project) {
  $("#save-project-review").addEventListener("click", async () => {
    const status = $("#admin-project-status").value;
    const scoreValue = $("#admin-project-score").value;
    const message = $("#admin-project-message").value.trim();
    let result;
    try {
      result = await api.reviewProject(project.id, {
        status, score: scoreValue === "" ? null : Number(scoreValue),
        internal_review: $("#admin-project-review").value.trim() || null,
        message: message || null
      });
    } catch (error) {
      return toast(error.message, true);
    }
    $("#app-dialog").close();
    const notificationIssue = status !== project.status && result.notification_status !== "sent";
    toast(notificationIssue
      ? result.notification_status === "failed"
        ? "Instruction enregistrée, mais l'envoi de l'e-mail a échoué."
        : "Instruction enregistrée, mais les e-mails ne sont pas configurés sur le serveur."
      : "Instruction enregistrée.", notificationIssue);
    await navigate(state.page);
  });
}

async function replyToProject(event, project) {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  const body = String(form.get("body")).trim();
  try {
    await api.createMessage({ project_id: project.id, subject: "Réponse aux compléments", body });
  } catch (error) {
    return toast(error.message, true);
  }
  const files = Array.from(form.getAll("documents")).filter((file) => file.size > 0);
  for (const file of files) {
    try {
      await api.uploadProjectDocument(project.id, file);
    } catch (error) {
      return toast(error.message, true);
    }
  }
  $("#app-dialog").close();
  toast("Votre réponse a été envoyée.");
}

async function bindDocumentLinks() {
  document.querySelectorAll("[data-document-path]").forEach((button) => button.addEventListener("click", async () => {
    try {
      const blob = await api.downloadDocument(button.dataset.documentPath);
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = button.dataset.documentName || button.querySelector("strong")?.textContent?.trim() || "document";
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 30_000);
    } catch (error) {
      toast(error.message, true);
    }
  }));
}

async function showSupport(id) {
  let item;
  try {
    item = await api.support(id);
  } catch (error) {
    return toast(error.message, true);
  }
  const review = item;
  const relatedProject = item.related_project;
  const canOpenRelatedProject = !state.isAdmin || state.isSuperAdmin || state.adminPermissions.includes("finance");
  const actions = state.isAdmin ? `<h3 class="form-section-title">Suivi de la demande</h3><div class="application-form"><label class="field">Statut${statusSelector(item.status, item.available_statuses, SUPPORT_STATUS_ORDER, "admin-support-status")}</label><label class="field">Type retenu<select class="control" id="admin-support-type">${Object.entries(ACCOMPANYMENT).map(([key, value]) => `<option value="${key}"${item.support_type === key ? " selected" : ""}>${value}</option>`).join("")}</select></label><label class="field full-width">Notes internes<textarea id="admin-support-notes">${esc(item.internal_notes || "")}</textarea></label><label class="field full-width">Message au porteur<textarea id="admin-support-message" placeholder="Message visible par le porteur, facultatif…"></textarea></label><div class="form-actions"><button class="button button-primary" id="save-support-review">Enregistrer le suivi <span>↗</span></button></div></div>` : `<h3 class="form-section-title">Échanger avec votre conseiller</h3><form id="support-reply-form" class="application-form"><label class="field full-width">Votre message<textarea name="body" required></textarea></label><div class="form-actions"><button class="button button-primary" type="submit">Envoyer <span>↗</span></button></div></form>`;
  const documents = item.support_documents || [];
  const relatedProjectMarkup = relatedProject
    ? `<section class="linked-project-panel"><strong>Dossier de financement lié</strong>${canOpenRelatedProject ? `<button class="document-link" type="button" data-related-project="${esc(relatedProject.id)}"><strong>${esc(relatedProject.title)}</strong><span>${esc(STATUS[relatedProject.status] || relatedProject.status)} · Ouvrir ↗</span></button>` : `<p>${esc(relatedProject.title)} · ${esc(STATUS[relatedProject.status] || relatedProject.status)}</p>`}</section>`
    : "";
  openDialog(`${dialogHeader("DEMANDE D'ACCOMPAGNEMENT", ACCOMPANYMENT[item.support_type] || "Accompagnement", `${state.isAdmin ? esc(item.profiles?.full_name || "Porteur") : "Soumise"} · ${formatDate(item.created_at)}`)}<div class="dialog-scroll"><div class="detail-grid"><div class="detail-item"><small>STATUT</small><strong>${STATUS[item.status] || item.status}</strong></div><div class="detail-item"><small>SECTEUR</small><strong>${esc(item.sector || "-")}</strong></div><div class="detail-item"><small>PROJET / RECHERCHE</small><strong>${esc(item.project_description)}</strong></div><div class="detail-item"><small>SITUATION ET BESOINS</small><strong>${esc(item.needs)}</strong></div><div class="detail-item"><small>DOCUMENTS DISPONIBLES</small><strong>${esc(item.available_documents || "-")}</strong></div>${state.isAdmin ? `<div class="detail-item"><small>CONTACT</small><strong>${esc(item.profiles?.full_name || "-")} · ${esc(item.profiles?.phone || "-")}</strong></div><div class="detail-item"><small>NOTES INTERNES</small><strong>${esc(review?.internal_notes || "Aucune note")}</strong></div>` : ""}</div>${supportDetailsMarkup(item.details || {})}${relatedProjectMarkup}<h3 class="form-section-title">Pièces jointes (${documents.length})</h3><div class="document-list">${documents.length ? documents.map((doc) => `<button class="document-link" data-document-path="${esc(doc.id)}"><strong>${iconSvg("document")} ${esc(doc.name)}</strong><span>Télécharger ↗</span></button>`).join("") : `<p class="helper-text">Aucune pièce jointe.</p>`}</div>${actions}</div>`);
  bindDocumentLinks();
  if (canOpenRelatedProject && relatedProject) {
    $("[data-related-project]").addEventListener("click", () => {
      $("#app-dialog").close();
      showProject(relatedProject.id);
    });
  }
  if (state.isAdmin) $("#save-support-review").addEventListener("click", () => saveSupportReview(item));
  else $("#support-reply-form").addEventListener("submit", (event) => sendSupportMessage(event, item));
}

async function saveSupportReview(item) {
  const status = $("#admin-support-status").value;
  const body = $("#admin-support-message").value.trim();
  let result;
  try {
    result = await api.reviewSupport(item.id, {
      status, support_type: $("#admin-support-type").value,
      internal_notes: $("#admin-support-notes").value.trim() || null,
      message: body || null
    });
  } catch (error) {
    return toast(error.message, true);
  }
  $("#app-dialog").close();
  const notificationIssue = result.status !== item.status && result.notification_status !== "sent";
  toast(notificationIssue
    ? result.notification_status === "failed"
      ? "Suivi enregistré, mais l'envoi de l'e-mail a échoué."
      : "Suivi enregistré, mais les e-mails ne sont pas configurés sur le serveur."
    : "Suivi d'accompagnement enregistré.", notificationIssue);
  await navigate(state.page);
}

async function sendSupportMessage(event, item) {
  event.preventDefault();
  const body = String(new FormData(event.currentTarget).get("body")).trim();
  try {
    await api.createMessage({ support_request_id: item.id, subject: "Échange sur mon accompagnement", body });
  } catch (error) {
    return toast(error.message, true);
  }
  $("#app-dialog").close();
  toast("Votre message a été envoyé.");
}

async function signOut() {
  let logoutError = null;
  try { await api.logout(); } catch (error) { logoutError = error; }
  setAccessToken(null);
  state.user = null; state.profile = null; state.isAdmin = false; state.page = "dashboard";
  $("#app-view").classList.add("hidden");
  $("#auth-view").classList.remove("hidden");
  if (logoutError) toast(logoutError.message, true);
}

function setup() {
  document.querySelectorAll("[data-auth-mode]").forEach((button) => button.addEventListener("click", () => setAuthMode(button.dataset.authMode)));
  populateSignupChoices();
  populateSignupProfileChoices();
  bindSignupLocationControls();
  bindPasswordToggles();
  setAuthMode(state.authMode);
  loadLocationOptions().catch((error) => {
    console.error(error);
    if (state.authMode === "signup") showAuthError(state.locationLoadError);
  });
  $("#auth-form").addEventListener("submit", handleAuth);
  $("#auth-form").addEventListener("click", (event) => {
    const nextButton = event.target.closest("[data-signup-next]");
    if (nextButton) {
      if (validateSignupStep(state.signupStep)) setSignupStep(state.signupStep + 1);
      return;
    }
    if (event.target.closest("[data-signup-prev]")) setSignupStep(state.signupStep - 1);
  });
  $("#auth-form").addEventListener("input", (event) => {
    if (event.target.name === "signupPassword" || event.target.name === "signupConfirmPassword") updatePasswordFeedback();
  });
  $("#signout-button").addEventListener("click", signOut);
  $("#profile-button").addEventListener("click", () => navigate("profile"));
  window.addEventListener("ace-session-expired", () => {
    state.user = null;
    state.profile = null;
    state.isAdmin = false;
    state.isSuperAdmin = false;
    state.adminPermissions = [];
    $("#app-view").classList.add("hidden");
    $("#auth-view").classList.remove("hidden");
    showAuthError("Votre session a expiré. Veuillez vous reconnecter.");
  });
  if (hasAccessToken()) {
    loadUser().catch((error) => {
      console.error(error);
      setAccessToken(null);
      showAuthError(error.message || "Impossible de charger votre compte.");
    });
  }
}

setup();
