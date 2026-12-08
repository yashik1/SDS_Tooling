/* SDS Tooling Inc. - site interactions (no dependencies) */
(function () {
  'use strict';
  var d = document;

  /* Header: solid background after scrolling */
  var header = d.querySelector('.site-header');
  function onScroll() { if (header) header.classList.toggle('is-scrolled', window.scrollY > 24); }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  /* Mobile navigation */
  var toggle = d.querySelector('.nav-toggle');
  var nav = d.getElementById('site-nav');
  if (toggle && nav) {
    var setOpen = function (open) {
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      nav.classList.toggle('is-open', open);
      d.body.classList.toggle('nav-open', open);
    };
    toggle.addEventListener('click', function () { setOpen(toggle.getAttribute('aria-expanded') !== 'true'); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('is-open')) { setOpen(false); toggle.focus(); } });
    var mq = window.matchMedia('(min-width: 1121px)');
    var onMq = function (e) { if (e.matches) setOpen(false); };
    if (mq.addEventListener) mq.addEventListener('change', onMq); else mq.addListener(onMq);
  }

  /* Reveal-on-scroll */
  var items = d.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* Current year */
  d.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });

  /* Quote form */
  var form = d.getElementById('quote-form');
  if (!form) return;
  var status = form.querySelector('.form__status');
  var email = form.getAttribute('data-email');
  var endpoint = (form.getAttribute('data-endpoint') || '').trim();

  function show(kind, msg) {
    status.className = 'form__status is-' + kind;
    status.textContent = msg;
    status.setAttribute('tabindex', '-1');
    status.focus({ preventScroll: false });
  }

  form.querySelectorAll('input, textarea, select').forEach(function (el) {
    el.addEventListener('input', function () {
      var f = el.closest('.field');
      if (f && f.classList.contains('is-invalid') && el.checkValidity()) f.classList.remove('is-invalid');
    });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (form.website && form.website.value) return; // honeypot: bots fill this in

    var firstBad = null;
    form.querySelectorAll('[required]').forEach(function (el) {
      var ok = el.checkValidity();
      var f = el.closest('.field');
      if (f) f.classList.toggle('is-invalid', !ok);
      if (!ok && !firstBad) firstBad = el;
    });
    if (firstBad) { firstBad.focus(); return; }

    var data = new FormData(form);
    var btn = form.querySelector('button[type="submit"]');

    if (endpoint) {
      btn.disabled = true;
      fetch(endpoint, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
        .then(function (r) { if (!r.ok) throw new Error(r.status); })
        .then(function () {
          form.reset();
          show('success', 'Thank you! Your quote request has been sent. Our team will be in touch shortly.');
        })
        .catch(function () {
          show('error', 'Sorry, something went wrong sending your request. Please email us directly at ' + email + '.');
        })
        .then(function () { btn.disabled = false; });
      return;
    }

    /* No form backend configured: open the visitor's email app with the request pre-filled */
    var get = function (k) { return (data.get(k) || '').toString().trim(); };
    var subject = 'Quote request: ' + (get('service') || 'General inquiry') + ' (' + get('name') + ')';
    var body = [
      'Name: ' + get('name'),
      'Company: ' + (get('company') || '-'),
      'Email: ' + get('email'),
      'Phone: ' + (get('phone') || '-'),
      'Service: ' + (get('service') || '-'),
      'Timeline: ' + (get('timeline') || '-'),
      '',
      'Project details:',
      get('message')
    ].join('\n');
    window.location.href = 'mailto:' + email + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    show('success', 'Your email app should open with your request ready to send. If it doesn\'t, please email ' + email + '.');
  });
})();
