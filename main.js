/* =========================================================
   Ruta Robusta Transportes — interacción ligera
   - Menú móvil
   - Navegación suave por anclas
   - Detalle desplegable en tarjetas de servicios
   - Enlaces de WhatsApp con mensaje prellenado
   - Formulario de cotización -> WhatsApp / email (sin backend)
   - Encabezado: línea inferior al hacer scroll
   - Carrusel de la primera pantalla
   - Cotizador rápido -> WhatsApp
   - Galería: mosaico con visor a pantalla completa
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

  /* ---------- Primera pantalla: carrusel con títulos ---------- */
  var slider = document.getElementById('slider');
  if (slider) {
    var slides = Array.prototype.slice.call(slider.querySelectorAll('.slide'));
    var stops = Array.prototype.slice.call(slider.querySelectorAll('.slider-stops button'));
    var pauseBtn = slider.querySelector('.slider-pause');
    var active = 0;
    var userPaused = reduceMotion; // sin movimiento automático si el usuario lo pidió

    var go = function (i) {
      active = (i + slides.length) % slides.length;
      slides.forEach(function (s, n) {
        var on = n === active;
        s.classList.toggle('is-active', on);
        s.setAttribute('aria-hidden', String(!on));
        s.querySelectorAll('a, button').forEach(function (el) { el.tabIndex = on ? 0 : -1; });
      });
      stops.forEach(function (b, n) {
        if (n === active) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
      });
      schedule();
    };

    // El avance lo marca el fin de la barra de progreso (CSS), así la pausa
    // por puntero o foco congela barra y tiempo a la vez.
    var schedule = function () {
      slider.classList.toggle('is-playing', !userPaused);
      var bar = stops[active] && stops[active].querySelector('.stop-bar');
      if (bar) { bar.style.animation = 'none'; void bar.offsetWidth; bar.style.animation = ''; }
    };
    slider.addEventListener('animationend', function (e) {
      if (e.animationName === 'stop-fill' && !userPaused) go(active + 1);
    });

    stops.forEach(function (b, n) { b.addEventListener('click', function () { go(n); }); });
    slider.querySelectorAll('.slider-btn[data-dir]').forEach(function (b) {
      b.addEventListener('click', function () { go(active + Number(b.dataset.dir)); });
    });
    if (pauseBtn) {
      var syncPause = function () {
        pauseBtn.setAttribute('aria-pressed', String(userPaused));
        pauseBtn.setAttribute('aria-label', userPaused ? 'Reproducir carrusel' : 'Pausar carrusel');
      };
      pauseBtn.addEventListener('click', function () { userPaused = !userPaused; syncPause(); schedule(); });
      syncPause();
    }

    // Pausa mientras el puntero está sobre el texto o los controles, o el foco está dentro
    var hold = function (on) { slider.classList.toggle('is-paused', on); };
    slider.querySelectorAll('.slide-copy, .slider-nav').forEach(function (el) {
      el.addEventListener('mouseenter', function () { hold(true); });
      el.addEventListener('mouseleave', function () { hold(slider.contains(document.activeElement)); });
    });
    slider.addEventListener('focusin', function () { hold(true); });
    slider.addEventListener('focusout', function (e) { if (!slider.contains(e.relatedTarget)) hold(false); });

    // Flechas del teclado y deslizar con el dedo
    slider.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') go(active + 1);
      if (e.key === 'ArrowLeft') go(active - 1);
    });
    var startX = null;
    slider.addEventListener('touchstart', function (e) { startX = e.touches[0].clientX; }, { passive: true });
    slider.addEventListener('touchend', function (e) {
      if (startX === null) return;
      var dx = e.changedTouches[0].clientX - startX;
      if (Math.abs(dx) > 50) go(active + (dx < 0 ? 1 : -1));
      startX = null;
    }, { passive: true });

    go(0);
  }

  /* ---------- Cotizador rápido: chat con vista previa en vivo ---------- */
  var prompt = document.getElementById('prompt-form');
  if (prompt) {
    var chips = Array.prototype.slice.call(prompt.querySelectorAll('.prompt-chip'));
    var area = prompt.querySelector('textarea');
    var preview = document.getElementById('chat-preview');
    var bubble = preview && preview.parentElement;
    var chosen = '';

    var buildLines = function () {
      var lines = ['Hola ' + COMPANY + ', quiero cotizar un traslado.'];
      if (chosen) lines.push('Servicio: ' + chosen);
      var text = area.value.trim();
      if (text) lines.push('Detalle: ' + text);
      return lines;
    };

    var render = function () {
      if (!preview) return;
      preview.textContent = '';
      buildLines().forEach(function (line, n) {
        if (n) preview.appendChild(document.createElement('br'));
        var m = line.match(/^(Servicio|Detalle): /);
        if (m) {
          var b = document.createElement('strong');
          b.textContent = m[0];
          preview.appendChild(b);
          preview.appendChild(document.createTextNode(line.slice(m[0].length)));
        } else {
          preview.appendChild(document.createTextNode(line));
        }
      });
      prompt.classList.toggle('is-ready', Boolean(chosen || area.value.trim()));
    };

    // Pequeño pulso en la burbuja al cambiar el servicio
    var pulse = function () {
      if (!bubble || reduceMotion) return;
      bubble.classList.remove('is-pulse'); void bubble.offsetWidth; bubble.classList.add('is-pulse');
    };

    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var on = chip.getAttribute('aria-pressed') !== 'true';
        chips.forEach(function (c) { c.setAttribute('aria-pressed', 'false'); });
        chip.setAttribute('aria-pressed', String(on));
        chosen = on ? chip.dataset.service : '';
        render(); pulse();
      });
    });
    area.addEventListener('input', render);

    prompt.addEventListener('submit', function (e) {
      e.preventDefault();
      var url = waUrl(buildLines().join('\n'));
      var win = window.open(url, '_blank');
      if (win) { win.opener = null; } else { window.location.href = url; }
    });

    // Enter envía; Shift+Enter hace salto de línea
    area.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        prompt.requestSubmit();
      }
    });
    render();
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

  /* ---------- Galería: visor a pantalla completa ---------- */
  var lightbox = document.getElementById('lightbox');
  var photos = Array.prototype.slice.call(document.querySelectorAll('.bento-photo'));
  if (lightbox && photos.length && typeof lightbox.showModal === 'function') {
    var lbImg = lightbox.querySelector('.lightbox-img');
    var lbTitle = lightbox.querySelector('.lightbox-title');
    var shown = 0;
    var opener = null;

    var show = function (i) {
      shown = (i + photos.length) % photos.length;
      var src = photos[shown].querySelector('img');
      lbImg.src = src.currentSrc || src.src;
      lbImg.alt = src.alt;
      lbTitle.textContent = photos[shown].querySelector('.bento-title').textContent;
      lbImg.classList.remove('is-swap'); void lbImg.offsetWidth; lbImg.classList.add('is-swap');
    };

    photos.forEach(function (btn, n) {
      btn.addEventListener('click', function () {
        opener = btn;
        show(n);
        lightbox.showModal();
        document.documentElement.style.overflow = 'hidden';
      });
    });
    lightbox.querySelectorAll('[data-dir]').forEach(function (b) {
      b.addEventListener('click', function () { show(shown + Number(b.dataset.dir)); });
    });
    lightbox.querySelector('.lightbox-close').addEventListener('click', function () { lightbox.close(); });
    // Clic fuera de la foto cierra
    lightbox.addEventListener('click', function (e) { if (e.target === lightbox) lightbox.close(); });
    lightbox.addEventListener('close', function () {
      document.documentElement.style.overflow = '';
      if (opener) opener.focus();
    });
    lightbox.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') show(shown + 1);
      if (e.key === 'ArrowLeft') show(shown - 1);
    });
    var lbX = null;
    lightbox.addEventListener('touchstart', function (e) { lbX = e.touches[0].clientX; }, { passive: true });
    lightbox.addEventListener('touchend', function (e) {
      if (lbX === null) return;
      var dx = e.changedTouches[0].clientX - lbX;
      if (Math.abs(dx) > 50) show(shown + (dx < 0 ? 1 : -1));
      lbX = null;
    }, { passive: true });
  }

  /* ---------- iOS Safari solo aplica :active si hay un listener de touchstart ---------- */
  document.addEventListener('touchstart', function () {}, { passive: true });

  /* ---------- Cobertura: la ruta se dibuja al entrar (una vez) y el camión
     la recorre en bucle solo mientras está en pantalla ---------- */
  var routeDiagram = document.querySelector('.route-diagram');
  if (routeDiagram && 'IntersectionObserver' in window && !reduceMotion) {
    document.documentElement.classList.add('js');

    /* El camión sigue la curva de la carretera. El reloj es la animación CSS
       route-run (así queda en sincronía con la estela, los pulsos y las cargas):
       avanza durante el 85 % del ciclo y se inclina con la pendiente. */
    var routeLine = routeDiagram.querySelector('.dg-center');
    var routeCar = routeDiagram.querySelector('.route-run-car');
    var routeFrame = null;
    var routeLen = routeLine && routeLine.getTotalLength ? routeLine.getTotalLength() : 0;
    var ROUTE_W = 1024, ROUTE_H = 220, ROUTE_TILT = 0.6;

    function placeTruck(s) {
      var at = s * routeLen;
      var p = routeLine.getPointAtLength(at);
      var a = routeLine.getPointAtLength(Math.max(0, at - 4));
      var b = routeLine.getPointAtLength(Math.min(routeLen, at + 4));
      var angle = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI * ROUTE_TILT;
      routeCar.style.left = (p.x / ROUTE_W * 100) + '%';
      routeCar.style.top = (p.y / ROUTE_H * 100) + '%';
      routeCar.style.transform = 'rotate(' + angle.toFixed(2) + 'deg)';
    }
    function driveTruck() {
      var anim = routeCar.getAnimations()[0];
      var progress = anim ? anim.effect.getComputedTiming().progress : 0;
      placeTruck(Math.min((progress || 0) / 0.85, 1));
      routeFrame = requestAnimationFrame(driveTruck);
    }
    function setTruckRunning(on) {
      if (!routeLen || !routeCar.getAnimations) return;
      if (on && routeFrame === null) routeFrame = requestAnimationFrame(driveTruck);
      if (!on && routeFrame !== null) { cancelAnimationFrame(routeFrame); routeFrame = null; }
    }

    var routeObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) routeDiagram.classList.add('is-drawn');
        routeDiagram.classList.toggle('is-live', entry.isIntersecting);
        setTruckRunning(entry.isIntersecting);
      });
    }, { threshold: 0.4 });
    routeObserver.observe(routeDiagram);
  }

  /* ---------- Año en el pie ---------- */
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
})();
