(function () {
  var $ = function (id) { return document.getElementById(id); };

  // Checklist: only the ticks are remembered, on this phone.
  var boxes = document.querySelectorAll('.fh input[type=checkbox]'), ticks = {};
  try { ticks = JSON.parse(localStorage.getItem('fh-mts') || '{}') || {}; } catch (e) {}
  function count() {
    var n = 0; boxes.forEach(function (b) { if (b.checked) n++; });
    $('fh-count').textContent = n + ' of ' + boxes.length + ' ready';
  }
  boxes.forEach(function (b) {
    b.checked = !!ticks[b.id];
    b.addEventListener('change', function () {
      ticks[b.id] = b.checked;
      try { localStorage.setItem('fh-mts', JSON.stringify(ticks)); } catch (e) {}
      count();
    });
  });
  count();

  // Signature: everything happens in the browser.
  var W = 709, H = 236, MIN = 10240, MAX = 20480;
  var src = null, turn = 0, url = null, job = 0;
  var out = $('fh-canvas'), ctx = out.getContext('2d');

  function prepare() {
    if (!src) return;
    var s = Math.min(1, 1600 / Math.max(src.width, src.height));
    var w = Math.round(src.width * s), h = Math.round(src.height * s);
    var side = turn % 2 === 1;
    var c = document.createElement('canvas'); c.width = side ? h : w; c.height = side ? w : h;
    var g = c.getContext('2d');
    g.translate(c.width / 2, c.height / 2); g.rotate(turn * Math.PI / 2);
    g.drawImage(src, -w / 2, -h / 2, w, h);

    var img = g.getImageData(0, 0, c.width, c.height), d = img.data, cw = c.width, ch = c.height;
    var lum = new Uint8Array(cw * ch), hist = new Array(256).fill(0), i, x, y;
    for (i = 0; i < cw * ch; i++) {
      lum[i] = (d[i * 4] * 299 + d[i * 4 + 1] * 587 + d[i * 4 + 2] * 114) / 1000;
      hist[lum[i]]++;
    }
    var seen = 0, paper = 255;
    for (i = 255; i >= 0; i--) { seen += hist[i]; if (seen > cw * ch * 0.4) { paper = i; break; } }
    var cut = paper - 55 + Number($('fh-ink').value);

    // Find the ink, ignoring stray dots (rows and columns need a few dark pixels).
    var cols = new Uint32Array(cw), rows = new Uint32Array(ch), ink = 0;
    for (y = 0; y < ch; y++) for (x = 0; x < cw; x++)
      if (lum[y * cw + x] < cut) { cols[x]++; rows[y]++; ink++; }
    function edge(a, from, step) { for (var k = from; k >= 0 && k < a.length; k += step) if (a[k] > 2) return k; return -1; }
    var l = edge(cols, 0, 1), r = edge(cols, cw - 1, -1), t = edge(rows, 0, 1), b = edge(rows, ch - 1, -1);
    $('fh-sig-err').textContent = '';
    if (l < 0 || t < 0 || ink > cw * ch * 0.35) {
      $('fh-sig-out').hidden = true;
      $('fh-sig-err').textContent = 'Could not find a clear signature. Use a dark pen on white paper, keep shadows off and fill the photo with the signature.';
      return;
    }

    // Paper becomes pure white, ink keeps its colour.
    for (i = 0; i < cw * ch; i++) if (lum[i] >= cut) { d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = 255; }
    g.setTransform(1, 0, 0, 1, 0, 0); g.putImageData(img, 0, 0);

    var bw = r - l + 1, bh = b - t + 1, k = Math.min((W - 40) / bw, (H - 30) / bh);
    ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H);
    ctx.drawImage(c, l, t, bw, bh, (W - bw * k) / 2, (H - bh * k) / 2, bw * k, bh * k);
    $('fh-sig-out').hidden = false;
    save(bw < 300);
  }

  function blobAt(q) { return new Promise(function (ok) { out.toBlob(ok, 'image/jpeg', q); }); }

  // Set 300 DPI and, if the clean image is under 10 KB, pad it with a comment block.
  function finish(buf) {
    var a = new Uint8Array(buf);
    if (a[2] === 0xFF && a[3] === 0xE0) { a[13] = 1; a[14] = 1; a[15] = 44; a[16] = 1; a[17] = 44; }
    var need = MIN + 1024 - a.length;
    if (need <= 4) return new Blob([a], { type: 'image/jpeg' });
    var pad = new Uint8Array(need); pad.fill(32);
    pad[0] = 0xFF; pad[1] = 0xFE; pad[2] = (need - 2) >> 8; pad[3] = (need - 2) & 255;
    var head = 4 + ((a[4] << 8) | a[5]);
    return new Blob([a.subarray(0, head), pad, a.subarray(head)], { type: 'image/jpeg' });
  }

  function save(small) {
    var mine = ++job;
    $('fh-dl').removeAttribute('href');
    $('fh-sig-msg').textContent = 'Preparing…';
    var q = 0.95;
    (function attempt() {
      blobAt(q).then(function (blob) {
        if (mine !== job) return;
        if (blob.size > MAX - 512 && q > 0.3) { q -= 0.07; return attempt(); }
        blob.arrayBuffer().then(function (buf) {
          if (mine !== job) return;
          var f = finish(buf);
          if (f.size < MIN || f.size > MAX) {
            $('fh-sig-msg').textContent = 'This photo cannot fit in 10 to 20 KB. Retake it on plain white paper.';
            return;
          }
          if (url) URL.revokeObjectURL(url);
          url = URL.createObjectURL(f);
          $('fh-dl').href = url;
          $('fh-sig-msg').textContent = 'Ready: ' + (f.size / 1024).toFixed(1) + ' KB, 709 × 236 px (6 × 2 cm). ' +
            (small ? '⚠ Your signature is small in the photo, so it may look blurred. Take a closer photo.'
                   : 'Zoom in and check that it is clear before you upload it.');
        });
      });
    })();
  }

  function picked() {
    var f = this.files[0]; if (!f) return;
    var img = new Image(), u = URL.createObjectURL(f);
    img.onload = function () { src = img; turn = 0; $('fh-ink').value = 0; prepare(); URL.revokeObjectURL(u); };
    img.onerror = function () { $('fh-sig-err').textContent = 'This file could not be opened. Choose a JPG or PNG photo.'; URL.revokeObjectURL(u); };
    img.src = u;
    this.value = '';
  }
  $('fh-sig').addEventListener('change', picked);
  $('fh-sig-drive').addEventListener('change', picked);
  $('fh-rot').addEventListener('click', function () { turn = (turn + 1) % 4; prepare(); });
  $('fh-ink').addEventListener('change', prepare);

  // Practice camera: live preview only, nothing is captured or sent.
  var stream = null, timer = null, video = $('fh-video');
  function stop() {
    if (stream) stream.getTracks().forEach(function (t) { t.stop(); });
    stream = null; clearInterval(timer);
    $('fh-cam-box').hidden = true; $('fh-cam').textContent = 'Start practice camera';
    $('fh-cam-msg').textContent = '';
  }
  function light() {
    if (!video.videoWidth) return;
    var c = document.createElement('canvas'); c.width = 40; c.height = 40;
    var g = c.getContext('2d'); g.drawImage(video, 0, 0, 40, 40);
    var d = g.getImageData(0, 0, 40, 40).data, sum = 0;
    for (var i = 0; i < d.length; i += 4) sum += (d[i] + d[i + 1] + d[i + 2]) / 3;
    var v = sum / 1600;
    $('fh-cam-msg').textContent = v < 80 ? 'Too dark. Face a window or a light.'
      : v > 215 ? 'Too bright. Move away from the direct light.'
      : 'Light looks fine. Now check the box, background and spectacles yourself.';
  }
  $('fh-cam').addEventListener('click', function () {
    if (stream) return stop();
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      $('fh-cam-msg').textContent = 'This browser cannot open the camera. Try Chrome.'; return;
    }
    var btn = this; btn.disabled = true;
    navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' }, audio: false }).then(function (s) {
      btn.disabled = false; stream = s; video.srcObject = s;
      $('fh-cam-box').hidden = false; btn.textContent = 'Stop camera';
      timer = setInterval(light, 1000);
    }).catch(function () {
      btn.disabled = false;
      $('fh-cam-msg').textContent = 'Camera did not open. Allow camera access in your browser and try again.';
    });
  });
  window.addEventListener('pagehide', stop);
})();
