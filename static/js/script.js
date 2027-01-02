// ============================================================
// PRICE ESTIMATOR CONFIGURATION - edit these numbers to change
// the indicative ranges. All values are in Indian Rupees (INR).
// These are student-freelancer starting ranges, clearly labelled
// on the page as estimates, not binding quotations.
// ============================================================
var PRICING = {
  base: {           // [low, high] base price by website type
    landing: [2999, 5999],
    portfolio: [3999, 7999],
    business: [7999, 14999],
    company: [12999, 24999],
    webapp: [19999, 44999],
    redesign: [4999, 11999]
  },
  perExtraPage: [400, 800],       // per page beyond the first 5
  includedPages: 5,
  designMultiplier: { simple: 1, premium: 1.25, advanced: 1.55 },
  features: {       // [low, high] add-on per selected feature
    contactForm: [0, 999],
    blog: [1999, 3999],
    admin: [4999, 9999],
    payments: [3999, 7999],
    seo: [1499, 2999],
    multilingual: [2499, 4999]
  },
  backend: { none: [0, 0], flask: [2999, 5999], django: [4999, 9999] },
  database: { none: [0, 0], sqlite: [999, 1999], mysql: [2999, 5999] },
  deliveryMultiplier: { standard: 1, priority: 1.3 }
};

