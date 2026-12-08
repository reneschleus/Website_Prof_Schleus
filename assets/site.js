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
  var TOPICS = { vortrag: 'Vortrag / Keynote', sparring: 'Research-Sparring', studie: 'Studienprojekt (SMF)', presse: 'Presse / Interview' };
  var topicSel = document.getElementById('f-topic');
  var key = (location.hash || '').slice(1);
  if (topicSel && TOPICS[key]) topicSel.value = TOPICS[key];

  // "Vortrag anfragen" wählt das passende Anliegen vor
  document.querySelectorAll('[data-topic]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var sel = document.getElementById('f-topic');
      if (sel) sel.value = btn.getAttribute('data-topic');
    });
  });


  // Publikationen filtern
  var fbtns = Array.prototype.slice.call(document.querySelectorAll('.pubfilter button'));
  fbtns.forEach(function (b) {
    b.addEventListener('click', function () {
      var f = b.getAttribute('data-filter');
      fbtns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      document.querySelectorAll('.pubyear').forEach(function (sec) {
        var any = false;
        sec.querySelectorAll('.pub').forEach(function (li) {
          var show = f === 'alle' || li.getAttribute('data-cat') === f;
          li.hidden = !show; if (show) any = true;
        });
        sec.hidden = !any;
      });
    });
  });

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
  function say(t) { status.textContent = t; status.classList.add('form__hint--msg'); }
  function mailtoFallback() {
    var subject = 'Anfrage über die Website: ' + form.anliegen.value;
    var body = form.nachricht.value + '\n\n—\n' + form.name.value +
      (form.organisation.value ? '\n' + form.organisation.value : '') + '\n' + form.email.value;
    window.location.href = 'mailto:' + TO + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    say('Der direkte Versand ist gerade nicht möglich. Ihr E-Mail-Programm öffnet sich mit Ihrer Nachricht – bitte senden Sie sie dort ab. Öffnet sich nichts, schreiben Sie direkt an ' + TO + '.');
  }
  if (form) {
    if (form.t) form.t.value = String(Date.now());
    // Rückmeldung nach Versand ohne JavaScript (Weiterleitung mit ?status=…)
    var st = (location.search.match(/status=(\w+)/) || [])[1];
    if (st === 'gesendet') say('Vielen Dank für Ihre Nachricht. Ich melde mich zeitnah persönlich bei Ihnen.');
    if (st === 'fehler') say('Ihre Nachricht konnte nicht gesendet werden. Bitte prüfen Sie Ihre Angaben oder schreiben Sie direkt an ' + TO + '.');

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!form.checkValidity()) {
        say('Bitte füllen Sie alle Pflichtfelder aus und bestätigen Sie die Einwilligung.');
        form.reportValidity();
        return;
      }
      if (form.website.value) return; // Spam-Falle
      var btn = form.querySelector('button[type=submit]');
      btn.disabled = true;
      say('Ihre Nachricht wird gesendet …');
      fetch(form.getAttribute('action'), { method: 'POST', body: new FormData(form), headers: { 'Accept': 'application/json' } })
        .then(function (r) {
          var ct = r.headers.get('content-type') || '';
          if (ct.indexOf('application/json') === -1) throw new Error('kein Formular-Endpunkt');
          return r.json();
        })
        .then(function (d) {
          say(d.message);
          if (d.ok) { form.reset(); if (form.t) form.t.value = String(Date.now()); }
          btn.disabled = false;
        })
        .catch(function () { btn.disabled = false; mailtoFallback(); });
    });
  }
})();
