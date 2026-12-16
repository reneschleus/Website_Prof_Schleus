(function () {
  // Jahr in der Fußzeile
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();

  // Mobile Navigation
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', open);
      toggle.textContent = open ? 'Schließen' : 'Menü';
    });
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') {
        nav.classList.remove('is-open');
        toggle.setAttribute('aria-expanded', 'false');
        toggle.textContent = 'Menü';
      }
    });
  }

  // Anliegen im Kontaktformular vorauswählen (Links wie kontakt.html#vortrag)
  var TOPICS = { vortrag: 'Vortrag / Keynote', sparring: 'Research-Sparring', studie: 'Studienprojekt', presse: 'Presse / Interview',
                 forschung: 'Forschung / Kooperation', lehre: 'Lehre / Hochschule', allgemein: 'Allgemeine Anfrage' };
  var topicSel = document.getElementById('f-topic');
  var key = (location.hash || '').slice(1);
  if (topicSel && TOPICS[key]) topicSel.value = TOPICS[key];

  // Zusatzfelder für Vortragsanfragen nur bei passendem Anliegen zeigen
  var ctxSets = document.querySelectorAll('.form__ctx[data-for]');
  function syncTalk() {
    if (!topicSel) return;
    Array.prototype.forEach.call(ctxSets, function (fs) { fs.hidden = fs.getAttribute('data-for') !== topicSel.value; });
  }
  if (topicSel) topicSel.addEventListener('change', syncTalk);
  syncTalk();

  // "Vortrag anfragen" wählt das passende Anliegen vor
  document.querySelectorAll('[data-topic]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var sel = document.getElementById('f-topic');
      if (sel) { sel.value = btn.getAttribute('data-topic'); syncTalk(); }
    });
  });

  // Medienseite: Berichte nach Thema filtern (ohne JavaScript bleibt die vollständige Liste sichtbar)
  var topicNav = document.querySelector('.media-topic');
  if (topicNav) {
    var spanNav = document.querySelector('.media-span:not(.media-topic)');
    var mtStatus = document.getElementById('mt-status');
    var yearsBox = document.querySelectorAll('.media-years .media-year');
    topicNav.hidden = false;
    if (spanNav) spanNav.classList.add('has-topic');
    topicNav.querySelectorAll('button[data-t]').forEach(function (b) {
      b.addEventListener('click', function () {
        var t = b.getAttribute('data-t'), shown = 0;
        topicNav.querySelectorAll('button[data-t]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        Array.prototype.forEach.call(yearsBox, function (y) {
          var vis = 0;
          y.querySelectorAll('li[data-t]').forEach(function (li) {
            var on = !t || li.getAttribute('data-t') === t;
            li.hidden = !on; if (on) vis++;
          });
          y.hidden = vis === 0; shown += vis;
        });
        if (mtStatus) mtStatus.textContent = shown + (shown === 1 ? ' Bericht' : ' Berichte') + ' angezeigt';
      });
    });
    // Zeitraum-Sprung: ist der Ziel-Jahrgang ausgeblendet, zum nächsten sichtbaren springen
    if (spanNav) spanNav.querySelectorAll('a[href^="#"]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        var el = document.querySelector(a.getAttribute('href'));
        if (!el || !el.hidden) return;
        e.preventDefault();
        var list = Array.prototype.slice.call(yearsBox), k = list.indexOf(el);
        var next = list.slice(k).concat(list.slice(0, k).reverse()).filter(function (y) { return !y.hidden; })[0];
        if (next) next.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    });
  }

  // Biografien kopieren
  document.querySelectorAll('.copy[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var el = document.getElementById(btn.getAttribute('data-copy'));
      if (!el) return;
      var text = Array.prototype.map.call(el.querySelectorAll('p').length ? el.querySelectorAll('p') : [el], function (p) { return p.textContent.trim(); }).join('\n\n');
      var done = function () { btn.textContent = 'Kopiert ✓'; setTimeout(function () { btn.textContent = 'Text kopieren'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { btn.textContent = 'Bitte markieren und kopieren'; });
      } else {
        btn.textContent = 'Bitte markieren und kopieren';
      }
    });
  });

  // Kontaktformular
  var form = document.getElementById('contact-form');
  var status = document.getElementById('form-status');
  var TO = 'r.schleus@schleus.com';
  function say(t, art) {
    status.textContent = t;
    status.className = 'form__hint form__hint--msg' + (art ? ' form__hint--' + art : '');
    if (art === 'ok' || art === 'err') status.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }
  function mailtoFallback() {
    var frist = form.pr_frist && !form.pr_frist.closest('fieldset').hidden ? form.pr_frist.value : '';
    var subject = 'Anfrage über die Website: ' + form.anliegen.value + (frist ? ' – Frist: ' + frist : '');
    var ev = [];
    Array.prototype.forEach.call(ctxSets, function (fs) {
      if (fs.hidden) return;
      fs.querySelectorAll('input, select').forEach(function (el) {
        var lab = fs.querySelector('label[for="' + el.id + '"]');
        if (el.value) ev.push((lab ? lab.textContent : el.name) + ': ' + el.value);
      });
    });
    ev = ev.join('\n');
    var body = (ev ? ev + '\n\n' : '') + form.nachricht.value + '\n\n—\n' + form.name.value +
      (form.organisation.value ? '\n' + form.organisation.value : '') + '\n' + form.email.value;
    window.location.href = 'mailto:' + TO + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    say('Der direkte Versand ist gerade nicht möglich. Ihr E-Mail-Programm öffnet sich mit Ihrer Nachricht – bitte senden Sie sie dort ab. Öffnet sich nichts, schreiben Sie direkt an ' + TO + '.', 'info');
  }
  if (form) {
    if (form.t) form.t.value = String(Date.now());
    // Rückmeldung nach Versand ohne JavaScript (Weiterleitung mit ?status=…)
    var st = (location.search.match(/status=(\w+)/) || [])[1];
    if (st === 'gesendet') say('Vielen Dank für Ihre Nachricht. Ich melde mich innerhalb von zwei Werktagen persönlich bei Ihnen.', 'ok');
    if (st === 'fehler') say('Ihre Nachricht konnte nicht gesendet werden. Bitte prüfen Sie Ihre Angaben oder schreiben Sie direkt an ' + TO + '.', 'err');

    // Fehlermeldungen direkt am Feld (statt Sammelmeldung und Browser-Sprechblasen)
    var CHECKS = [
      ['f-name', 'err-name', function (el) { return el.value.trim() ? '' : 'Bitte geben Sie Ihren Namen an.'; }],
      ['f-mail', 'err-mail', function (el) {
        if (!el.value.trim()) return 'Bitte geben Sie Ihre E-Mail-Adresse an.';
        return el.validity.valid && /@[^@\s]+\.[^@\s]+$/.test(el.value.trim()) ? '' : 'Bitte prüfen Sie die E-Mail-Adresse (z.\u00a0B. name@firma.de).';
      }],
      ['f-msg', 'err-msg', function (el) { return el.value.trim() ? '' : 'Bitte schreiben Sie kurz, worum es geht.'; }],
      ['f-consent', 'err-consent', function (el) { return el.checked ? '' : 'Bitte bestätigen Sie die Einwilligung, damit ich Ihre Anfrage bearbeiten kann.'; }]
    ];
    function check(c) {
      var el = document.getElementById(c[0]), box = document.getElementById(c[1]);
      if (!el || !box) return true;
      var msg = c[2](el);
      box.textContent = msg;
      box.hidden = !msg;
      if (msg) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid');
      (el.closest('.field') || el.closest('.consent')).classList.toggle('is-err', !!msg);
      return !msg;
    }
    CHECKS.forEach(function (c) {
      var el = document.getElementById(c[0]);
      if (!el) return;
      // Geprüft wird beim Absenden; bereits markierte Felder werden beim Korrigieren sofort neu geprüft
      el.addEventListener(el.type === 'checkbox' ? 'change' : 'input', function () {
        if (!el.getAttribute('aria-invalid')) return;
        check(c);
        if (!form.querySelector('[aria-invalid]')) { status.textContent = '* Pflichtfelder'; status.className = 'form__hint'; }
      });
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var bad = CHECKS.filter(function (c) { return !check(c); });
      if (bad.length) {
        say(bad.length === 1 ? 'Bitte ergänzen Sie die markierte Angabe.' : 'Bitte ergänzen Sie die ' + bad.length + ' markierten Angaben.', 'err-quiet');
        var first = document.getElementById(bad[0][0]);
        first.focus();
        first.scrollIntoView({ behavior: 'smooth', block: 'center' });
        return;
      }
      if (form.website.value) return; // Spam-Falle
      var btn = form.querySelector('button[type=submit]');
      btn.disabled = true;
      say('Ihre Nachricht wird gesendet …', 'info');
      fetch(form.getAttribute('action'), { method: 'POST', body: new FormData(form), headers: { 'Accept': 'application/json' } })
        .then(function (r) {
          var ct = r.headers.get('content-type') || '';
          if (ct.indexOf('application/json') === -1) throw new Error('kein Formular-Endpunkt');
          return r.json();
        })
        .then(function (d) {
          say(d.message, d.ok ? 'ok' : 'err');
          if (d.ok) { form.reset(); if (form.t) form.t.value = String(Date.now()); syncTalk(); }
          btn.disabled = false;
        })
        .catch(function () { btn.disabled = false; mailtoFallback(); });
    });
  }
})();