// Udit Bhardwaj Portfolio - small, readable vanilla JavaScript.
// Features: theme toggle, mobile menu, typing roles, project filtering,
// scroll-reveal animations, animated counters and the contact form.
(function () {
  "use strict";
  document.documentElement.classList.add("js");
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var REGISTRY = null;
  try { var _r = document.getElementById("registryData"); if (_r) REGISTRY = JSON.parse(_r.textContent); } catch (e) { REGISTRY = null; }

  /* ---------- Footer year ---------- */
  var yearEl = document.getElementById("year");
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  /* ---------- Dark / light theme (saved in localStorage) ---------- */
  var themeToggle = document.getElementById("themeToggle");
  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    var isLight = theme === "light";
    if (themeToggle) {
      themeToggle.setAttribute("aria-pressed", String(isLight));
      themeToggle.setAttribute("aria-label", isLight ? "Switch to dark theme" : "Switch to light theme");
      themeToggle.querySelector(".theme-icon").textContent = isLight ? "☾" : "☀";
    }
    try { localStorage.setItem("portfolio-theme", theme); } catch (e) { /* ignore */ }
  }
  applyTheme(document.documentElement.getAttribute("data-theme") || "dark");
  if (themeToggle) {
    themeToggle.addEventListener("click", function () {
      var current = document.documentElement.getAttribute("data-theme");
      applyTheme(current === "light" ? "dark" : "light");
    });
  }

  /* ---------- Mobile navigation ---------- */
  var navToggle = document.getElementById("navToggle");
  var navLinks = document.getElementById("navLinks");
  function closeMenu() {
    if (!navLinks || !navToggle) return;
    navLinks.classList.remove("open");
    navToggle.setAttribute("aria-expanded", "false");
    navToggle.setAttribute("aria-label", "Open menu");
  }
  if (navToggle && navLinks) {
    navToggle.addEventListener("click", function () {
      var open = navLinks.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(open));
      navToggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    });
    navLinks.addEventListener("click", function (event) {
      if (event.target.closest("a")) closeMenu();
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeMenu();
    });
    document.addEventListener("click", function (event) {
      if (!event.target.closest(".nav")) closeMenu();
    });
  }

  /* ---------- Highlight the nav link for the section in view ---------- */
  var sections = document.querySelectorAll("main section[id]");
  var navAnchors = document.querySelectorAll(".nav-links a[href^='#']");
  if ("IntersectionObserver" in window && sections.length) {
    var navObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        navAnchors.forEach(function (a) {
          a.classList.toggle("active", a.getAttribute("href") === "#" + entry.target.id);
        });
      });
    }, { rootMargin: "-40% 0px -55% 0px" });
    sections.forEach(function (s) { navObserver.observe(s); });
  }

  /* ---------- Typing roles in the hero ---------- */
  var typingEl = document.getElementById("typingText");
  var roles = ["Full-Stack Developer", "Aspiring Data Analyst", "Python & SQL Developer", "Flask & Django Developer", "CRM & Dashboard Builder", "IT Teacher on YouTube"];
  if (typingEl && !reduceMotion) {
    var roleIndex = 0, charIndex = roles[0].length, deleting = false;
    function typeStep() {
      var word = roles[roleIndex];
      typingEl.textContent = word.slice(0, charIndex);
      var delay = deleting ? 38 : 72;
      if (!deleting && charIndex === word.length) { deleting = true; delay = 1650; }
      else if (deleting && charIndex === 0) {
        deleting = false;
        roleIndex = (roleIndex + 1) % roles.length;
        delay = 320;
      } else {
        charIndex += deleting ? -1 : 1;
      }
      window.setTimeout(typeStep, delay);
    }
    window.setTimeout(typeStep, 1650);
  }

  /* ---------- Scroll-reveal animations ---------- */
  var revealEls = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion) {
    var revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("visible");
          revealObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    revealEls.forEach(function (el) { revealObserver.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("visible"); });
  }

  /* ---------- Animated counters (real, labelled numbers) ---------- */
  var counters = document.querySelectorAll(".counter");
  function animateCounter(el) {
    var target = parseInt(el.getAttribute("data-target"), 10) || 0;
    el.textContent = String(target); /* server-rendered real value; no false zeros */
    if (!reduceMotion) { el.classList.add("counter-pulse"); }
  }
  if ("IntersectionObserver" in window && counters.length) {
    var counterObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          animateCounter(entry.target);
          counterObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.5 });
    counters.forEach(function (el) { counterObserver.observe(el); });
  } else {
    counters.forEach(animateCounter);
  }

  /* ---------- Project filtering ---------- */
  var filterButtons = document.querySelectorAll(".filter-btn[data-filter=\"__v1_disabled__\"]");
  var projectCards = document.querySelectorAll(".project-card");
  var filterStatus = document.getElementById("filterStatus");
  filterButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      var filter = button.getAttribute("data-filter");
      filterButtons.forEach(function (b) {
        var active = b === button;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      var shown = 0;
      projectCards.forEach(function (card) {
        var categories = (card.getAttribute("data-categories") || "").split(" ");
        var show = filter === "all" || categories.indexOf(filter) !== -1;
        card.classList.toggle("hidden", !show);
        if (show) { shown += 1; card.classList.add("visible"); }
      });
      if (filterStatus) {
        filterStatus.textContent = filter === "all"
          ? "Showing all " + shown + " projects"
          : "Showing " + shown + " project" + (shown === 1 ? "" : "s") + " in " + button.textContent.trim();
      }
    });
  });

  /* ---------- Contact form: validate, then send with fetch ---------- */
  var form = document.getElementById("contactForm");
  var status = document.getElementById("formStatus");
  var sendButton = document.getElementById("sendButton");
  function showStatus(message, ok) {
    if (!status) return;
    status.hidden = false;
    status.textContent = message;
    status.className = "form-alert " + (ok ? "success" : "error");
  }
  if (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault(); // JS path; without JS the form posts normally.
      var name = form.elements.name.value.trim();
      var email = form.elements.email.value.trim();
      var subject = form.elements.subject.value.trim();
      var message = form.elements.message.value.trim();
      if (!name) return showStatus("Please enter your name.", false);
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return showStatus("Please enter a valid email address.", false);
      if (!subject) return showStatus("Please enter a subject.", false);
      if (message.length < 10) return showStatus("Please write a message of at least 10 characters.", false);

      sendButton.disabled = true;
      sendButton.textContent = "Sending…";
      fetch(form.action, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json" },
        body: JSON.stringify({
          name: name, email: email, subject: subject, message: message,
          website: form.elements.website.value,
          csrf_token: form.elements.csrf_token.value
        })
      }).then(function (response) {
        return response.json().then(function (data) {
          return { ok: response.ok, data: data };
        });
      }).then(function (result) {
        showStatus(result.data.message || "Something went wrong. Please email me directly.", result.ok);
        if (result.ok) form.reset();
      }).catch(function () {
        showStatus("Network error. Please email me at ubtanu1234@gmail.com.", false);
      }).finally(function () {
        sendButton.disabled = false;
        sendButton.textContent = "Send Message";
      });
    });
  }
})();


