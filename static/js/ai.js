/* Mantri ji AI (beta) - chat panel used by the /ai page and the floating button. */
(function () {
  "use strict";
  var FACE = function (n) { return "/static/images/mascot/" + n + ".webp"; };
  var EXAMPLES = [
    "Reduce this PDF to 50 KB",
    "Is PDF ko 100 KB me compress karo",
    "Merge these PDFs and delete page 3",
    "Photo ko 20 KB me karo",
    "Resize photo to 200 x 230 pixels, under 50 KB",
    "Add my signature at the bottom right",
    "Is scan ka Hindi text nikalo",
    "Join my photo and signature",
    "Crop 10 mm from the bottom",
    "इस PDF के पेज 2 और 3 हटाओ"
  ];
  var BUTTONS = [
    ["PDF under 100 KB", "compress to 100 kb"], ["PDF under 200 KB", "compress to 200 kb"],
    ["Photo under 50 KB", "compress to 50 kb"], ["Photo under 20 KB", "compress to 20 kb"],
    ["Lock PDF", "lock this pdf"], ["Unlock PDF", "unlock this pdf"], ["Make scan searchable", "make scan searchable"]
  ];
  var WAIT_LINES = ["Mantri ji is on it...", "Files check ho rahi hain...", "Almost there...", "Thoda sabr, kaam chal raha hai..."];
  var DONE_LINES = ["Kaam ho gaya, ab party karo!", "Done! Mantri ji ne kar diya.", "Ho gaya! Download kar lijiye."];

  function h(tag, attrs, kids) {
    var e = document.createElement(tag);
    for (var k in (attrs || {})) {
      if (k === "class") e.className = attrs[k];
      else if (k === "text") e.textContent = attrs[k];
      else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), attrs[k]);
      else e.setAttribute(k, attrs[k]);
    }
    (kids || []).forEach(function (c) { if (c) e.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return e;
  }
  function rand(a) { return a[Math.floor(Math.random() * a.length)]; }
  function fmtSize(b) { return b >= 1048576 ? (b / 1048576).toFixed(2) + " MB" : Math.max(1, Math.round(b / 1024)) + " KB"; }

  function mount(root, opts) {
    opts = opts || {};
    var runsPerDay = parseInt(opts.runs || "10", 10);
    var S = { token: "", files: [], picked: [], steps: [], say: "", busy: false, runsLeft: null, mode: "idle", rec: null };

    var face = h("img", { class: "mai-face", src: FACE("happy"), alt: "Mantri ji", width: 56, height: 56 });
    var bubble = h("div", { class: "mai-say", "aria-live": "polite" });
    var head = h("div", { class: "mai-head" }, [
      face,
      h("div", { class: "mai-title" }, [h("strong", { text: "Mantri ji AI" }), h("em", { class: "mai-beta", text: "Beta" }), bubble])
    ]);
    if (opts.onClose) head.appendChild(h("button", { class: "mai-x", type: "button", "aria-label": "Close", text: "\u00d7", onclick: opts.onClose }));

    var body = h("div", { class: "mai-body" });
    var foot = h("div", { class: "mai-foot" });
    root.appendChild(h("div", { class: "mai-chat" }, [head, body, foot]));

    function setFace(n) { face.src = FACE(n); }
    function say(t, f) { bubble.textContent = t; if (f) setFace(f); }
    function counter() {
      if (S.runsLeft === null) return "";
      return S.runsLeft + " of " + runsPerDay + " requests left today";
    }

    /* ---------- screens ---------- */
    var fileInput = h("input", { type: "file", multiple: "", hidden: "", accept: ".pdf,.jpg,.jpeg,.png,.webp,.doc,.docx,.xls,.xlsx,.ppt,.pptx" });
    fileInput.addEventListener("change", function () { addPicked(fileInput.files); fileInput.value = ""; });
    var textarea = h("textarea", { class: "mai-text", rows: 3, maxlength: 500, placeholder: "Type what you want, e.g. \"Reduce to 50 KB\"" });

    function addPicked(list) {
      var total = S.files.length + S.picked.length;
      Array.prototype.forEach.call(list, function (f) {
        if (total >= 3) { say("Up to 3 files at a time, please.", "angry"); return; }
        if (f.size > 25 * 1024 * 1024) { say(f.name + " is over 25 MB.", "sad"); return; }
        S.picked.push(f); total++;
      });
      renderIdle();
    }

    function micButton() {
      var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SR) return null;
      var lang = h("select", { class: "mai-lang", "aria-label": "Voice language" }, [
        h("option", { value: "en-IN", text: "EN" }), h("option", { value: "hi-IN", text: "\u0939\u093f" })
      ]);
      var btn = h("button", { type: "button", class: "mai-mic", title: "Speak", "aria-label": "Speak your request", text: "\ud83c\udfa4" });
      btn.addEventListener("click", function () {
        if (S.rec) { S.rec.stop(); return; }
        var r = new SR(); r.lang = lang.value; r.interimResults = false; r.maxAlternatives = 1;
        r.onresult = function (ev) { textarea.value = (textarea.value + " " + ev.results[0][0].transcript).trim().slice(0, 500); };
        r.onend = function () { S.rec = null; btn.classList.remove("on"); };
        r.onerror = function () { S.rec = null; btn.classList.remove("on"); say("Mic did not work. You can type instead.", "sad"); };
        S.rec = r; btn.classList.add("on"); r.start();
      });
      return h("span", { class: "mai-voice" }, [btn, lang]);
    }

    function fileChips(list, removable) {
      return h("div", { class: "mai-files" }, list.map(function (f, i) {
        var chip = h("span", { class: "mai-chip" }, [f.name + (f.pages ? " \u00b7 " + f.pages + "p" : "")]);
        if (removable) chip.appendChild(h("button", { type: "button", "aria-label": "Remove " + f.name, text: "\u00d7", onclick: function () { S.picked.splice(i, 1); renderIdle(); } }));
        return chip;
      }));
    }

    function renderIdle(keepText) {
      S.mode = "idle";
      var t = keepText === false ? "" : textarea.value;
      body.innerHTML = ""; foot.innerHTML = "";
      var all = S.files.map(function (f) { return { name: f.name, pages: f.pages }; }).concat(S.picked.map(function (f) { return { name: f.name }; }));
      var drop = h("div", { class: "mai-drop", tabindex: 0, role: "button", onclick: function () { fileInput.click(); } }, [
        h("strong", { text: all.length ? "Add more files" : "Choose files or drop them here" }),
        h("small", { text: "PDF, JPG/PNG, Word, Excel, PowerPoint \u00b7 up to 3 files" })
      ]);
      drop.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fileInput.click(); } });
      ["dragover", "dragenter"].forEach(function (n) { drop.addEventListener(n, function (e) { e.preventDefault(); drop.classList.add("over"); }); });
      ["dragleave", "drop"].forEach(function (n) { drop.addEventListener(n, function (e) { e.preventDefault(); drop.classList.remove("over"); }); });
      drop.addEventListener("drop", function (e) { addPicked(e.dataTransfer.files); });
      body.appendChild(drop);
      if (S.files.length) body.appendChild(fileChips(S.files, false));
      if (S.picked.length) body.appendChild(fileChips(S.picked, true));
      body.appendChild(fileInput);
      textarea.value = t;
      var row = h("div", { class: "mai-inrow" }, [textarea]);
      var mic = micButton(); if (mic) row.appendChild(mic);
      body.appendChild(row);
      body.appendChild(h("div", { class: "mai-sub", text: "One tap" }));
      body.appendChild(h("div", { class: "mai-ex mai-quick" }, BUTTONS.map(function (b) {
        return h("button", { type: "button", text: b[0], onclick: function () { textarea.value = b[1]; submitPlan(); } });
      })));
      body.appendChild(h("div", { class: "mai-sub", text: "Or type, for example" }));
      var ex = h("div", { class: "mai-ex" }, EXAMPLES.map(function (x) {
        return h("button", { type: "button", text: x, onclick: function () { textarea.value = x; textarea.focus(); } });
      }));
      body.appendChild(ex);
      foot.appendChild(h("button", { class: "mai-go", type: "button", text: "Make a plan", onclick: submitPlan }));
      if (S.token) foot.appendChild(h("button", { class: "mai-ghost", type: "button", text: "Start over", onclick: reset }));
      foot.appendChild(h("small", { class: "mai-left", text: counter() }));
      if (!bubble.textContent) say("Upload your file and tell me what to do. I will show the plan first.", "happy");
    }

    function renderPlan() {
      S.mode = "plan";
      textarea.placeholder = "Type what you want, e.g. \"Reduce to 50 KB\"";
      body.innerHTML = ""; foot.innerHTML = "";
      body.appendChild(h("div", { class: "mai-sub", text: "My plan" }));
      var list = h("ol", { class: "mai-steps" });
      S.steps.forEach(function (st, i) {
        var li = h("li", {}, [h("span", { text: st.label })]);
        var ctl = h("span", { class: "mai-sctl" });
        if (i > 0) ctl.appendChild(h("button", { type: "button", "aria-label": "Move up", text: "\u2191", onclick: function () { move(i, -1); } }));
        if (i < S.steps.length - 1) ctl.appendChild(h("button", { type: "button", "aria-label": "Move down", text: "\u2193", onclick: function () { move(i, 1); } }));
        ctl.appendChild(h("button", { type: "button", "aria-label": "Remove step", text: "\u00d7", onclick: function () { S.steps.splice(i, 1); S.steps.length ? renderPlan() : renderIdle(); } }));
        li.appendChild(ctl); list.appendChild(li);
      });
      body.appendChild(list);
      S.pw = {};
      S.steps.forEach(function (st, i) {
        if (st.op !== "lock" && st.op !== "unlock") return;
        var one = h("input", { type: "password", class: "mai-pw", maxlength: 100, autocomplete: "off",
          placeholder: st.op === "lock" ? "Choose a password" : "Current password of the PDF", "aria-label": "Password" });
        var two = st.op === "lock" ? h("input", { type: "password", class: "mai-pw", maxlength: 100, autocomplete: "off",
          placeholder: "Type it again", "aria-label": "Repeat password" }) : null;
        S.pw[i] = [one, two];
        body.appendChild(one); if (two) body.appendChild(two);
      });
      if (S.files.length) body.appendChild(fileChips(S.files, false));
      foot.appendChild(h("button", { class: "mai-go", type: "button", text: "Proceed", onclick: runPlan }));
      foot.appendChild(h("button", { class: "mai-ghost", type: "button", text: "Edit instruction", onclick: function () { say("Change your words and I will plan again.", "happy"); renderIdle(); } }));
      foot.appendChild(h("button", { class: "mai-ghost", type: "button", text: "Start over", onclick: reset }));
    }
    function move(i, d) { var t = S.steps[i]; S.steps[i] = S.steps[i + d]; S.steps[i + d] = t; renderPlan(); }

    function renderBusy(lines) {
      S.mode = "busy";
      body.innerHTML = ""; foot.innerHTML = "";
      var line = h("p", { class: "mai-wait", text: lines[0] });
      body.appendChild(h("div", { class: "mai-bar" }, [h("i")]));
      body.appendChild(line);
      var n = 0;
      S.timer = setInterval(function () { n = (n + 1) % lines.length; line.textContent = lines[n]; }, 3000);
      setFace("waiting");
    }
    function endBusy() { clearInterval(S.timer); }

    function renderResult(notes) {
      S.mode = "result";
      body.innerHTML = ""; foot.innerHTML = "";
      S.files.forEach(function (f) {
        body.appendChild(h("a", { class: "mai-dl", href: f.url, download: f.name }, [
          h("span", { text: "\u2b07 " + f.name }), h("small", { text: (f.pages ? f.pages + " pages \u00b7 " : "") + fmtSize(f.size) })
        ]));
      });
      (notes || []).forEach(function (n) { body.appendChild(h("p", { class: "mai-note", text: n })); });
      body.appendChild(h("div", { class: "mai-sub", text: "Want something more done on these results?" }));
      body.appendChild(h("div", { class: "mai-inrow" }, [textarea]));
      textarea.value = ""; textarea.placeholder = "e.g. now add page numbers";
      foot.appendChild(h("button", { class: "mai-go", type: "button", text: "Ask again", onclick: submitPlan }));
      foot.appendChild(h("button", { class: "mai-ghost", type: "button", text: "Start over", onclick: reset }));
      foot.appendChild(h("small", { class: "mai-left", text: counter() }));
      say(rand(DONE_LINES), "party");
    }

    function reset() {
      S.token = ""; S.files = []; S.picked = []; S.steps = []; textarea.value = "";
      textarea.placeholder = "Type what you want, e.g. \"Reduce to 50 KB\"";
      bubble.textContent = ""; renderIdle(false);
    }

    /* ---------- talking to the server ---------- */
    function post(url, fd, json) {
      return fetch(url, json ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(json) } : { method: "POST", body: fd })
        .then(function (r) { return r.json().then(function (d) { d._status = r.status; return d; }, function () { return { error: "Something went wrong. Please try again.", _status: r.status }; }); });
    }

    function submitPlan() {
      var text = textarea.value.trim();
      if (!S.files.length && !S.picked.length) { say("Please add a file first.", "angry"); return; }
      if (text.length < 3) { say("Type what you want me to do.", "angry"); return; }
      var fd = new FormData();
      fd.append("instruction", text);
      if (S.token) fd.append("token", S.token);
      S.picked.forEach(function (f) { fd.append("files", f, f.name); });
      renderBusy(["Mantri ji is thinking...", "Plan ban raha hai..."]);
      say("Let me see...", "waiting");
      post("/ai/plan", fd).then(function (d) {
        endBusy();
        if (d.runs_left !== undefined) S.runsLeft = d.runs_left;
        if (d.token) S.token = d.token;
        if (d.files) { S.files = d.files; S.picked = []; }
        if (d.error) { say(d.error, "sad"); S.mode === "x"; renderIdle(); return; }
        if (!d.ok) {
          say(d.say || "I could not do that.", "sad");
          textarea.value = ""; textarea.placeholder = "Type your answer here";
          renderIdle(); return;
        }
        S.steps = d.steps; say(d.say || "Here is my plan. Shall I proceed?", "cool"); renderPlan();
      }).catch(function () { endBusy(); say("No connection. Please try again.", "sad"); renderIdle(); });
    }

    function runPlan() {
      var passwords = {};
      for (var k in (S.pw || {})) {
        var one = S.pw[k][0], two = S.pw[k][1];
        if (!one.value) { say("Please type the password first.", "angry"); return; }
        if (two && two.value !== one.value) { say("The two passwords are not the same.", "angry"); return; }
        passwords[k] = one.value;
      }
      renderBusy(WAIT_LINES);
      post("/ai/run", null, { token: S.token, steps: S.steps.map(function (s) { return { op: s.op, args: s.args }; }), passwords: passwords }).then(function (d) {
        endBusy();
        if (d.runs_left !== undefined) S.runsLeft = d.runs_left;
        if (d.error) { say(d.error, "sad"); renderPlan(); return; }
        S.files = d.files; S.steps = []; renderResult(d.notes);
      }).catch(function () { endBusy(); say("The connection dropped. Please try again.", "sad"); renderPlan(); });
    }

    renderIdle();
    return { say: say };
  }

  /* ---------- floating button ---------- */
  function floating(root) {
    var isHome = root.getAttribute("data-home") === "1";
    var runs = root.getAttribute("data-runs");
    var wide = window.matchMedia("(min-width: 900px)").matches;
    var panel = h("div", { class: "mai-panel", hidden: "" });
    var launcher = h("button", { class: "mai-launch", type: "button", "aria-label": "Ask AI Mantri ji" }, [
      h("img", { src: FACE("happy"), alt: "", width: 44, height: 44 }),
      h("span", { class: "mai-lab", text: "Ask AI Mantri ji" })
    ]);
    var card = h("div", { class: "mai-card", hidden: "" }, [
      h("img", { src: FACE("cool"), alt: "", width: 64, height: 64 }),
      h("div", {}, [h("strong", { text: "Ask AI Mantri ji" }), h("em", { class: "mai-beta", text: "Beta" }),
        h("p", { text: "Tell me what to do with your PDF. \"Reduce to 50 KB\", \"merge and delete page 3\"..." })]),
      h("button", { class: "mai-go", type: "button", text: "Try it", onclick: open }),
      h("button", { class: "mai-x", type: "button", "aria-label": "Hide", text: "\u00d7", onclick: function () { collapse(true); } })
    ]);
    var mounted = false;
    function open() {
      if (!mounted) { mount(panel, { runs: runs, onClose: close }); mounted = true; }
      panel.hidden = false; launcher.hidden = true; card.hidden = true; root.classList.add("open");
    }
    function close() { panel.hidden = true; launcher.hidden = false; root.classList.remove("open"); }
    var dismissed = false;
    function collapse(user) { card.hidden = true; if (user) dismissed = true; }
    launcher.addEventListener("click", open);
    root.appendChild(card); root.appendChild(launcher); root.appendChild(panel);
    // Big card only on the homepage on large screens, and it never covers the page on phones.
    if (isHome && wide) {
      card.hidden = false;
      window.addEventListener("scroll", function () { if (window.scrollY > 160) collapse(false); }, { passive: true });
    }
  }

  function init() {
    var page = document.getElementById("mai-page");
    if (page) { mount(page, { runs: page.getAttribute("data-runs") }); return; }
    var root = document.getElementById("mai-root");
    if (root) floating(root);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
  window.MantriAI = { mount: mount };
})();
