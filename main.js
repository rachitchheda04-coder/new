/**
 * FlowDesk landing page — conversion optimisation scripts
 *
 * Techniques applied:
 *  1. Annual/monthly billing toggle with live price update
 *  2. Scroll-triggered fade-in animations (IntersectionObserver)
 *  3. CTA click tracking stubs (swap for GA4 / Segment calls)
 *  4. Sticky nav active-link highlighting
 *  5. Preference-safe: respects prefers-reduced-motion
 */

/* ── 1. Billing toggle ─────────────────────────────────────── */
(function initBillingToggle() {
  const btnMonthly = document.getElementById('toggle-monthly');
  const btnAnnual  = document.getElementById('toggle-annual');
  if (!btnMonthly || !btnAnnual) return;

  const priceEls = document.querySelectorAll('.price-amount[data-monthly]');

  function setMode(mode) {
    const isAnnual = mode === 'annual';

    btnMonthly.classList.toggle('active', !isAnnual);
    btnAnnual.classList.toggle('active',  isAnnual);
    btnMonthly.setAttribute('aria-pressed', String(!isAnnual));
    btnAnnual.setAttribute('aria-pressed',  String(isAnnual));

    priceEls.forEach(el => {
      const val = isAnnual ? el.dataset.annual : el.dataset.monthly;
      if (val) {
        // Brief fade for price change
        el.style.opacity = '0';
        setTimeout(() => {
          el.textContent = val;
          el.style.opacity = '1';
        }, 150);
      }
    });
  }

  btnMonthly.addEventListener('click', () => setMode('monthly'));
  btnAnnual.addEventListener('click',  () => setMode('annual'));
})();


/* ── 2. Scroll-triggered animations ───────────────────────── */
(function initScrollAnimations() {
  // Respect reduced-motion preference
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const style = document.createElement('style');
  style.textContent = `
    .reveal { opacity: 0; transform: translateY(24px); transition: opacity .5s ease, transform .5s ease; }
    .reveal.visible { opacity: 1; transform: translateY(0); }
  `;
  document.head.appendChild(style);

  const targets = document.querySelectorAll(
    '.feature-card, .testimonial-card, .pricing-card, .stat'
  );

  targets.forEach(el => el.classList.add('reveal'));

  const observer = new IntersectionObserver(
    entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
  );

  targets.forEach(el => observer.observe(el));
})();


/* ── 3. CTA click tracking ────────────────────────────────── */
(function initTracking() {
  const ctaMap = {
    'main-cta':   'hero_cta_click',
    'bottom-cta': 'footer_cta_click',
  };

  Object.entries(ctaMap).forEach(([id, event]) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener('click', () => {
      // Replace with your analytics call, e.g.:
      // gtag('event', event, { event_category: 'CTA' });
      // analytics.track(event);
      console.info('[FlowDesk Analytics]', event);
    });
  });
})();


/* ── 4. Active nav link on scroll ────────────────────────── */
(function initActiveNav() {
  const sections = document.querySelectorAll('section[id]');
  const navLinks = document.querySelectorAll('.nav-links a[href^="#"]');
  if (!sections.length || !navLinks.length) return;

  const observer = new IntersectionObserver(
    entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          navLinks.forEach(link => {
            const active = link.getAttribute('href') === `#${entry.target.id}`;
            link.style.color = active ? 'var(--brand)' : '';
            link.style.fontWeight = active ? '600' : '';
          });
        }
      });
    },
    { threshold: 0.4 }
  );

  sections.forEach(s => observer.observe(s));
})();
