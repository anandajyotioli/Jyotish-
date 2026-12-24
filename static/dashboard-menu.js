/* Nepali Jyotish shared three-dot navigation menu */
(() => {
  "use strict";

  function initializeDashboardMenu() {
    const header = document.querySelector(".site-header");
    if (!header || header.querySelector(".dashboard-menu-toggle")) {
      document.documentElement.classList.remove("dashboard-menu-pending");
      return;
    }

    const navigation = header.querySelector("nav.page-navigation, nav.main-navigation");
    if (!navigation) {
      document.documentElement.classList.remove("dashboard-menu-pending");
      return;
    }

    const menu = document.createElement("div");
    menu.className = "dashboard-menu-panel";
    menu.id = "dashboardMenuPanel";
    menu.hidden = true;

    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "dashboard-menu-toggle";
    toggle.textContent = "⋮";
    toggle.setAttribute("aria-controls", menu.id);
    toggle.setAttribute("aria-expanded", "false");

    const routes = [
      ["/", "नेपाली पात्रो"],
      ["/jyotish", "जन्मकुण्डली"],
      ["/matching", "विवाह मिलान"],
      ["/api/calendar/panchanga/page", "दैनिक पञ्चाङ्ग"]
    ];

    const currentPath = window.location.pathname.replace(/\/$/, "") || "/";
    const links = [];

    navigation.replaceChildren();

    routes.forEach(([href, label]) => {
      const link = document.createElement("a");
      link.href = href;
      link.dataset.nepaliLabel = label;

      const normalizedHref = href.replace(/\/$/, "") || "/";
      if (normalizedHref === currentPath) {
        link.classList.add("active");
        link.setAttribute("aria-current", "page");
      }

      navigation.appendChild(link);
      links.push(link);
    });

    menu.appendChild(navigation);

    const language = header.querySelector(
      ".language-settings, .shared-language-settings"
    );

    if (language) {
      language.classList.add("dashboard-menu-language");
      menu.appendChild(language);
    }

    header.insertBefore(toggle, header.firstChild);
    header.appendChild(menu);
    document.documentElement.classList.remove("dashboard-menu-pending");

    function updateMenuLanguage(languageCode) {
      const api = window.JyotishLanguage;
      const lang = ["ne", "hi", "en", "sa"].includes(languageCode)
        ? languageCode
        : "ne";

      links.forEach(link => {
        const original = link.dataset.nepaliLabel;
        link.textContent = api?.translate
          ? api.translate(original, lang)
          : original;
      });

      const buttonLabels = {
        ne: ["मेनु खोल्नुहोस्", "मेनु"],
        hi: ["मेनू खोलें", "मेनू"],
        en: ["Open menu", "Menu"],
        sa: ["विकल्पसूचीं उद्घाटयतु", "विकल्पसूची"]
      };

      const [ariaLabel, title] = buttonLabels[lang];
      toggle.setAttribute("aria-label", ariaLabel);
      toggle.title = title;
    }

    updateMenuLanguage(
      document.documentElement.lang ||
      window.JyotishLanguage?.get?.() ||
      "ne"
    );

    document.addEventListener("jyotishLanguageChanged", event => {
      updateMenuLanguage(event.detail?.language);
    });

    let closeTimer = null;

    function openMenu() {
      if (closeTimer) {
        window.clearTimeout(closeTimer);
        closeTimer = null;
      }
      menu.hidden = false;
      window.requestAnimationFrame(() => {
        menu.classList.add("is-open");
      });
      toggle.setAttribute("aria-expanded", "true");
    }

    function closeMenu() {
      if (menu.hidden) return;
      menu.classList.remove("is-open");
      toggle.setAttribute("aria-expanded", "false");
      if (closeTimer) window.clearTimeout(closeTimer);
      closeTimer = window.setTimeout(() => {
        menu.hidden = true;
        closeTimer = null;
      }, 280);
    }

    toggle.addEventListener("click", event => {
      event.stopPropagation();
      if (menu.hidden) openMenu();
      else closeMenu();
    });

    menu.addEventListener("click", event => {
      if (event.target.closest("a")) closeMenu();
      event.stopPropagation();
    });

    document.addEventListener("click", event => {
      if (!menu.hidden && !menu.contains(event.target) && event.target !== toggle) {
        closeMenu();
      }
    });

    document.addEventListener("keydown", event => {
      if (event.key === "Escape" && !menu.hidden) {
        closeMenu();
        toggle.focus();
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initializeDashboardMenu, { once: true });
  } else {
    initializeDashboardMenu();
  }
})();
