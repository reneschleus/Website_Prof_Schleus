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

  // Aktiven Abschnitt in der Navigation markieren
  var links = Array.prototype.slice.call(document.querySelectorAll('.nav a[href^="#"]'));
  if ('IntersectionObserver' in window && links.length) {
    var map = {};
    links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && map[en.target.id]) {
          links.forEach(function (l) { l.removeAttribute('aria-current'); });
          map[en.target.id].setAttribute('aria-current', 'true');
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) io.observe(s); });
  }

  // "Vortrag anfragen" wählt das passende Anliegen vor
  document.querySelectorAll('[data-topic]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var sel = document.getElementById('f-topic');
      if (sel) sel.value = btn.getAttribute('data-topic');
    });
  });

  // Kontaktformular
  var form = document.getElementById('contact-form');
  var status = document.getElementById('form-status');
  var TO = 'kontakt@ihre-domain.de'; // Platzhalter: E-Mail-Adresse eintragen
  if (form) {
    form.addEventListener('submit', function (e) {
      if (!form.checkValidity()) {
        e.preventDefault();
        status.textContent = 'Bitte füllen Sie alle Pflichtfelder aus und bestätigen Sie die Einwilligung.';
        form.reportValidity();
        return;
      }
      if (form.website.value) { e.preventDefault(); return; } // Spam-Falle

      // Solange kein Formular-Endpunkt hinterlegt ist: vorausgefüllte E-Mail öffnen
      var action = form.getAttribute('action');
      if (!action || action === '#') {
        e.preventDefault();
        var subject = 'Anfrage über die Website: ' + form.anliegen.value;
        var body = form.nachricht.value + '\n\n—\n' + form.name.value +
          (form.organisation.value ? '\n' + form.organisation.value : '') + '\n' + form.email.value;
        window.location.href = 'mailto:' + TO + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
        status.textContent = 'Ihr E-Mail-Programm wird geöffnet …';
      }
    });
  }
})();
