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
  var imgEl = null;
  var noteEl = null;
  var timers = [];
  var doneShowing = false;
  var doneTimer = null;

  // Short "it worked" lines, shown with a happy face for a moment.
  var DONE_LINES = [
    "Kaam ho gaya, ab party karo!",
    "Ho gaya! Mantri ji ki taraf se badhai.",
    "File taiyaar hai, download shuru!",
    "Ek dum fit! Ab form bharo.",
    "Mission successful, Mantri ji approved!",
    "Tension khatam, file hazir!"
  ];
  var DONE_FACES = ["party", "cool", "happy"];
  var facesBase = mascotSrc ? mascotSrc.replace(/mascot\.webp.*$/, "mascot/") : "";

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
      imgEl = img;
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
    noteEl = note;

    overlay.appendChild(card);
    document.body.appendChild(overlay);
  }

  function show(line) {
    build();
    clearTimeout(doneTimer);
    doneShowing = false;
    if (imgEl && mascotSrc) { imgEl.src = mascotSrc; imgEl.width = 130; imgEl.height = 130; }
    if (noteEl) noteEl.style.display = "";
    lineEl.textContent = line || lineText;
    overlay.classList.add("is-open");
  }

  function hide() {
    if (doneShowing) return;           // let the "done" message finish first
    timers.forEach(clearInterval);
    timers = [];
    if (overlay) overlay.classList.remove("is-open");
  }

  // The file is on its way: say so with a happy face for a couple of seconds.
  function done() {
    if (!overlay || !overlay.classList.contains("is-open") || !facesBase) { hide(); return; }
    timers.forEach(clearInterval);
    timers = [];
    doneShowing = true;
    var face = DONE_FACES[Math.floor(Math.random() * DONE_FACES.length)];
    if (imgEl) { imgEl.src = facesBase + face + ".webp"; imgEl.width = 130; imgEl.height = 135; }
    lineEl.textContent = DONE_LINES[Math.floor(Math.random() * DONE_LINES.length)];
    if (noteEl) noteEl.style.display = "none";
    doneTimer = setTimeout(function () {
      doneShowing = false;
      hide();
    }, 2500);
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
      var match = document.cookie.match(new RegExp("pjp_done=" + token + "(ok)?(?:;|$)"));
      var answered = !!match;
      var tooLong = Date.now() - started > 10 * 60 * 1000;
      if (answered || tooLong) {
        clearTimeout(timer);
        clearInterval(timer);
        clearCookie();
        if (match && match[1]) done(); else hide();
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

  window.Mantri = { show: show, hide: hide, done: done };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", hookForms);
  } else {
    hookForms();
  }
})();


/*
 * Drag-and-drop for upload boxes: drop a file anywhere on the box that holds a
 * visible file input. Works with the normal "choose file" button too.
 */
(function () {
  "use strict";

  function accepts(input, file) {
    var acc = (input.getAttribute("accept") || "").toLowerCase().split(",").map(function (x) { return x.trim(); }).filter(Boolean);
    if (!acc.length) return true;
    var name = file.name.toLowerCase(), type = (file.type || "").toLowerCase();
    return acc.some(function (a) {
      if (a.charAt(0) === ".") return name.slice(-a.length) === a;
      if (a.slice(-2) === "/*") return type.indexOf(a.slice(0, -1)) === 0;
      return type === a;
    });
  }

  function setup(input) {
    if (input.type !== "file" || !input.form) return;
    if (input.style.display === "none" || input.hidden) return;
    var box = input.closest(".upload-area, .upload-box, .dropzone") || input.parentElement;
    if (!box || box.dataset.pjpDrop) return;
    box.dataset.pjpDrop = "1";

    var hint = document.createElement("div");
    hint.className = "pjp-drop-hint";
    hint.textContent = input.multiple ? "You can also drag and drop your files here" : "You can also drag and drop your file here";
    box.appendChild(hint);

    ["dragenter", "dragover"].forEach(function (ev) {
      box.addEventListener(ev, function (e) { e.preventDefault(); box.classList.add("pjp-drag"); });
    });
    ["dragleave", "drop"].forEach(function (ev) {
      box.addEventListener(ev, function () { box.classList.remove("pjp-drag"); });
    });
    box.addEventListener("drop", function (e) {
      e.preventDefault();
      var files = Array.prototype.slice.call((e.dataTransfer && e.dataTransfer.files) || []);
      files = files.filter(function (f) { return accepts(input, f); });
      if (!files.length) { hint.textContent = "That file type is not supported here."; return; }
      if (!input.multiple) files = files.slice(0, 1);
      try {
        var dt = new DataTransfer();
        files.forEach(function (f) { dt.items.add(f); });
        input.files = dt.files;
        input.dispatchEvent(new Event("change", { bubbles: true }));
        hint.textContent = files.length === 1 ? "Selected: " + files[0].name : files.length + " files selected";
      } catch (err) { /* old browser: the normal button still works */ }
    });
  }

  function init() {
    Array.prototype.forEach.call(document.querySelectorAll('input[type="file"]'), setup);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
