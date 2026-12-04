/*
 * PDF Mantri ji loading screen.
 *
 *  - Forms that upload a file and download the result (Merge, Split, Compress,
 *    JPG to PDF, Word to PDF, ...) are hooked automatically. The page does not
 *    reload when the file is downloaded, so the server sets a short-lived
 *    cookie (pjp_done=<token>) when it responds and we watch for it.
 *  - Tools that use fetch() call Mantri.show() before the request and
 *    Mantri.hide() when it finishes.
 */
(function () {
  "use strict";

  var banner = document.querySelector(".mantri[data-loading]");
  var DEFAULT_LINE = "Mantri ji is working on your file...";
  var lineText = banner ? banner.getAttribute("data-loading") : DEFAULT_LINE;
  var mascotSrc = banner ? banner.getAttribute("data-mascot") : "";
  var overlay = null;
  var lineEl = null;
  var timers = [];

  function build() {
    if (overlay) return;

    overlay = document.createElement("div");
    overlay.className = "mantri-loading";
    overlay.setAttribute("role", "status");
    overlay.setAttribute("aria-live", "polite");

    var card = document.createElement("div");
    card.className = "mantri-loading-card";

    if (mascotSrc) {
      var img = document.createElement("img");
      img.src = mascotSrc;
      img.alt = "";
      img.width = 130;
      img.height = 130;
      card.appendChild(img);
    }

    lineEl = document.createElement("p");
    lineEl.className = "mantri-loading-line";
    card.appendChild(lineEl);

    var note = document.createElement("p");
    note.className = "mantri-loading-note";
    note.appendChild(document.createTextNode("Please wait"));
    var dots = document.createElement("span");
    dots.className = "mantri-dots";
    dots.innerHTML = "<span>.</span><span>.</span><span>.</span>";
    note.appendChild(dots);
    card.appendChild(note);

    overlay.appendChild(card);
    document.body.appendChild(overlay);
  }

  function show(line) {
    build();
    lineEl.textContent = line || lineText;
    overlay.classList.add("is-open");
  }

  function hide() {
    timers.forEach(clearInterval);
    timers = [];
    if (overlay) overlay.classList.remove("is-open");
  }

  function newToken() {
    return Math.random().toString(36).slice(2, 10) + Date.now().toString(36);
  }

  function clearCookie() {
    document.cookie = "pjp_done=; Max-Age=0; path=/";
  }

  // Wait until the server answers (cookie appears), then close the screen.
  function watchForAnswer(token) {
    var started = Date.now();
    var timer = setInterval(function () {
      var answered = document.cookie.indexOf("pjp_done=" + token) !== -1;
      var tooLong = Date.now() - started > 10 * 60 * 1000;
      if (answered || tooLong) {
        clearCookie();
        hide();
      }
    }, 400);
    timers.push(timer);
  }

  function hookForms() {
    var forms = document.querySelectorAll("form");
    Array.prototype.forEach.call(forms, function (form) {
      var posts = (form.getAttribute("method") || "").toLowerCase() === "post";
      var uploads = /multipart/i.test(form.getAttribute("enctype") || "");
      if (!posts || !uploads) return;

      form.addEventListener("submit", function (event) {
        var token = newToken();

        var field = form.querySelector('input[name="pjp_token"]');
        if (!field) {
          field = document.createElement("input");
          field.type = "hidden";
          field.name = "pjp_token";
          form.appendChild(field);
        }
        field.value = token;

        // Other handlers may still cancel the submit (for example a failed
        // check), so look again once they have all run.
        setTimeout(function () {
          if (event.defaultPrevented) return;
          show();
          watchForAnswer(token);
        }, 0);
      });
    });
  }

  // Coming back with the browser's Back button must not show a stuck screen.
  window.addEventListener("pageshow", function (event) {
    if (event.persisted) hide();
  });

  window.Mantri = { show: show, hide: hide };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", hookForms);
  } else {
    hookForms();
  }
})();
