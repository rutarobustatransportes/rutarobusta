/* =========================================================
   Ruta Robusta Transportes — interacción ligera
   - Enlaces de WhatsApp con mensaje prellenado
   - Menú móvil y navegación suave por anclas
   - Navegación flotante: clara sobre la foto, tinta sobre el lienzo
   - Detalle desplegable en servicios
   - Capítulo "cómo cotizar": estados del diagrama
   - Formulario de cotización y campo rápido -> WhatsApp / email (sin backend)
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

  function openWhatsApp(message) {
    var win = window.open(waUrl(message), '_blank');
    if (win) {
      win.opener = null;
    } else {
      window.location.href = waUrl(message); // por si el navegador bloquea la ventana
    }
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

    // Si el enlace pertenece a un servicio, también lo preselecciona en el formulario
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

    window.matchMedia('(min-width: 768px)').addEventListener('change', function (mq) {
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

  /* ---------- Navegación flotante y botón fijo ---------- */
  var header = document.querySelector('.site-header');
  var hero = document.querySelector('.hero');
  if (header && hero) {
    var ticking = false;
    var update = function () {
      var heroEnd = hero.offsetHeight - header.offsetHeight;
      header.classList.toggle('is-light', window.scrollY > heroEnd);
      // El botón fijo de WhatsApp aparece cuando el CTA del hero ya no está a la vista
      document.body.classList.toggle('past-hero', window.scrollY > hero.offsetHeight * 0.7);
      ticking = false;
    };
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
    }, { passive: true });
    window.addEventListener('resize', update);
    update();
  }

  /* ---------- Servicios: detalle desplegable ---------- */
  document.querySelectorAll('.card-more').forEach(function (btn) {
    var panel = document.getElementById(btn.getAttribute('aria-controls'));
    if (!panel) return;

    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      btn.textContent = open ? 'Ver detalle' : 'Ocultar detalle';
      panel.hidden = open;
    });
  });

  /* ---------- Cómo cotizar: estados del diagrama ---------- */
  var frame = document.querySelector('.diagram .frame');
  var steps = Array.prototype.slice.call(document.querySelectorAll('.step'));
  var figNum = document.querySelector('.fig-num');
  var figText = document.querySelector('.fig-text');
  var captions = {
    1: 'Lo que nos cuentas: tu carga, el origen y el destino.',
    2: 'Cada carga se conecta con el equipo que le corresponde.',
    3: 'Todo ordenado y en camino, del origen al destino.'
  };

  function setState(n) {
    if (!frame) return;
    frame.setAttribute('data-state', n);
    steps.forEach(function (s) {
      var on = s.dataset.state === String(n);
      s.classList.toggle('is-active', on);
      s.setAttribute('aria-pressed', String(on));
    });
    if (figNum) figNum.textContent = n;
    if (figText) figText.textContent = captions[n];
  }

  steps.forEach(function (s) {
    s.addEventListener('click', function () { setState(Number(s.dataset.state)); });
  });

  // En escritorio el diagrama queda fijo y cambia a medida que lees cada paso
  if (frame && 'IntersectionObserver' in window && window.matchMedia('(min-width: 900px)').matches) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) setState(Number(entry.target.dataset.state));
      });
    }, { rootMargin: '-45% 0px -45% 0px' });
    steps.forEach(function (s) { io.observe(s); });
  }

  /* ---------- Campo rápido del pie ---------- */
  var quick = document.getElementById('quick-form');
  if (quick) {
    quick.addEventListener('submit', function (e) {
      e.preventDefault();
      var input = document.getElementById('q-carga');
      var text = input ? input.value.trim() : '';
      openWhatsApp(text
        ? 'Hola ' + COMPANY + ', necesito mover: ' + text + '.\nOrigen: \nDestino: '
        : serviceMessage());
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

    // Limpia el error de un campo apenas se corrige
    required.forEach(function (f) {
      var el = document.getElementById(f.id);
      var evt = el.tagName === 'SELECT' ? 'change' : 'input';
      el.addEventListener(evt, function () {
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
        openWhatsApp(message);
        status.textContent = 'Listo, abriendo WhatsApp con tu solicitud…';
      }
    });
  }

  /* ---------- Año en el pie ---------- */
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
})();
