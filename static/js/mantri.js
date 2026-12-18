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
  var mascotSrc = banner ? banner.getAttribute("data-mascot") : "/static/images/mascot.webp?v=6";
  var overlay = null;
  var lineEl = null;
  var imgEl = null;
  var noteEl = null;
  var fileEl = null;
  var actionsEl = null;
  var timers = [];
  var holding = false;      // a result / message is on screen: keep it open
  var doneTimer = null;

  // Shown when the person clicks Download.
  var DONE_LINES = [
    "Kaam ho gaya, ab party karo!",
    "File taiyaar hai, download shuru!",
    "Ye hai woh Mantri ji jo sach mein kaam karta hai!",
    "Ho gaya! Mantri ji ki taraf se badhai.",
    "Vaada nahi kiya, seedha kaam kiya!",
    "Na bhashan, na intezaar - file hazir!",
    "Mantri ji ne kaam kar diya, ab aapki baari!",
    "Janta ka kaam, Janta ke liye, bilkul free!",
    "Mission successful, Mantri ji approved!",
    "Tension khatam, file hazir. Chai peeke aao!"
  ];
  // Shown on the result card, before the click.
  var READY_LINES = [
    "File taiyaar hai!",
    "Mantri ji ne file hazir kar di!",
    "Kaam khatam - ab download dabaiye!",
    "Aapki file taiyaar, Mantri ji ki guarantee!"
  ];
  var DONE_FACES = ["party", "cool", "happy"];
  var facesBase = mascotSrc ? mascotSrc.replace(/mascot\.webp.*$/, "mascot/") : "";

  function pick(list) {
    return list[Math.floor(Math.random() * list.length)];
  }

  function setFace(name, size) {
    if (!imgEl || !facesBase) return;
    imgEl.src = facesBase + name + ".webp";
    imgEl.width = 130;
    imgEl.height = size || 135;
  }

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

    fileEl = document.createElement("p");
    fileEl.className = "mantri-file";
    fileEl.style.display = "none";
    card.appendChild(fileEl);

    actionsEl = document.createElement("div");
    actionsEl.className = "mantri-actions";
    actionsEl.style.display = "none";
    card.appendChild(actionsEl);

    overlay.appendChild(card);
    document.body.appendChild(overlay);
  }

  function resetCard() {
    clearTimeout(doneTimer);
    holding = false;
    if (imgEl && mascotSrc) { imgEl.src = mascotSrc; imgEl.width = 130; imgEl.height = 130; }
    if (noteEl) noteEl.style.display = "";
    if (fileEl) fileEl.style.display = "none";
    if (actionsEl) { actionsEl.style.display = "none"; actionsEl.innerHTML = ""; }
  }

  function show(line) {
    build();
    resetCard();
    lineEl.textContent = line || lineText;
    overlay.classList.add("is-open");
  }

  function hide() {
    if (holding) return;           // a result or message is waiting for the person
    timers.forEach(clearInterval);
    timers = [];
    if (overlay) overlay.classList.remove("is-open");
  }

  function closeCard() {
    holding = false;
    clearTimeout(doneTimer);
    hide();
  }

  function button(text, className, href, download) {
    var el = document.createElement(href ? "a" : "button");
    el.className = className;
    el.textContent = text;
    if (href) { el.href = href; if (download) el.setAttribute("download", download); }
    else { el.type = "button"; }
    return el;
  }

  function sizeText(bytes) {
    if (bytes >= 1024 * 1024) return (bytes / 1048576).toFixed(1) + " MB";
    return Math.max(1, Math.round(bytes / 1024)) + " KB";
  }

  // The happy face + a random slogan, then close by itself.
  function celebrate(againHref, againName) {
    build();
    timers.forEach(clearInterval);
    timers = [];
    clearTimeout(doneTimer);
    holding = true;
    setFace(pick(DONE_FACES));
    lineEl.textContent = pick(DONE_LINES);
    noteEl.style.display = "none";
    fileEl.style.display = "none";
    actionsEl.innerHTML = "";
    if (againHref) {
      actionsEl.appendChild(button("Download did not start? Click here", "mantri-link", againHref, againName));
      actionsEl.style.display = "";
    } else {
      actionsEl.style.display = "none";
    }
    overlay.classList.add("is-open");
    doneTimer = setTimeout(closeCard, againHref ? 6000 : 3500);
  }

  // The file is ready: show it with a Download button. The slogan appears
  // when the person clicks the button.
  function offer(blob, filename) {
    build();
    timers.forEach(clearInterval);
    timers = [];
    clearTimeout(doneTimer);
    var url = URL.createObjectURL(blob);
    var name = filename || "file";
    holding = true;
    setFace("happy");
    lineEl.textContent = pick(READY_LINES);
    noteEl.style.display = "none";
    fileEl.textContent = name + "  -  " + sizeText(blob.size);
    fileEl.style.display = "";
    actionsEl.innerHTML = "";
    var dl = button("Download", "mantri-btn", url, name);
    dl.addEventListener("click", function () {
      setTimeout(function () { celebrate(url, name); }, 200);
      setTimeout(function () { try { URL.revokeObjectURL(url); } catch (e) {} }, 10 * 60 * 1000);
    });
    var close = button("Close", "mantri-link");
    close.addEventListener("click", function () {
      closeCard();
      try { URL.revokeObjectURL(url); } catch (e) {}
    });
    actionsEl.appendChild(dl);
    actionsEl.appendChild(close);
    actionsEl.style.display = "";
    overlay.classList.add("is-open");
  }

  // Something went wrong: a sad face and the message, with a Close button.
  function fail(message, status) {
    build();
    timers.forEach(clearInterval);
    timers = [];
    clearTimeout(doneTimer);
    holding = true;
    setFace(status === 429 ? "waiting" : "sad");
    lineEl.textContent = message || "Something went wrong. Please try again.";
    noteEl.style.display = "none";
    fileEl.style.display = "none";
    actionsEl.innerHTML = "";
    var close = button("Close", "mantri-btn");
    close.addEventListener("click", closeCard);
    actionsEl.appendChild(close);
    actionsEl.style.display = "";
    overlay.classList.add("is-open");
  }

  // Older callers: the file is already on its way.
  function done() {
    if (!overlay || !overlay.classList.contains("is-open")) { hide(); return; }
    celebrate();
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

  function fileNameFrom(disposition) {
    var star = /filename\*=UTF-8''([^;]+)/i.exec(disposition || "");
    if (star) { try { return decodeURIComponent(star[1].replace(/"/g, "")); } catch (e) {} }
    var plain = /filename="?([^";]+)"?/i.exec(disposition || "");
    return plain ? plain[1] : "file";
  }

  // Upload with fetch(), then show the result card instead of downloading
  // straight away.
  function submitWithFetch(form) {
    show();
    fetch(form.action, { method: "POST", body: new FormData(form) })
      .then(function (res) {
        var disposition = res.headers.get("Content-Disposition") || "";
        if (res.ok && /attachment/i.test(disposition)) {
          return res.blob().then(function (blob) {
            offer(blob, fileNameFrom(disposition));
          });
        }
        return res.text().then(function (text) {
          var message = "";
          try { message = JSON.parse(text).error || ""; } catch (e) {}
          if (!message && text && text.length < 400 && text.charAt(0) !== "<") message = text;
          fail(message, res.status);
        });
      })
      .catch(function () {
        fail("Connection problem. Please check your internet and try again.");
      });
  }

  function hookForms() {
    var forms = document.querySelectorAll("form");
    Array.prototype.forEach.call(forms, function (form) {
      var posts = (form.getAttribute("method") || "").toLowerCase() === "post";
      var uploads = /multipart/i.test(form.getAttribute("enctype") || "");
      if (!posts || !uploads) return;

      // Compress PDF has its own result page (sizes + download link).
      var ownPage = /\/compress\/?$/.test(form.getAttribute("action") || "");

      form.addEventListener("submit", function (event) {
        if (!ownPage && window.fetch && window.FormData) {
          event.preventDefault();
          submitWithFetch(form);
          return;
        }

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

  window.Mantri = { show: show, hide: hide, done: done, offer: offer, fail: fail, celebrate: celebrate };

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
