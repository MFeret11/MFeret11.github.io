// The lights fader: one slide dimmer for the whole page, like the basement theater.
// 100 is lights up ("Daily Driver"), 0 is movie mode. The inline script in each
// <head> defines setLights() and applies the saved level before first paint;
// this wires up the slider, saves the level, and fires "themechange" when the
// page crosses from light to dark or back.
(function () {
  var root = document.documentElement;
  var input = document.querySelector(".lights input");
  if (!input || !window.setLights) return;
  var label = document.querySelector(".lights-label");

  var level = 100;
  try {
    var saved = localStorage.getItem("lights");
    if (saved !== null && !isNaN(+saved)) level = +saved;
    else level = root.dataset.theme === "dark" ? 0 : 100;
  } catch (e) {
    level = root.dataset.theme === "dark" ? 0 : 100;
  }

  function describe(v) {
    return v === 0 ? "Movie mode" : "Lights " + v + "%";
  }

  function show(v) {
    input.value = v;
    input.setAttribute("aria-valuetext", describe(v));
    if (label) label.textContent = describe(v);
  }

  input.addEventListener("input", function () {
    var v = +input.value;
    var before = root.dataset.theme;
    setLights(v);
    show(v);
    try {
      localStorage.setItem("lights", String(v));
      localStorage.setItem("theme", root.dataset.theme); // WeatherTunes reads this
    } catch (e) {
      /* private mode: the level just won't persist */
    }
    if (root.dataset.theme !== before) {
      document.dispatchEvent(new CustomEvent("themechange", { detail: root.dataset.theme }));
    }
  });

  show(level);
})();

// Phones: the links sit behind a Menu button, so every page is one tap away.
// Without this script the nav stays a strip you can swipe sideways.
(function () {
  var header = document.querySelector(".site-header");
  var nav = header && header.querySelector(".site-nav");
  if (!nav) return;

  var btn = document.createElement("button");
  btn.type = "button";
  btn.className = "menu-btn";
  btn.setAttribute("aria-expanded", "false");
  nav.id = nav.id || "site-nav";
  btn.setAttribute("aria-controls", nav.id);
  btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span>Menu</span>';
  nav.parentNode.insertBefore(btn, nav);
  header.classList.add("has-menu");

  function set(open) {
    nav.classList.toggle("open", open);
    btn.setAttribute("aria-expanded", String(open));
  }

  btn.addEventListener("click", function () {
    set(!nav.classList.contains("open"));
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && nav.classList.contains("open")) {
      set(false);
      btn.focus();
    }
  });
  document.addEventListener("click", function (e) {
    if (!header.contains(e.target)) set(false);
  });
})();
