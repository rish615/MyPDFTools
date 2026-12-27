(function () {
  // Everything stays in this browser. Nothing is sent to the server.
  var KEY = 'arzi-card';
  var fields = document.querySelectorAll('[data-k]'), save = document.getElementById('cc-save');
  var msg = document.getElementById('cc-msg');

  function values() {
    var o = {};
    fields.forEach(function (f) { if (f.value) o[f.dataset.k] = f.value; });
    return o;
  }
  function store() {
    try {
      if (save.checked) localStorage.setItem(KEY, JSON.stringify(values()));
      else localStorage.removeItem(KEY);
    } catch (e) { msg.textContent = 'This browser cannot remember the card. Copy still works.'; }
  }

  try {
    var old = JSON.parse(localStorage.getItem(KEY));
    if (old) {
      save.checked = true;
      fields.forEach(function (f) { f.value = old[f.dataset.k] || ''; });
    }
  } catch (e) {}

  fields.forEach(function (f) { f.addEventListener('input', store); f.addEventListener('change', store); });
  save.addEventListener('change', function () {
    store();
    msg.textContent = save.checked ? 'Saved on this device.' : 'Not saved. It will be gone when you close this page.';
  });

  function fallback(text) {
    var t = document.createElement('textarea');
    t.value = text; document.body.appendChild(t); t.select();
    var ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
    t.remove();
    return ok;
  }
  document.querySelectorAll('.cc-row button').forEach(function (b) {
    b.addEventListener('click', function () {
      var text = b.previousElementSibling.value;
      if (!text) { msg.textContent = ''; b.previousElementSibling.focus(); return; }
      function done(ok) {
        b.textContent = ok ? 'Copied ✓' : 'Hold to copy';
        b.classList.toggle('ok', ok);
        setTimeout(function () { b.textContent = 'Copy'; b.classList.remove('ok'); }, 1500);
      }
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(fallback(text)); });
      else done(fallback(text));
    });
  });

  document.getElementById('cc-clear').addEventListener('click', function () {
    if (!confirm('Clear all details on this card?')) return;
    fields.forEach(function (f) { f.value = ''; });
    save.checked = false;
    store();
    msg.textContent = 'Card cleared.';
  });
})();