/* ================= V2 interactions =================
   Project explorer, skill/blog filters, terminal, portfolio assistant,
   price estimator, inquiry form, modal/lightbox, scroll progress,
   back-to-top and hover tilt. Everything is simulated locally with
   real portfolio data - no external API and no OS commands. */
(function () {
  "use strict";
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var REGISTRY = null;
  try { var _r = document.getElementById("registryData"); if (_r) REGISTRY = JSON.parse(_r.textContent); } catch (e) { REGISTRY = null; }
  function $(id) { return document.getElementById(id); }
  function scrollToId(id) {
    var el = $(id);
    if (el) el.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
  }

  /* Auto-scroll for /projects, /services, /contact page variants */
  var scrollTarget = document.body.getAttribute("data-scroll-to");
  if (scrollTarget) window.setTimeout(function () { scrollToId(scrollTarget); }, 60);

  /* Scroll progress + back to top */
  var progress = $("scrollProgress");
  var backTop = $("backToTop");
  function onScroll() {
    var max = document.documentElement.scrollHeight - window.innerHeight;
    var pct = max > 0 ? (window.scrollY / max) * 100 : 0;
    if (progress) progress.style.width = pct + "%";
    if (backTop) backTop.classList.toggle("show", window.scrollY > 600);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
  if (backTop) backTop.addEventListener("click", function () {
    window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
  });

  /* Subtle 3D hover tilt (disabled for reduced motion / touch) */
  if (!reduceMotion && window.matchMedia("(hover: hover)").matches) {
    document.querySelectorAll(".tilt").forEach(function (card) {
      card.addEventListener("mousemove", function (event) {
        var rect = card.getBoundingClientRect();
        var x = (event.clientX - rect.left) / rect.width - 0.5;
        var y = (event.clientY - rect.top) / rect.height - 0.5;
        card.style.transform = "perspective(900px) rotateY(" + (x * 5) + "deg) rotateX(" + (-y * 5) + "deg) translateY(-3px)";
      });
      card.addEventListener("mouseleave", function () { card.style.transform = ""; });
    });
  }

  /* ---------- Skill category filter ---------- */
  var skillButtons = document.querySelectorAll(".skill-filter-btn");
  var skillCards = document.querySelectorAll(".skill-card");
  skillButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      var filter = button.getAttribute("data-skill-filter");
      skillButtons.forEach(function (b) {
        var active = b === button;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      skillCards.forEach(function (card) {
        var show = filter === "all" || card.getAttribute("data-skill-category") === filter;
        card.classList.toggle("hidden", !show);
        if (show) card.classList.add("visible");
      });
    });
  });

  /* ---------- Project explorer: search + category + technology ---------- */
  var projectCards = document.querySelectorAll(".project-card");
  var projectSearch = $("projectSearch");
  var projectTech = $("projectTech");
  var projectEmpty = $("projectEmpty");
  var projectEmptyTitle = $("projectEmptyTitle");
  var projectEmptyText = $("projectEmptyText");
  var activeCategory = "all";
  function applyProjectFilters() {
    if (!projectCards.length) return;
    var query = projectSearch ? projectSearch.value.trim().toLowerCase() : "";
    var tech = projectTech ? projectTech.value : "all";
    var shown = 0;
    projectCards.forEach(function (card) {
      var categories = (card.getAttribute("data-categories") || "").split(" ");
      var techs = (card.getAttribute("data-tech") || "").split(" ");
      var haystack = ((card.getAttribute("data-search") || "") + " " + card.textContent).toLowerCase();
      var show = (activeCategory === "all" || categories.indexOf(activeCategory) !== -1) &&
        (tech === "all" || techs.indexOf(tech) !== -1) &&
        (!query || haystack.indexOf(query) !== -1);
      card.classList.toggle("hidden", !show);
      if (show) { shown += 1; card.classList.add("visible"); }
    });
    var status = $("filterStatus");
    if (status) status.textContent = "Showing " + shown + " of " + projectCards.length + " projects";
    if (projectEmpty) {
      projectEmpty.hidden = shown !== 0;
      if (shown === 0 && activeCategory === "freelance-projects" && !query && tech === "all") {
        projectEmptyTitle.textContent = "No freelance projects published yet — yours could be first";
        projectEmptyText.textContent = "My published work so far is academic and personal products, shown honestly. Send an inquiry and let's discuss your project.";
      } else if (shown === 0) {
        projectEmptyTitle.textContent = "No projects match";
        projectEmptyText.textContent = "Try another search, category or technology.";
      }
    }
  }
  document.querySelectorAll(".project-filter-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      activeCategory = button.getAttribute("data-filter");
      document.querySelectorAll(".project-filter-btn").forEach(function (b) {
        var active = b === button;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      applyProjectFilters();
    });
  });
  if (projectSearch) projectSearch.addEventListener("input", applyProjectFilters);
  if (projectTech) projectTech.addEventListener("change", applyProjectFilters);
  applyProjectFilters();

  /* ---------- Project case-study modal + image lightbox ---------- */
  var modal = $("projectModal"), lightbox = $("lightbox");
  var lastFocus = null;
  function openOverlay(overlay) {
    if (!overlay) return;
    lastFocus = document.activeElement;
    overlay.hidden = false;
    var closeBtn = overlay.querySelector(".modal-close");
    if (closeBtn) closeBtn.focus();
  }
  function closeOverlay(overlay) {
    if (!overlay) return;
    overlay.hidden = true;
    if (lastFocus) lastFocus.focus();
  }
  document.querySelectorAll(".project-details-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      var card = button.closest(".project-card");
      var img = card.querySelector("img");
      var title = card.querySelector("h3");
      $("modalTitle").textContent = title ? title.textContent : "Project";
      var modalImg = $("modalImage");
      modalImg.src = img ? img.src : "";
      modalImg.alt = img ? img.alt : "";
      var body = $("modalBody");
      body.innerHTML = "";
      var sub = card.querySelector(".project-sub");
      if (sub) { var p = document.createElement("p"); p.className = "project-sub"; p.textContent = sub.textContent; body.appendChild(p); }
      var caseBox = card.querySelector(".project-case");
      if (caseBox) body.appendChild(caseBox.cloneNode(true));
      var chips = card.querySelector(".chip-list");
      if (chips) body.appendChild(chips.cloneNode(true));
      var actions = $("modalActions");
      actions.innerHTML = "";
      card.querySelectorAll(".project-actions a").forEach(function (link) {
        actions.appendChild(link.cloneNode(true));
      });
      openOverlay(modal);
    });
  });
  document.querySelectorAll(".project-image-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      var card = button.closest(".project-card");
      var img = card.querySelector("img");
      var title = card.querySelector("h3");
      $("lightboxImage").src = img ? img.src : "";
      $("lightboxImage").alt = img ? img.alt : "";
      $("lightboxCaption").textContent = title ? title.textContent : "";
      openOverlay(lightbox);
    });
  });
  var modalClose = $("modalClose"), lightboxClose = $("lightboxClose");
  if (modalClose) modalClose.addEventListener("click", function () { closeOverlay(modal); });
  if (lightboxClose) lightboxClose.addEventListener("click", function () { closeOverlay(lightbox); });
  [modal, lightbox].forEach(function (overlay) {
    if (overlay) overlay.addEventListener("click", function (event) {
      if (event.target === overlay) closeOverlay(overlay);
    });
  });
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") { closeOverlay(modal); closeOverlay(lightbox); }
  });

  /* ---------- Blog search/filter (home section + blog page) ---------- */
  function wireBlogFilter(searchId, categoryId, gridId, statusId, emptyId) {
    var search = $(searchId), category = $(categoryId), grid = $(gridId);
    if (!grid) return;
    var cards = grid.querySelectorAll(".blog-card");
    function apply() {
      var query = search ? search.value.trim().toLowerCase() : "";
      var cat = category ? category.value : "all";
      var shown = 0;
      cards.forEach(function (card) {
        var show = (cat === "all" || card.getAttribute("data-category") === cat) &&
          (!query || (card.getAttribute("data-search") || "").indexOf(query) !== -1);
        card.classList.toggle("hidden", !show);
        if (show) { shown += 1; card.classList.add("visible"); }
      });
      var status = $(statusId);
      if (status) status.textContent = "Showing " + shown + " of " + cards.length + " articles";
      var empty = $(emptyId);
      if (empty) empty.hidden = shown !== 0;
    }
    if (search) search.addEventListener("input", apply);
    if (category) category.addEventListener("change", apply);
    apply();
  }
  wireBlogFilter("homeBlogSearch", "homeBlogCategory", "homeBlogGrid", "homeBlogStatus", "homeBlogEmpty");
  wireBlogFilter("blogSearch", "blogCategory", "blogGrid", "blogStatus", "blogEmpty");

  /* ---------- Interactive terminal (simulated, safe) ---------- */
  var terminalOutput = $("terminalOutput");
  var terminalForm = $("terminalForm");
  var terminalInput = $("terminalInput");
  var _projectsText = REGISTRY ? REGISTRY.projects.map(function (p, i) {
    return (i + 1) + ". " + p.name + " (" + p.status + ")" + (p.tests ? " - " + p.tests + " tests" : "") + (p.live_url ? " - " + p.live_url : p.github_url ? " - " + p.github_url : "");
  }).join("\n") : "Projects are listed in the Projects section.";
  var _servicesText = REGISTRY ? REGISTRY.services.map(function (x) { return "- " + x.name; }).join("\n") : "Services are listed in the Services section.";
  var TERMINAL = {
    help: "Available commands:\n  about     Who is Udit?\n  skills    Technical skills\n  projects  Published projects (verified registry)\n  services  Freelance services\n  contact   Email and profiles\n  github    GitHub profile and repositories\n  clear     Clear the terminal",
    about: (REGISTRY ? REGISTRY.positioning : "Python Full-Stack Developer") + "\nBCA student at Future University, Bareilly, Uttar Pradesh, India. Experience: Cogent E Services (Oct 2023 - Nov 2024). 9 certifications on LinkedIn. Not a senior developer; evidence over claims.",
    skills: "Using in projects: Python, Django, Flask, JavaScript, SQL, HTML/CSS, DRF, SQLite, REST APIs, Git/GitHub.\nLearning: C, Java, MySQL, Power BI and deeper production deployment.",
    projects: _projectsText + (REGISTRY ? "\nAutomated tests across 4 projects: " + REGISTRY.stats.flagship_tests + " verified " + REGISTRY.stats.last_verified + "." : ""),
    services: _servicesText + "\nPrice estimator ranges are preliminary estimates only, not binding quotations.",
    contact: "Email: ubtanu1234@gmail.com\nLinkedIn: https://www.linkedin.com/in/udit-bhardwaj-91a560351/\nGitHub: https://github.com/udit2004-tech\nLocation: Bareilly, Uttar Pradesh, India (email only, no public phone)",
    github: "GitHub: https://github.com/udit2004-tech" + (REGISTRY ? "\nPublic repositories in registry: " + REGISTRY.stats.github_repos + " (NEXORA, Dukh Harta, Annapurna, Portfolio, 2 CodeAlpha)." : "")
  };
  function terminalPrint(text, isCommand) {
    if (!terminalOutput) return;
    var line = document.createElement("div");
    if (isCommand) line.className = "cmd";
    line.textContent = text;
    terminalOutput.appendChild(line);
    terminalOutput.scrollTop = terminalOutput.scrollHeight;
  }
  function runCommand(raw) {
    var command = (raw || "").trim().toLowerCase();
    if (!command) return;
    terminalPrint("$ " + command, true);
    if (command === "clear") { terminalOutput.innerHTML = ""; return; }
    if (Object.prototype.hasOwnProperty.call(TERMINAL, command)) {
      terminalPrint(TERMINAL[command]);
    } else {
      terminalPrint("Command not recognised: " + command + "\nType 'help' to see available commands.");
    }
  }
  if (terminalOutput) {
    terminalPrint("Welcome to Udit's portfolio terminal. Type 'help' to begin.");
  }
  if (terminalForm) {
    terminalForm.addEventListener("submit", function (event) {
      event.preventDefault();
      runCommand(terminalInput.value);
      terminalInput.value = "";
    });
  }
  document.querySelectorAll(".terminal-chips button").forEach(function (chip) {
    chip.addEventListener("click", function () { runCommand(chip.getAttribute("data-command")); });
  });

  /* ---------- Portfolio assistant (rule-based FAQ, no external API) ---------- */
  var assistantToggle = $("assistantToggle");
  var assistantPanel = $("assistantPanel");
  var assistantMessages = $("assistantMessages");
  var assistantForm = $("assistantForm");
  var assistantInput = $("assistantInput");
  var availabilityEl = $("availabilityText");
  var FAQ = [
    { keys: ["skill", "technology", "tech stack", "language"], answer: "Udit uses Python, SQL, JavaScript, HTML/CSS, Flask, Django, Django REST Framework, SQLite, PostgreSQL, REST APIs and Git/GitHub in real projects. He is currently learning C, Java, Bootstrap, MySQL, Power BI and Computer Networks. See the Skills section for honest status labels." },
    { keys: ["project", "work", "portfolio", "nexora", "dukh", "annapurna"], answer: function () { return REGISTRY ? ("Verified projects: " + REGISTRY.projects.map(function(p){return p.name+" ("+p.status+")";}).join(", ") + ". Automated tests across 4 projects " + REGISTRY.stats.flagship_tests + " verified " + REGISTRY.stats.last_verified + ". Open Projects or a case study for links and limitations.") : "Open the Projects section for verified projects and links."; } },
    { keys: ["service", "offer", "build", "website", "freelance"], answer: function () { return REGISTRY ? ("Four service groups: " + REGISTRY.services.map(function(x){return x.name;}).join("; ") + ". Use Request a Quote or the preliminary estimator.") : "See the Services section."; } },
    { keys: ["price", "cost", "charge", "quote", "budget", "rate"], answer: "Use the Price Estimator for a preliminary indicative INR range. Ranges are unconfirmed estimates only, not a binding quotation; final quote depends on scope and is confirmed after discussion. No payment is taken on this site." },
    { keys: ["available", "availability", "hire", "internship", "job"], answer: function () { return "Current status: " + (availabilityEl ? availabilityEl.textContent.trim() : "Available for internships & freelance projects") + ". Send a project inquiry or email ubtanu1234@gmail.com."; } },
    { keys: ["contact", "email", "reach", "phone", "whatsapp"], answer: "Email is the public contact channel: ubtanu1234@gmail.com. You can also use the contact form or project inquiry form on this page, or connect on LinkedIn. A phone/WhatsApp number is not published on this website." },
    { keys: ["resume", "cv"], answer: "You can preview and download the resume PDF in the Resume section of this page." },
    { keys: ["education", "college", "university", "bca", "study"], answer: "Udit is a BCA student (5th semester, 3rd year) at Future University, Bareilly, Aug 2024 to Present." },
    { keys: ["experience", "certification", "certificate", "intern"], answer: "Experience: Employee at Cogent E Services, Oct 2023 to Nov 2024, Bareilly. He also has 9 LinkedIn-listed certifications/internships including AxonCore, Sysslan, Cognifyz, CodeAlpha and IBM Getting Started with AI." },
    { keys: ["location", "where", "based"], answer: "Udit is based in Bareilly, Uttar Pradesh, India, and works remotely by email and online meetings." },
    { keys: ["blog", "article"], answer: "The Blog section has original articles on Python, Flask, SQL, Git/GitHub and building real projects. Open the Blog page to read them." },
    { keys: ["hello", "hi", "hey"], answer: "Hello! Ask me about Udit's skills, projects, services, pricing, availability or contact details." }
  ];
  function assistantReply(question) {
    var q = question.toLowerCase();
    for (var i = 0; i < FAQ.length; i++) {
      for (var j = 0; j < FAQ[i].keys.length; j++) {
        if (q.indexOf(FAQ[i].keys[j]) !== -1) {
          return typeof FAQ[i].answer === "function" ? FAQ[i].answer() : FAQ[i].answer;
        }
      }
    }
    return "I do not know that from verified portfolio information, so I will not invent an answer. Try asking about skills, projects, services, pricing or contact - or email Udit directly at ubtanu1234@gmail.com."; 
  }
  function addAssistantMessage(text, who) {
    if (!assistantMessages) return;
    var bubble = document.createElement("div");
    bubble.className = "assistant-msg " + who;
    bubble.textContent = text;
    assistantMessages.appendChild(bubble);
    assistantMessages.scrollTop = assistantMessages.scrollHeight;
  }
  function askAssistant(question) {
    if (!question.trim()) return;
    addAssistantMessage(question, "user");
    addAssistantMessage(assistantReply(question), "bot");
  }
  if (assistantToggle && assistantPanel) {
    assistantToggle.addEventListener("click", function () {
      var open = assistantPanel.hidden;
      assistantPanel.hidden = !open;
      assistantToggle.setAttribute("aria-expanded", String(open));
      if (open && !assistantMessages.children.length) {
        addAssistantMessage("Hi! I am the Portfolio Assistant. I answer from this site's information - ask about skills, projects, services, pricing or contact.", "bot");
      }
      if (open && assistantInput) assistantInput.focus();
    });
    var assistantClose = $("assistantClose");
    if (assistantClose) assistantClose.addEventListener("click", function () {
      assistantPanel.hidden = true;
      assistantToggle.setAttribute("aria-expanded", "false");
      assistantToggle.focus();
    });
  }
  if (assistantForm) {
    assistantForm.addEventListener("submit", function (event) {
      event.preventDefault();
      askAssistant(assistantInput.value);
      assistantInput.value = "";
    });
  }
  document.querySelectorAll(".assistant-chips button").forEach(function (chip) {
    chip.addEventListener("click", function () { askAssistant(chip.getAttribute("data-question")); });
  });

  /* ---------- Price estimator ---------- */
  var estimatorForm = $("estimatorForm");
  var TYPE_LABELS = { landing: "Landing page", portfolio: "Personal portfolio", business: "Business website", company: "Company website", webapp: "Web application / dashboard", redesign: "Website redesign" };
  var FEATURE_LABELS = { contactForm: "Contact / inquiry form", blog: "Blog", admin: "Admin dashboard", payments: "Payment gateway integration", seo: "SEO setup", multilingual: "Hindi + English" };
  function formatINR(value) {
    return "₹" + (Math.round(value / 100) * 100).toLocaleString("en-IN");
  }
  function currentEstimate() {
    if (!estimatorForm) return null;
    var type = $("estType").value;
    var pages = parseInt($("estPages").value, 10) || 1;
    var design = $("estDesign").value;
    var backend = $("estBackend").value;
    var database = $("estDatabase").value;
    var delivery = $("estDelivery").value;
    var features = [];
    estimatorForm.querySelectorAll("input[name='feature']:checked").forEach(function (box) { features.push(box.value); });
    var low = PRICING.base[type][0], high = PRICING.base[type][1];
    var extraPages = Math.max(0, pages - PRICING.includedPages);
    low += extraPages * PRICING.perExtraPage[0];
    high += extraPages * PRICING.perExtraPage[1];
    features.forEach(function (feature) {
      low += PRICING.features[feature][0];
      high += PRICING.features[feature][1];
    });
    low += PRICING.backend[backend][0] + PRICING.database[database][0];
    high += PRICING.backend[backend][1] + PRICING.database[database][1];
    var multiplier = PRICING.designMultiplier[design] * PRICING.deliveryMultiplier[delivery];
    low *= multiplier; high *= multiplier;
    var points = pages + features.length * 3 + (backend !== "none" ? 4 : 0) + (database !== "none" ? 3 : 0) + (design === "advanced" ? 5 : design === "premium" ? 3 : 0);
    var complexity = points <= 10 ? "Simple" : points <= 20 ? "Medium" : points <= 32 ? "Advanced" : "Complex";
    return {
      low: low, high: high, complexity: complexity, type: type, pages: pages,
      design: design, backend: backend, database: database, delivery: delivery,
      features: features
    };
  }
  function renderEstimate() {
    var estimate = currentEstimate();
    if (!estimate) return;
    $("estPagesOut").textContent = String(estimate.pages);
    $("estimateRange").textContent = formatINR(estimate.low) + " – " + formatINR(estimate.high);
    $("estimateComplexity").textContent = estimate.complexity;
    var summary = $("estimateSummary");
    summary.innerHTML = "";
    var lines = [
      "Type: " + TYPE_LABELS[estimate.type],
      "Pages: " + estimate.pages,
      "Design: " + estimate.design,
      "Backend: " + estimate.backend,
      "Database: " + estimate.database,
      "Delivery preference: " + estimate.delivery
    ];
    if (estimate.features.length) {
      lines.push("Features: " + estimate.features.map(function (f) { return FEATURE_LABELS[f]; }).join(", "));
    }
    lines.forEach(function (line) {
      var li = document.createElement("li");
      li.textContent = line;
      summary.appendChild(li);
    });
  }
  if (estimatorForm) {
    estimatorForm.addEventListener("input", renderEstimate);
    estimatorForm.addEventListener("change", renderEstimate);
    renderEstimate();
  }
  var customQuote = $("requestCustomQuote");
  if (customQuote) {
    customQuote.addEventListener("click", function () {
      var estimate = currentEstimate();
      var description = $("inq-description");
      var typeSelect = $("inq-type");
      if (estimate && description) {
        description.value = "Hello Udit, I used your price estimator. Indicative estimate: " +
          formatINR(estimate.low) + " – " + formatINR(estimate.high) +
          " (" + estimate.complexity + " complexity). Requirements: " +
          TYPE_LABELS[estimate.type] + ", " + estimate.pages + " pages, " + estimate.design +
          " design, backend: " + estimate.backend + ", database: " + estimate.database +
          (estimate.features.length ? ", features: " + estimate.features.map(function (f) { return FEATURE_LABELS[f]; }).join(", ") : "") +
          ". Please share a custom quote after discussion.";
      }
      if (typeSelect && estimate) {
        var map = { landing: "Landing Page", portfolio: "Personal Portfolio Website", business: "Business Website", company: "Company Website", webapp: "Web Application", redesign: "Website Redesign" };
        typeSelect.value = map[estimate.type] || "";
      }
      scrollToId("inquiry");
    });
  }

  /* Service Request-a-Quote buttons prefill estimator + inquiry */
  document.querySelectorAll(".quote-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      var quoteType = button.getAttribute("data-quote-type");
      var typeSelect = $("inq-type");
      if (typeSelect) typeSelect.value = quoteType;
      var estType = $("estType");
      var estMap = {
        "Personal Portfolio Website": "portfolio", "Business Website": "business",
        "Landing Page": "landing", "Company Website": "company",
        "Responsive Website Design": "business", "Web Application": "webapp",
        "Website Redesign": "redesign", "Website Maintenance": "business",
        "Database Integration": "webapp"
      };
      if (estType && estMap[quoteType]) { estType.value = estMap[quoteType]; renderEstimate(); }
      scrollToId("estimator");
    });
  });

  /* ---------- Project inquiry form ---------- */
  var inquiryForm = $("inquiryForm");
  var inquiryStatus = $("inquiryStatus");
  var inquiryButton = $("inquiryButton");
  function showInquiryStatus(message, ok) {
    if (!inquiryStatus) return;
    inquiryStatus.hidden = false;
    inquiryStatus.textContent = message;
    inquiryStatus.className = "form-alert " + (ok ? "success" : "error");
  }
  if (inquiryForm) {
    inquiryForm.addEventListener("submit", function (event) {
      event.preventDefault();
      var fields = inquiryForm.elements;
      var payload = {
        name: fields.name.value.trim(),
        email: fields.email.value.trim(),
        business: fields.business.value.trim(),
        project_type: fields.project_type.value,
        description: fields.description.value.trim(),
        budget: fields.budget.value,
        features: fields.features.value.trim(),
        deadline: fields.deadline.value.trim(),
        reference_url: fields.reference_url.value.trim(),
        website: fields.website.value,
        csrf_token: fields.csrf_token.value
      };
      if (!payload.name) return showInquiryStatus("Please enter your name.", false);
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(payload.email)) return showInquiryStatus("Please enter a valid email address.", false);
      if (!payload.project_type) return showInquiryStatus("Please choose a project type.", false);
      if (payload.description.length < 20) return showInquiryStatus("Please describe your project in at least 20 characters.", false);
      if (payload.reference_url && !/^https?:\/\/[^\s]+\.[^\s]+$/.test(payload.reference_url)) {
        return showInquiryStatus("Reference website must be a valid http(s) URL.", false);
      }
      inquiryButton.disabled = true;
      inquiryButton.textContent = "Sending…";
      fetch(inquiryForm.action, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json" },
        body: JSON.stringify(payload)
      }).then(function (response) {
        return response.json().then(function (data) { return { ok: response.ok, data: data }; });
      }).then(function (result) {
        showInquiryStatus(result.data.message || "Something went wrong. Please email me directly.", result.ok);
        if (result.ok) inquiryForm.reset();
      }).catch(function () {
        showInquiryStatus("Network error. Please email me at ubtanu1234@gmail.com.", false);
      }).finally(function () {
        inquiryButton.disabled = false;
        inquiryButton.textContent = "Send Project Inquiry";
      });
    });
  }
})();
