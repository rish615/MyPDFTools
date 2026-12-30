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
    if (typeof drawDocs === 'function' && docInputs) drawDocs();
  }
  function store() {
    var a = fresh(), i = find(a, current), d = values();
    if (!Object.keys(d).length) { if (i >= 0) { a.splice(i, 1); putDocs(current, {}).then(drawDocs, function () {}); } }
    else if (i < 0) a.push({ id: current, data: d });
    else a[i].data = d;
    write(a);
    draw();
  }

  // Pictures are too big for localStorage, so they go in the browser's own database.
  var dbp;
  function db(mode, run) {
    dbp = dbp || new Promise(function (ok, no) {
      var r = indexedDB.open('arzi-docs', 1);
      r.onupgradeneeded = function () { r.result.createObjectStore('docs'); };
      r.onsuccess = function () { ok(r.result); };
      r.onerror = function () { no(r.error); };
    });
    return dbp.then(function (d) {
      return new Promise(function (ok, no) {
        var t = d.transaction('docs', mode), req = run(t.objectStore('docs'));
        t.oncomplete = function () { ok(req && req.result); };
        t.onerror = t.onabort = function () { no(t.error); };
      });
    });
  }
  function getDocs(id) { return db('readonly', function (s) { return s.get(id); }).then(function (d) { return d || {}; }); }
  function putDocs(id, d) {
    return db('readwrite', function (s) { return Object.keys(d).length ? s.put(d, id) : s.delete(id); });
  }
  var docInputs = document.querySelectorAll('[data-doc]'), docMsg = $('cc-doc-msg');
  function drawDocs() {
    var id = current;
    function paint(d) {
      if (id !== current) return;
      docInputs.forEach(function (f) {
        var box = f.parentElement, img = box.querySelector('img'), src = d[f.dataset.doc];
        f.value = '';
        img.hidden = box.querySelector('button').hidden = !src;
        if (src) img.src = src; else img.removeAttribute('src');
      });
    }
    paint({});
    docMsg.textContent = '';
    getDocs(id).then(paint, function () { docMsg.textContent = 'This browser cannot save pictures.'; });
  }
  // Keeps a copy of at most 1000 px; the exact size is made when it is attached.
  function shrink(file) {
    return new Promise(function (ok, no) {
      var url = URL.createObjectURL(file), img = new Image();
      img.onload = function () {
        var k = Math.min(1, 1000 / Math.max(img.width, img.height)), c = document.createElement('canvas');
        c.width = Math.max(1, Math.round(img.width * k)); c.height = Math.max(1, Math.round(img.height * k));
        var g = c.getContext('2d');
        g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(img, 0, 0, c.width, c.height);
        URL.revokeObjectURL(url);
        ok(c.toDataURL('image/jpeg', 0.92));
      };
      img.onerror = function () { URL.revokeObjectURL(url); no(new Error('bad')); };
      img.src = url;
    });
  }
  function setDoc(id, kind, data) {
    return getDocs(id).then(function (d) {
      if (data) d[kind] = data; else delete d[kind];
      return putDocs(id, d);
    });
  }
  docInputs.forEach(function (f) {
    f.addEventListener('change', function () {
      var file = f.files[0], id = current, kind = f.dataset.doc;
      if (!file) return;
      if (find(fresh(), id) < 0) { f.value = ''; docMsg.textContent = 'Type the customer\'s name first, then add pictures.'; return; }
      shrink(file).then(function (data) { return setDoc(id, kind, data); })
        .then(function () { drawDocs(); }, function () { docMsg.textContent = 'Could not save that picture. Use a JPG or PNG.'; });
    });
    f.parentElement.querySelector('button').addEventListener('click', function () {
      setDoc(current, f.dataset.doc, '').then(drawDocs);
    });
  });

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
    putDocs(current, {}).catch(function () {});
    search.value = '';
    show(a.length ? a[a.length - 1].id : newId());
    msg.textContent = 'Card deleted.';
  });
  $('cc-wipe').addEventListener('click', function () {
    if (!confirm('Delete ALL saved cards from this browser?')) return;
    broken = false;
    write([]);
    db('readwrite', function (s) { return s.clear(); }).catch(function () {});
    search.value = '';
    show(newId());
    msg.textContent = 'All cards deleted.';
  });
  $('cc-backup').addEventListener('click', function () {
    var a = fresh();
    if (!a.length) { msg.textContent = 'There are no cards to back up.'; return; }
    Promise.all(a.map(function (c) {
      return getDocs(c.id).catch(function () { return {}; }).then(function (d) { return { id: c.id, data: c.data, docs: d }; });
    })).then(function (all) {
      var link = document.createElement('a');
      link.href = URL.createObjectURL(new Blob([JSON.stringify(all)], { type: 'application/json' }));
      link.download = 'arzipilot-cards-backup.json';
      document.body.appendChild(link); link.click(); link.remove();
      msg.textContent = 'Backup of ' + a.length + ' cards downloaded.';
    });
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
          if (i < 0) {
            a.push({ id: id, data: d }); n++;
            var pics = {};
            ['signature', 'photo'].forEach(function (k) {
              var v = c.docs && c.docs[k];
              if (typeof v === 'string' && v.indexOf('data:image/jpeg;base64,') === 0 && v.length < 2000000) pics[k] = v;
            });
            putDocs(id, pics).then(function () { if (id === current) drawDocs(); }, function () {});
          }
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
