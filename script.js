/* ============================================
   24STANKI.RU — Main Script 2026
   Scroll animations, counters, nav, hamburger
   ============================================ */

/* Ставится синхронно до первой отрисовки: CSS-правила
   :where(html.js) .reveal/.stagger скрывают контент только когда JS реально работает */
document.documentElement.classList.add('js');

/* === METRICA CONTACT GOALS ===
   Делегированный обработчик: одна цель на клик, без preventDefault — переход работает */
document.addEventListener('click', (e) => {
  const link = e.target.closest('a[href]');
  if (!link || typeof window.ym !== 'function') return;
  const href = link.getAttribute('href') || '';
  let goal = null;
  if (href.startsWith('tel:')) goal = 'tel_click';
  else if (href.includes('wa.me') || href.includes('whatsapp')) goal = 'wa_click';
  else if (href.includes('t.me') || href.includes('telegram.me')) goal = 'tg_click';
  if (goal) window.ym(104014471, 'reachGoal', goal);
});

document.addEventListener('DOMContentLoaded', () => {

  /* === SCROLL REVEAL (Intersection Observer) === */
  const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        revealObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1, rootMargin: '0px 0px -40px 0px' });

  document.querySelectorAll('.reveal, .reveal-left, .reveal-right, .reveal-scale, .stagger').forEach(el => {
    // Уже во вьюпорте при загрузке — reveal сразу. Иначе высокий блок (напр. .portfolio-grid ~5400px)
    // не набирает ratio 0.1 и первый экран остаётся opacity:0
    const rect = el.getBoundingClientRect();
    if (rect.top < window.innerHeight && rect.bottom > 0) {
      el.classList.add('visible');
    } else {
      revealObserver.observe(el);
    }
  });

  /* === ANIMATED COUNTERS === */
  function animateCounter(el, target, duration = 2000) {
    const start = performance.now();
    const suffix = el.dataset.suffix || '+';
    const update = (now) => {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      const current = Math.floor(eased * target);
      el.textContent = current.toLocaleString('ru-RU') + (progress >= 1 ? suffix : '');
      if (progress < 1) requestAnimationFrame(update);
    };
    requestAnimationFrame(update);
  }

  const counterObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const target = parseInt(entry.target.dataset.target, 10);
        if (target) animateCounter(entry.target, target);
        counterObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.5 });

  document.querySelectorAll('[data-target]').forEach(el => {
    counterObserver.observe(el);
  });

  /* === STICKY NAV === */
  const nav = document.querySelector('.nav');
  if (nav) {
    let lastScroll = 0;
    window.addEventListener('scroll', () => {
      const currentScroll = window.scrollY;
      if (currentScroll > 60) {
        nav.classList.add('scrolled');
      } else {
        nav.classList.remove('scrolled');
      }
      lastScroll = currentScroll;
    }, { passive: true });
  }

  /* === HAMBURGER MENU === */
  const hamburger = document.querySelector('.hamburger');
  const mobileMenu = document.querySelector('.nav-mobile');
  if (hamburger && mobileMenu) {
    hamburger.addEventListener('click', () => {
      hamburger.classList.toggle('active');
      mobileMenu.classList.toggle('active');
      document.body.style.overflow = mobileMenu.classList.contains('active') ? 'hidden' : '';
    });
    mobileMenu.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        hamburger.classList.remove('active');
        mobileMenu.classList.remove('active');
        document.body.style.overflow = '';
      });
    });
  }

  /* === SMOOTH SCROLL for anchor links === */
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', (e) => {
      const target = document.querySelector(anchor.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });

  /* === PORTFOLIO FILTER === */
  const filterBtns = document.querySelectorAll('.filter-btn');
  const portfolioCards = document.querySelectorAll('.portfolio-card');
  if (filterBtns.length && portfolioCards.length) {
    filterBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        filterBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const filter = btn.dataset.filter;
        portfolioCards.forEach(card => {
          if (filter === 'all' || card.dataset.category === filter) {
            card.style.display = '';
            setTimeout(() => card.style.opacity = '1', 50);
          } else {
            card.style.opacity = '0';
            setTimeout(() => card.style.display = 'none', 300);
          }
        });
      });
    });
  }

  /* === VIDEO SOUND TOGGLE === */
  const soundBtn = document.getElementById('soundToggle');
  const heroVideo = document.getElementById('heroVideo');
  if (soundBtn && heroVideo) {
    soundBtn.addEventListener('click', () => {
      if (heroVideo.muted) {
        heroVideo.muted = false;
        heroVideo.volume = 0.5;
        soundBtn.textContent = '🔊 Выключить звук';
      } else {
        heroVideo.muted = true;
        soundBtn.textContent = '🔇 Включить звук';
      }
    });
  }

  /* === ICON FALLBACK: страницы без icons.js === */
  const iconNodes = document.querySelectorAll('.service-icon, .trust-icon, .icon, .hero-badge');
  const hasEmptyIcons = Array.prototype.some.call(iconNodes, el => !el.querySelector('svg'));
  if (hasEmptyIcons && typeof replaceEmojiIcons !== 'function') {
    const iconScript = document.createElement('script');
    iconScript.src = 'icons.js';
    iconScript.onload = () => {
      if (typeof replaceEmojiIcons === 'function') replaceEmojiIcons();
    };
    document.body.appendChild(iconScript);
  }

  /* === STICKY CTA BAR === */
  const stickyCta = document.querySelector('.sticky-cta-bar');
  if (stickyCta) {
    let ctaTicking = false;
    let lastCtaY = window.scrollY;
    const updateStickyCta = () => {
      ctaTicking = false;
      const y = window.scrollY;
      const goingDown = y > lastCtaY;
      lastCtaY = y;
      if (y > 400 && goingDown) stickyCta.classList.add('is-visible');
      else if (y <= 400) stickyCta.classList.remove('is-visible');
    };
    window.addEventListener('scroll', () => {
      if (!ctaTicking) {
        ctaTicking = true;
        requestAnimationFrame(updateStickyCta);
      }
    }, { passive: true });
    updateStickyCta();
  }

  /* === LAZY LOAD IMAGES === */
  document.querySelectorAll('img[loading="lazy"]').forEach(img => {
    if (img.complete) {
      img.classList.add('loaded');
    } else {
      img.addEventListener('load', () => img.classList.add('loaded'));
    }
  });

  /* === GEO MAP: КУДА ДОЕЗЖАЕМ ===
     Строит SVG-карту из window.FOCUS_REGIONS (data/regions-focus.js).
     Нет элемента/данных — карта пропускается, остаётся текстовый список .map-regions-fallback. */
  function initGeoMap() {
    const svg = document.querySelector('.geo-map-svg');
    const data = window.FOCUS_REGIONS;
    if (!svg || !data || !Array.isArray(data.features) || !data.features.length) return;

    const NS = 'http://www.w3.org/2000/svg';
    const W = 520;
    const H = 460;
    const COS = Math.cos(55.7 * Math.PI / 180);
    const PAD = 0.08;
    const status = document.querySelector('.map-status');
    const defaultStatus = status ? status.textContent : '';
    const shortNames = {
      'Москва': 'Москва',
      'Московская область': 'МО',
      'Тверская область': 'Тверь',
      'Ярославская область': 'Ярославль',
      'Владимирская область': 'Владимир',
      'Рязанская область': 'Рязань',
      'Тульская область': 'Тула',
      'Калужская область': 'Калуга',
      'Смоленская область': 'Смоленск'
    };
    // Подпись МО смещена от Москвы, чтобы не перекрывать её; точка внутри полигона МО.
    const labelOverrides = { 'Московская область': [36.2, 55.6] };

    let minLon = Infinity;
    let maxLon = -Infinity;
    let minLat = Infinity;
    let maxLat = -Infinity;
    data.features.forEach((f) => {
      f.geometry.coordinates.forEach((ring) => {
        ring.forEach(([lon, lat]) => {
          if (lon < minLon) minLon = lon;
          if (lon > maxLon) maxLon = lon;
          if (lat < minLat) minLat = lat;
          if (lat > maxLat) maxLat = lat;
        });
      });
    });

    const spanX = (maxLon - minLon) * COS;
    const spanY = maxLat - minLat;
    const scale = Math.min((W * (1 - 2 * PAD)) / spanX, (H * (1 - 2 * PAD)) / spanY);
    const offsetX = (W - spanX * scale) / 2;
    const offsetY = (H - spanY * scale) / 2;
    const project = (lon, lat) => [
      offsetX + (lon - minLon) * COS * scale,
      offsetY + (maxLat - lat) * scale
    ];
    const make = (tag, attrs) => {
      const el = document.createElementNS(NS, tag);
      Object.keys(attrs).forEach((k) => el.setAttribute(k, attrs[k]));
      return el;
    };

    // Соседи снизу, МО над ними, Москва — последней (полигон Москвы лежит внутри МО).
    const rank = (f) => (f.properties.name === 'Москва' ? 2 : f.properties.role === 'center' ? 1 : 0);
    const features = data.features.slice().sort((a, b) => rank(a) - rank(b));

    const paths = [];
    const labels = [];
    features.forEach((f) => {
      const p = f.properties;
      const ring = f.geometry.coordinates[0];
      const d = ring
        .map(([lon, lat], i) => {
          const [x, y] = project(lon, lat);
          return (i ? 'L' : 'M') + x.toFixed(1) + ',' + y.toFixed(1);
        })
        .join(' ') + ' Z';
      const path = make('path', {
        d: d,
        class: 'map-region',
        'data-region': p.name,
        'data-role': p.role,
        tabindex: '0',
        'aria-label': p.name + ' — ' + p.etaNote
      });
      svg.appendChild(path);
      paths.push(path);

      const [lx, ly] = project(...(labelOverrides[p.name] || p.labelPoint));
      const label = make('text', {
        x: lx.toFixed(1),
        y: (ly + 3.5).toFixed(1),
        class: 'map-label',
        'data-label-for': p.name,
        'aria-hidden': 'true'
      });
      label.textContent = shortNames[p.name] || p.name;
      labels.push(label);
    });
    labels.forEach((label) => svg.appendChild(label));

    const setStatus = (text, active) => {
      if (!status) return;
      status.textContent = text;
      status.classList.toggle('is-active', !!active);
    };
    const reset = () => {
      paths.forEach((p) => p.classList.remove('is-active'));
      labels.forEach((l) => l.classList.remove('is-active'));
      setStatus(defaultStatus, false);
    };
    const activate = (path) => {
      const name = path.getAttribute('data-region');
      const f = data.features.find((item) => item.properties.name === name);
      if (!f) return;
      reset();
      path.classList.add('is-active');
      labels.forEach((l) => {
        if (l.getAttribute('data-label-for') === name) l.classList.add('is-active');
      });
      setStatus(f.properties.etaNote + ': ' + name, true);
    };

    paths.forEach((path) => {
      path.addEventListener('mouseenter', () => activate(path));
      path.addEventListener('mouseleave', reset);
      path.addEventListener('focus', () => activate(path));
      path.addEventListener('blur', reset);
      path.addEventListener('click', (e) => {
        e.stopPropagation();
        activate(path);
      });
    });
    svg.addEventListener('click', reset);

    document.documentElement.classList.add('geo-ready');
  }
  initGeoMap();

});
