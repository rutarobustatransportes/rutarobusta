/* =========================================================
   Ruta Robusta Transportes — interacción ligera
   - Menú móvil
   - Navegación suave por anclas
   - Detalle desplegable en tarjetas de servicios
   - Enlaces de WhatsApp con mensaje prellenado
   - Formulario de cotización -> WhatsApp / email (sin backend)
   - Encabezado: línea inferior al hacer scroll
   - Cotizador rápido (primera pantalla) -> WhatsApp
   - Galería: carril fotográfico con foto seleccionada
   ========================================================= */
(function () {
  'use strict';

  var WA_NUMBER = '56986335152';
  var EMAIL = 'rutarobustatransportes@gmail.com';
  var COMPANY = 'Ruta Robusta Transportes';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Utilidades ---------- */
  function waUrl(message) {
    return 'https://wa.me/' + WA_NUMBER + '?text=' + encodeURIComponent(message);
  }

  function serviceMessage(service, extra) {
    if (extra) return 'Hola ' + COMPANY + '. ' + extra;
    if (service) {
      return 'Hola ' + COMPANY + ', quiero cotizar el servicio: ' + service + '.\n' +
             'Origen: \nDestino: \nDetalle de la carga: ';
    }
    return 'Hola ' + COMPANY + ', quiero cotizar un servicio de transporte de carga.';
  }

  /* ---------- Enlaces de WhatsApp prellenados ---------- */
  document.querySelectorAll('.js-wa-link').forEach(function (link) {
    link.href = waUrl(serviceMessage(link.dataset.service, link.dataset.extra));

    // Si el enlace pertenece a una tarjeta, también preselecciona el formulario
    if (link.dataset.service) {
      link.addEventListener('click', function () {
        var select = document.getElementById('f-servicio');
        if (select) select.value = link.dataset.service;
      });
    }
  });

  /* ---------- Menú móvil ---------- */
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');

  function setMenu(open) {
    if (!toggle || !nav) return;
    toggle.setAttribute('aria-expanded', String(open));
    toggle.querySelector('.sr-only').textContent = open ? 'Cerrar menú' : 'Abrir menú';
    nav.classList.toggle('is-open', open);
  }

  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      setMenu(toggle.getAttribute('aria-expanded') !== 'true');
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('is-open')) {
        setMenu(false);
        toggle.focus();
      }
    });

    document.addEventListener('click', function (e) {
      if (nav.classList.contains('is-open') && !nav.contains(e.target) && !toggle.contains(e.target)) {
        setMenu(false);
      }
    });

    window.matchMedia('(min-width: 900px)').addEventListener('change', function (mq) {
      if (mq.matches) setMenu(false);
    });
  }

  /* ---------- Navegación suave por anclas ---------- */
  document.querySelectorAll('a[href^="#"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var id = a.getAttribute('href');
      if (id.length < 2) return;
      var target = document.querySelector(id);
      if (!target) return;

      e.preventDefault();
      setMenu(false);
      target.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });

      // Accesibilidad: mover el foco al destino sin saltos adicionales
      if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
      target.focus({ preventScroll: true });
      history.pushState(null, '', id);
    });
  });

  /* ---------- Tarjetas de servicios: detalle desplegable ---------- */
  document.querySelectorAll('.card-more').forEach(function (btn) {
    var panel = document.getElementById(btn.getAttribute('aria-controls'));
    var card = btn.closest('.card');
    if (!panel) return;

    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      btn.textContent = open ? 'Ver detalle' : 'Ocultar detalle';
      panel.hidden = open;
      if (card) card.classList.toggle('is-active', !open);
    });
  });

  /* ---------- Cotizador rápido de la primera pantalla ---------- */
  var prompt = document.getElementById('prompt-form');
  if (prompt) {
    var chips = Array.prototype.slice.call(prompt.querySelectorAll('.prompt-chip'));
    var chosen = '';

    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var on = chip.getAttribute('aria-pressed') !== 'true';
        chips.forEach(function (c) { c.setAttribute('aria-pressed', 'false'); });
        chip.setAttribute('aria-pressed', String(on));
        chosen = on ? chip.dataset.service : '';
      });
    });

    prompt.addEventListener('submit', function (e) {
      e.preventDefault();
      var text = prompt.querySelector('textarea').value.trim();
      var lines = ['Hola ' + COMPANY + ', quiero cotizar un traslado.'];
      if (chosen) lines.push('Servicio: ' + chosen);
      if (text) lines.push('Detalle: ' + text);
      var url = waUrl(lines.join('\n'));
      var win = window.open(url, '_blank');
      if (win) { win.opener = null; } else { window.location.href = url; }
    });

    // Enter envía; Shift+Enter hace salto de línea
    prompt.querySelector('textarea').addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        prompt.requestSubmit();
      }
    });
  }

  /* ---------- Formulario de cotización ---------- */
  var form = document.getElementById('quote-form');
  if (form) {
    var status = document.getElementById('form-status');
    var required = [
      { id: 'f-nombre', err: 'e-nombre', msg: 'Escribe tu nombre o el de tu empresa.' },
      { id: 'f-servicio', err: 'e-servicio', msg: 'Elige un servicio o equipo.' },
      { id: 'f-origen', err: 'e-origen', msg: 'Cuéntanos desde dónde sale la carga.' },
      { id: 'f-destino', err: 'e-destino', msg: 'Cuéntanos hacia dónde va la carga.' }
    ];

    function val(id) {
      var el = document.getElementById(id);
      return el ? el.value.trim() : '';
    }

    function validate() {
      var firstInvalid = null;
      required.forEach(function (f) {
        var el = document.getElementById(f.id);
        var errEl = document.getElementById(f.err);
        var ok = el.value.trim() !== '';
        el.setAttribute('aria-invalid', ok ? 'false' : 'true');
        if (ok) {
          el.removeAttribute('aria-describedby');
          errEl.textContent = '';
        } else {
          el.setAttribute('aria-describedby', f.err);
          errEl.textContent = f.msg;
          if (!firstInvalid) firstInvalid = el;
        }
      });
      if (firstInvalid) firstInvalid.focus();
      return !firstInvalid;
    }

    // Limpia el error de un campo apenas el usuario lo corrige
    required.forEach(function (f) {
      var el = document.getElementById(f.id);
      el.addEventListener('input', function () {
        if (el.value.trim() !== '' && el.getAttribute('aria-invalid') === 'true') {
          el.setAttribute('aria-invalid', 'false');
          el.removeAttribute('aria-describedby');
          document.getElementById(f.err).textContent = '';
        }
      });
    });

    function buildMessage() {
      var lines = [
        'Hola ' + COMPANY + ', quiero solicitar una cotización.',
        '',
        'Nombre / empresa: ' + val('f-nombre'),
        'Servicio / equipo: ' + val('f-servicio'),
        'Origen: ' + val('f-origen'),
        'Destino: ' + val('f-destino')
      ];
      var detalle = val('f-detalle');
      if (detalle) lines.push('Detalle: ' + detalle);
      return lines.join('\n');
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!validate()) {
        status.textContent = '';
        return;
      }

      var channel = (e.submitter && e.submitter.dataset.channel) || 'whatsapp';
      var message = buildMessage();

      if (channel === 'email') {
        var subject = 'Cotización: ' + val('f-servicio') + ' (' + val('f-origen') + ' → ' + val('f-destino') + ')';
        window.location.href = 'mailto:' + EMAIL +
          '?subject=' + encodeURIComponent(subject) +
          '&body=' + encodeURIComponent(message);
        status.textContent = 'Abriendo tu correo… Si no se abre, escríbenos a ' + EMAIL + '.';
      } else {
        var win = window.open(waUrl(message), '_blank');
        if (win) {
          win.opener = null;
        } else {
          window.location.href = waUrl(message); // por si el navegador bloquea la ventana
        }
        status.textContent = 'Listo, abriendo WhatsApp con tu solicitud…';
      }
    });
  }

  /* ---------- Encabezado: línea inferior al bajar ---------- */
  var header = document.querySelector('.site-header');
  if (header) {
    var ticking = false;
    var updateHeader = function () {
      header.classList.toggle('is-scrolled', window.scrollY > 40);
      // El acceso fijo a WhatsApp aparece cuando el CTA del hero ya no está a la vista
      document.body.classList.toggle('past-hero', window.scrollY > window.innerHeight * 0.6);
      ticking = false;
    };
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(updateHeader); }
    }, { passive: true });
    updateHeader();
  }

  /* ---------- Galería: carril fotográfico ---------- */
  var rail = document.querySelector('.rail');
  if (rail) {
    var cards = Array.prototype.slice.call(rail.querySelectorAll('.photo-card'));
    var prev = document.querySelector('.rail-btn[data-dir="-1"]');
    var next = document.querySelector('.rail-btn[data-dir="1"]');
    var current = 0;

    var select = function (i, scroll) {
      current = Math.max(0, Math.min(cards.length - 1, i));
      cards.forEach(function (c, n) {
        var on = n === current;
        c.classList.toggle('is-selected', on);
        c.setAttribute('aria-pressed', String(on));
      });
      if (prev) prev.disabled = current === 0;
      if (next) next.disabled = current === cards.length - 1;
      if (scroll) {
        var li = cards[current].parentElement;
        rail.scrollTo({ left: li.offsetLeft - rail.firstElementChild.offsetLeft, behavior: reduceMotion ? 'auto' : 'smooth' });
      }
    };

    cards.forEach(function (c, n) {
      c.addEventListener('click', function () { select(n, true); });
    });
    if (prev) prev.addEventListener('click', function () { select(current - 1, true); });
    if (next) next.addEventListener('click', function () { select(current + 1, true); });
    select(0, false);
  }

  /* ---------- iOS Safari solo aplica :active si hay un listener de touchstart ---------- */
  document.addEventListener('touchstart', function () {}, { passive: true });

  /* ---------- Cobertura: la ruta se dibuja al entrar (una vez) y el camión
     la recorre en bucle solo mientras está en pantalla ---------- */
  var routeDiagram = document.querySelector('.route-diagram');
  if (routeDiagram && 'IntersectionObserver' in window && !reduceMotion) {
    document.documentElement.classList.add('js');
    var routeObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) routeDiagram.classList.add('is-drawn');
        routeDiagram.classList.toggle('is-live', entry.isIntersecting);
      });
    }, { threshold: 0.4 });
    routeObserver.observe(routeDiagram);
  }

  /* ---------- Año en el pie ---------- */
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
})();
