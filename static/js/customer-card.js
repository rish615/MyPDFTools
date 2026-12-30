(function () {
  // Everything stays in this browser. Nothing is sent to the server.
  var KEY = 'arzi-cards', OLD = 'arzi-card';
  var $ = function (id) { return document.getElementById(id); };
  var fields = document.querySelectorAll('[data-k]'), msg = $('cc-msg');
  var list = $('cc-list'), search = $('cc-search');
  var cards = [], current = newId(), broken = false;

  function newId() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 7); }
  function values() {
    var o = {};
    fields.forEach(function (f) { if (f.value) o[f.dataset.k] = f.value; });
    var x = {};
    document.querySelectorAll('[data-x]').forEach(function (f) { if (f.value) x[f.dataset.x] = f.value; });
    if (Object.keys(x).length) o.extra = x;
    return o;
  }
  // Re-read before every change, so a second open tab does not wipe cards.
  function load() {
    var raw = localStorage.getItem(KEY);
    if (raw === null) return [];
    var a = JSON.parse(raw);
    if (!Array.isArray(a)) throw new Error('bad');
    return a;
  }
  function write(a) {
    cards = a;
    if (broken) return;
    try { localStorage.setItem(KEY, JSON.stringify(a)); }
    catch (e) { msg.textContent = 'Could not save. Download a backup now.'; }
  }
  function fresh() {
    if (broken) return cards;
    try { return load(); } catch (e) { return cards; }
  }
  // Answers to questions that have no box of their own on the card.
  function addExtra(question, answer) {
    var all = document.querySelectorAll('[data-x]');
    for (var i = 0; i < all.length; i++) if (all[i].dataset.x === question) { all[i].value = answer; return; }
    var row = document.createElement('div'), l = document.createElement('label'), f = document.createElement('input'), b = document.createElement('button');
    row.className = 'cc-row';
    l.textContent = question; f.id = 'cc-x' + all.length; l.htmlFor = f.id;
    f.dataset.x = question; f.value = answer; f.autocomplete = 'off';
    b.type = 'button'; b.textContent = 'Copy';
    f.addEventListener('input', store);
    wireCopy(b);
    row.appendChild(l); row.appendChild(f); row.appendChild(b);
    $('cc-extra').appendChild(row);
    $('cc-extra-box').hidden = false;
  }
  function find(a, id) {
    for (var i = 0; i < a.length; i++) if (a[i].id === id) return i;
    return -1;
  }
  function label(d) {
    return (d.name || 'No name') + (d.mobile ? ' · ' + d.mobile : '');
  }
  function draw() {
    var q = search.value.trim().toLowerCase();
    list.textContent = '';
    if (find(cards, current) < 0) list.add(new Option('New card', current));
    cards.forEach(function (c) {
      var text = label(c.data);
      if (c.id === current || text.toLowerCase().indexOf(q) >= 0) list.add(new Option(text, c.id));
    });
    list.value = current;
    $('cc-count').textContent = cards.length;
  }
  function show(id) {
    current = id;
    var i = find(cards, id), d = i < 0 ? {} : cards[i].data;
    fields.forEach(function (f) { f.value = d[f.dataset.k] || ''; });
    $('cc-extra').textContent = '';
    $('cc-extra-box').hidden = true;
    Object.keys(d.extra || {}).forEach(function (q) { addExtra(q, d.extra[q]); });
    draw();
  }
  function store() {
    var a = fresh(), i = find(a, current), d = values();
    if (!Object.keys(d).length) { if (i >= 0) a.splice(i, 1); }
    else if (i < 0) a.push({ id: current, data: d });
    else a[i].data = d;
    write(a);
    draw();
  }

  try {
    cards = load();
    var old = JSON.parse(localStorage.getItem(OLD));
    if (old) {
      cards.push({ id: newId(), data: old });
      write(cards);
      localStorage.removeItem(OLD);
    }
  } catch (e) {
    broken = true;
    msg.textContent = 'This browser cannot save cards. Copy still works.';
  }
  show(cards.length ? cards[cards.length - 1].id : current);

  fields.forEach(function (f) { f.addEventListener('input', store); f.addEventListener('change', store); });
  list.addEventListener('change', function () { show(list.value); });
  search.addEventListener('input', function () {
    var q = search.value.trim().toLowerCase();
    var hit = q && cards.filter(function (c) { return label(c.data).toLowerCase().indexOf(q) >= 0; });
    if (hit && hit.length === 1) show(hit[0].id); else draw();
  });
  $('cc-new').addEventListener('click', function () {
    search.value = '';
    show(newId());
    msg.textContent = 'New card. Start typing.';
    $('cc-name').focus();
  });
  $('cc-delete').addEventListener('click', function () {
    if (!confirm('Delete the card of ' + label(values()) + '?')) return;
    var a = fresh(), i = find(a, current);
    if (i >= 0) a.splice(i, 1);
    write(a);
    search.value = '';
    show(a.length ? a[a.length - 1].id : newId());
    msg.textContent = 'Card deleted.';
  });
  $('cc-wipe').addEventListener('click', function () {
    if (!confirm('Delete ALL saved cards from this browser?')) return;
    broken = false;
    write([]);
    search.value = '';
    show(newId());
    msg.textContent = 'All cards deleted.';
  });
  $('cc-backup').addEventListener('click', function () {
    var a = fresh();
    if (!a.length) { msg.textContent = 'There are no cards to back up.'; return; }
    var link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([JSON.stringify(a)], { type: 'application/json' }));
    link.download = 'arzipilot-cards-backup.json';
    document.body.appendChild(link); link.click(); link.remove();
    msg.textContent = 'Backup of ' + a.length + ' cards downloaded.';
  });
  $('cc-restore').addEventListener('click', function () { $('cc-file').click(); });
  $('cc-file').addEventListener('change', function () {
    var file = $('cc-file').files[0];
    if (!file) return;
    var reader = new FileReader();
    reader.onload = function () {
      var n = 0;
      try {
        var a = fresh();
        JSON.parse(reader.result).forEach(function (c) {
          var d = {};
          fields.forEach(function (f) {
            var v = c.data[f.dataset.k];
            if (typeof v === 'string' && v) d[f.dataset.k] = v.slice(0, 300);
          });
          var x = {};
          Object.keys(c.data.extra || {}).slice(0, 50).forEach(function (q) {
            if (typeof c.data.extra[q] === 'string') x[q.slice(0, 120)] = c.data.extra[q].slice(0, 300);
          });
          if (Object.keys(x).length) d.extra = x;
          if (!Object.keys(d).length) return;
          var id = String(c.id), i = find(a, id);
          if (i < 0) { a.push({ id: id, data: d }); n++; }
        });
        write(a);
        show(a.length ? a[a.length - 1].id : newId());
        msg.textContent = n + ' cards restored. Cards already here were kept as they are.';
      } catch (e) { msg.textContent = 'That is not an ArziPilot backup file.'; }
      $('cc-file').value = '';
    };
    reader.readAsText(file);
  });

  function fallback(text) {
    var t = document.createElement('textarea');
    t.value = text; document.body.appendChild(t); t.select();
    var ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
    t.remove();
    return ok;
  }
  // The ArziPilot extension sends new answers this way.
  document.addEventListener('arzi-extra', function (e) {
    try {
      var x = JSON.parse(e.detail);
      Object.keys(x).forEach(function (q) { addExtra(q, String(x[q])); });
      store();
    } catch (err) {}
  });
  function wireCopy(b) {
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
  }
  document.querySelectorAll('.cc-row button').forEach(function (b) { if (!b.closest('#cc-extra')) wireCopy(b); });

})();
