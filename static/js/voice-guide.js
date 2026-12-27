(function () {
  var $ = function (id) { return document.getElementById(id); };
  // [English, Hindi] - from SSC's 2025 notice, Annexure III and IV.
  var STEPS = [
    ["Keep your tenth certificate, mobile, email, ID and signature file ready. You will type the OTP, captcha and password yourself, and press Submit yourself.",
     "अपना दसवीं का सर्टिफिकेट, मोबाइल, ईमेल, पहचान पत्र और हस्ताक्षर की फाइल पास रखें। OTP, कैप्चा और पासवर्ड आप खुद भरेंगे, और Submit भी आप ही दबाएँगे।"],
    ["Open ssc.gov.in and tap Login or Register Now. If you already have your One Time Registration, log in and jump to step 7.",
     "ssc.gov.in खोलें और Login or Register Now दबाएँ। अगर आपका One Time Registration पहले से है, तो लॉगिन करके सीधे सातवें स्टेप पर जाएँ।"],
    ["Enter your Aadhaar number, or another ID if you don't have it. Write your name, date of birth, father's name and mother's name exactly as on your tenth certificate. Some fields are typed twice.",
     "अपना आधार नंबर भरें, आधार न हो तो दूसरा पहचान पत्र। नाम, जन्म तारीख, पिता और माता का नाम बिल्कुल दसवीं के सर्टिफिकेट जैसा लिखें। कुछ जानकारी दो बार भरनी होती है।"],
    ["Fill your tenth board, roll number, passing year and highest qualification. Then give your mobile number and email. Both are checked with an OTP.",
     "दसवीं का बोर्ड, रोल नंबर, पास होने का साल और सबसे ऊँची पढ़ाई भरें। फिर मोबाइल नंबर और ईमेल दें। दोनों की OTP से जाँच होगी।"],
    ["Save. Your registration number and password come on mobile and email. Change the password, then log in again. Finish the registration within 14 days.",
     "Save करें। रजिस्ट्रेशन नंबर और पासवर्ड मोबाइल और ईमेल पर आएँगे। पासवर्ड बदलें और दोबारा लॉगिन करें। रजिस्ट्रेशन 14 दिन के अंदर पूरा करें।"],
    ["Fill category, nationality, identification mark, disability if any, and your addresses. Check the preview very carefully before Final Submit, because editing is very limited.",
     "श्रेणी, राष्ट्रीयता, पहचान चिह्न, दिव्यांगता हो तो वह, और पता भरें। Final Submit से पहले प्रीव्यू ध्यान से देखें, क्योंकि बाद में बदलने का मौका बहुत कम मिलता है।"],
    ["In Live Exam, tap Apply for Multi Tasking Staff and Havaldar.",
     "Live Exam में Multi Tasking Staff and Havaldar के सामने Apply दबाएँ।"],
    ["Your registration details are filled already. Read them once and then go ahead.",
     "आपकी रजिस्ट्रेशन वाली जानकारी पहले से भरी होगी। एक बार पढ़ लें, फिर आगे बढ़ें।"],
    ["Choose your highest qualification. Then fill the tenth details, with percentage or CGPA.",
     "अपनी सबसे ऊँची पढ़ाई चुनें। फिर दसवीं की जानकारी और प्रतिशत या CGPA भरें।"],
    ["Answer the ex-serviceman and age relaxation questions. Then choose yes or no for sharing your information for other job opportunities.",
     "पूर्व सैनिक और आयु में छूट वाले सवालों के जवाब दें। फिर चुनें कि दूसरी नौकरियों के लिए आपकी जानकारी साझा हो या नहीं।"],
    ["Choose three exam centres in your order, the exam language, the scribe questions if they apply, and your State preference. The preference cannot be changed later.",
     "अपनी पसंद के क्रम में तीन परीक्षा केंद्र, परीक्षा की भाषा, ज़रूरत हो तो लेखक वाले सवाल, और राज्य की पसंद भरें। राज्य की पसंद बाद में नहीं बदलेगी।"],
    ["Now take your live photo. Plain background, good light, look straight. No cap, mask, spectacles or earphones.",
     "अब लाइव फोटो लें। पीछे सादी दीवार, अच्छी रोशनी, और सीधे कैमरे में देखें। टोपी, मास्क, चश्मा या ईयरफोन न पहनें।"],
    ["Upload your signature. It must be a clear JPG between 10 and 20 KB.",
     "अपने हस्ताक्षर अपलोड करें। साफ JPG फाइल, 10 से 20 KB के बीच।"],
    ["Open the preview and check every line: names, date of birth, category, centres, photo and signature.",
     "प्रीव्यू खोलकर हर लाइन जाँचें: नाम, जन्म तारीख, श्रेणी, केंद्र, फोटो और हस्ताक्षर।"],
    ["Tick I agree, type the captcha and press Submit yourself.",
     "I agree पर टिक करें, कैप्चा भरें और Submit खुद दबाएँ।"],
    ["Pay 100 rupees online. Women, SC, ST, PwBD and eligible ex-servicemen pay nothing. Check the payment status, then save or print the form. All done.",
     "100 रुपये ऑनलाइन भरें। महिलाएँ, SC, ST, PwBD और पात्र पूर्व सैनिक की फीस माफ है। पेमेंट स्टेटस जाँचें, फिर फॉर्म सेव या प्रिंट करें। काम पूरा।"]
  ];

  var synth = window.speechSynthesis;
  var Rec = window.SpeechRecognition || window.webkitSpeechRecognition;
  var i = 0, lang = 'hi', talking = false, listening = false, rec = null, turn = 0;
  try {
    i = Math.min(STEPS.length - 1, Math.max(0, Number(localStorage.getItem('fh-step')) || 0));
    if (localStorage.getItem('fh-lang') === 'en') lang = 'en';
  } catch (e) {}

  function show() {
    $('vg-num').textContent = 'Step ' + (i + 1) + ' of ' + STEPS.length;
    $('vg-text').textContent = STEPS[i][lang === 'hi' ? 1 : 0];
    $('vg-text').lang = lang;
    $('vg-back').disabled = i === 0;
    $('vg-next').disabled = i === STEPS.length - 1;
    try { localStorage.setItem('fh-step', i); localStorage.setItem('fh-lang', lang); } catch (e) {}
  }

  function voiceFor() {
    var list = synth ? synth.getVoices() : [];
    var want = lang === 'hi' ? /^hi/i : /^en/i;
    return list.filter(function (v) { return /IN/i.test(v.lang) && want.test(v.lang); })[0] ||
           list.filter(function (v) { return want.test(v.lang); })[0] || null;
  }

  function hush() { turn++; talking = false; if (synth) synth.cancel(); }

  function speak() { show(); say(STEPS[i][lang === 'hi' ? 1 : 0]); }

  function say(text) {
    if (!synth) { $('vg-msg').textContent = 'This browser cannot read aloud. Open the page in Chrome, or read the text.'; return listen(); }
    hush();
    if (rec) rec.abort();            // so the mic does not hear our own voice
    var mine = turn, u = new SpeechSynthesisUtterance(text), v = voiceFor();
    u.lang = lang === 'hi' ? 'hi-IN' : 'en-IN'; u.rate = 0.95;
    if (v) u.voice = v;
    $('vg-msg').textContent = !v && synth.getVoices().length && lang === 'hi'
      ? 'No Hindi voice found on this device. Add Hindi in your phone\'s text-to-speech settings, or choose English.' : '';
    talking = true;
    u.onend = u.onerror = function () { if (mine === turn) { talking = false; listen(); } };
    synth.speak(u);
  }

  function go(n) { i = Math.min(STEPS.length - 1, Math.max(0, n)); speak(); }

  // Common commands work at once, without AI. Anything else goes to the AI.
  var WORDS = {
    next: ['next', 'aage', 'aage badho', 'aage chalo', 'agla', 'agla step', 'next step', 'iske baad', 'uske baad', 'ho gaya', 'आगे', 'आगे बढ़ो', 'आगे चलो', 'अगला', 'अगला स्टेप', 'इसके बाद', 'उसके बाद', 'हो गया', 'नेक्स्ट'],
    back: ['back', 'go back', 'previous', 'peeche', 'piche', 'pichla', 'wapas', 'पीछे', 'पिछला', 'वापस', 'बैक'],
    repeat: ['repeat', 'again', 'phir se', 'fir se', 'dobara', 'ek baar aur', 'फिर से', 'दोबारा', 'एक बार और', 'रिपीट'],
    stop: ['stop', 'ruko', 'bas', 'band karo', 'chup', 'रुको', 'बस', 'बंद करो', 'स्टॉप']
  };
  function local(said) {
    var t = said.toLowerCase().replace(/[.,!?।]/g, ' ').replace(/\s+/g, ' ').trim();
    for (var k in WORDS) if (WORDS[k].indexOf(t) > -1) return k;
    return null;
  }
  function act(action, step) {
    if (action === 'next') go(i + 1);
    else if (action === 'back') go(i - 1);
    else if (action === 'repeat') speak();
    else if (action === 'stop') { micOff(); hush(); }
    else if (action === 'goto' && step) go(step - 1);
  }
  function command(said) {
    var k = local(said);
    if (k) act(k); else ask(said);
  }

  var asking = false;
  function hide(q) { return q.replace(/\S+@\S+/g, '[hidden]').replace(/\p{Nd}([\s\-.]?\p{Nd}){5,}/gu, '[hidden]'); }
  function ask(question) {
    if (asking) return;
    asking = true;
    hush();
    if (rec) rec.abort();
    $('vg-q-shown').textContent = 'You: ' + hide(question);
    $('vg-answer').textContent = 'Thinking…';
    $('vg-source').textContent = '';
    fetch('/arzipilot/ask', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ q: hide(question), step: i + 1, lang: lang })
    }).then(function (r) { return r.json(); }).then(function (d) {
      asking = false;
      if (d.error) { $('vg-answer').textContent = d.error; return listen(); }
      if (d.action !== 'answer') { $('vg-answer').textContent = ''; $('vg-q-shown').textContent = ''; act(d.action, d.step); return listen(); }
      $('vg-answer').textContent = d.answer;
      $('vg-source').textContent = d.page
        ? "SSC's 2025 notice, page " + d.page + '. AI can be wrong, so check that page.'
        : 'AI can be wrong. Check the official notice.';
      say(d.answer);
    }).catch(function () {
      asking = false;
      $('vg-answer').textContent = 'No connection. Please try again.';
      listen();
    });
  }

  function listen() {
    if (!listening || talking || asking || rec || document.hidden) return;
    var r = new Rec();
    r.lang = lang === 'hi' ? 'hi-IN' : 'en-IN';
    r.onresult = function (e) { command(e.results[e.results.length - 1][0].transcript); };
    r.onerror = function (e) {
      if (e.error === 'not-allowed' || e.error === 'service-not-allowed' || e.error === 'audio-capture' || e.error === 'network') {
        micOff();
        $('vg-msg').textContent = 'Voice commands are not working here. Allow the microphone, or use the buttons.';
      }
    };
    r.onend = function () { if (rec === r) { rec = null; setTimeout(listen, 300); } };
    rec = r;
    try { r.start(); } catch (e) { rec = null; }
  }

  function micOff() {
    listening = false;
    if (rec) { var r = rec; rec = null; r.abort(); }
    $('vg-mic').textContent = '🎤 Voice commands: off';
    $('vg-mic').setAttribute('aria-pressed', 'false');
  }

  $('vg-play').addEventListener('click', speak);
  $('vg-next').addEventListener('click', function () { go(i + 1); });
  $('vg-back').addEventListener('click', function () { go(i - 1); });
  $('vg-stop').addEventListener('click', function () { micOff(); hush(); });
  $('vg-first').addEventListener('click', function () { go(0); });
  $('vg-lang').value = lang;
  $('vg-lang').addEventListener('change', function () { lang = this.value; hush(); show(); listen(); });
  if (!Rec) $('vg-mic').hidden = $('vg-mic-note').hidden = true;
  $('vg-mic').addEventListener('click', function () {
    if (listening) return micOff();
    listening = true;
    this.textContent = '🎤 Voice commands: on';
    this.setAttribute('aria-pressed', 'true');
    $('vg-msg').textContent = 'Say "aage", or ask your doubt.';
    listen();
  });
  $('vg-ask').addEventListener('submit', function (e) {
    e.preventDefault();
    var q = $('vg-q').value.trim();
    if (q) { $('vg-q').value = ''; command(q); }
  });
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) { if (rec) rec.abort(); } else listen();
  });
  window.addEventListener('pagehide', function () { micOff(); hush(); });
  if (synth) synth.getVoices();
  show();
})();
