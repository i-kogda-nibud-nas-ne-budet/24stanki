// SVG icon definitions for replacing emoji icons
const ICONS = {
  lightning: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>',
  factory: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 20V8l4 4V8l4 4V4h8v16z"/><path d="M14 8h2v4h-2z"/></svg>',
  clipboard: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4h2a2 2 0 012 2v14a2 2 0 01-2 2H6a2 2 0 01-2-2V6a2 2 0 012-2h2"/><rect x="8" y="2" width="8" height="4" rx="1" ry="1"/></svg>',
  clock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
  money: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/></svg>',
  shield: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
  wrench: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a1 1 0 000 1.4l1.6 1.6a1 1 0 001.4 0l3.77-3.77a6 6 0 01-7.94 7.94l-6.91 6.91a2.12 2.12 0 01-3-3l6.91-6.91a6 6 0 017.94-7.94l-3.76 3.76z"/></svg>',
  gear: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 012.83-2.83l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 014 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z"/></svg>',
  bolt: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/><circle cx="5" cy="12" r="1"/><line x1="12" y1="12" x2="19" y2="12"/><line x1="5" y1="12" x2="12" y2="12"/></svg>',
  saw: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 18l6-6-6-6"/><path d="M4 6h16"/><path d="M4 12h10"/><path d="M4 18h6"/></svg>',
  ruler: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.73 18l-8-14a2 2 0 00-3.48 0l-8 14A2 2 0 004 21h16a2 2 0 001.73-3z"/><line x1="12" y1="9" x2="12" y2="13"/></svg>',
  scissors: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><line x1="20" y1="4" x2="8.12" y2="15.88"/><line x1="14.47" y1="14.48" x2="20" y2="20"/><line x1="8.12" y1="8.12" x2="12" y2="12"/></svg>',
  fist: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 11V6a2 2 0 00-4 0v5"/><path d="M14 10V4a2 2 0 00-4 0v7"/><path d="M10 10.5V6a2 2 0 00-4 0v8"/><path d="M18 8a2 2 0 014 0v5a8 8 0 01-8 8H12a8 8 0 01-8-8V8a2 2 0 014 0"/></svg>',
  search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
  tools: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a1 1 0 000 1.4l1.6 1.6a1 1 0 001.4 0l3.77-3.77a6 6 0 01-7.94 7.94l-6.91 6.91a2.12 2.12 0 01-3-3l6.91-6.91a6 6 0 017.94-7.94l-3.76 3.76z"/></svg>',
  truck: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="1" y="3" width="15" height="13"/><polygon points="16 8 20 8 23 11 23 16 16 16 16 8"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/></svg>',
  package: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="16.5" y1="9.4" x2="7.5" y2="4.21"/><path d="M21 16V8a2 2 0 00-1-1.73l-7-4a2 2 0 00-2 0l-7 4A2 2 0 003 8v8a2 2 0 001 1.73l7 4a2 2 0 002 0l7-4A2 2 0 0021 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>',
  siren: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12h2"/><path d="M20 12h2"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="M4.93 4.93l1.41 1.41"/><path d="M17.66 17.66l1.41 1.41"/><path d="M2 12a10 10 0 0010 10"/><path d="M12 2a10 10 0 00-10 10"/></svg>',
  car: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 16H9m10 0h3v-3.15a1 1 0 00-.84-.99L16 11l-2.7-6a1 1 0 00-.89-.56H5.24a1 1 0 00-.89.56L1.64 11l-3.16.61A1 1 0 00-2.36 12.85V16h3"/><circle cx="6.5" cy="16.5" r="2.5"/><circle cx="16.5" cy="16.5" r="2.5"/></svg>',
  pin: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>',
  phone: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07 19.5 19.5 0 01-6-6 19.79 19.79 0 01-3.07-8.67A2 2 0 014.11 2h3a2 2 0 012 1.72 12.84 12.84 0 00.7 2.81 2 2 0 01-.45 2.11L8.09 9.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45 12.84 12.84 0 002.81.7A2 2 0 0122 16.92z"/></svg>',
  mobile: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="2" width="14" height="20" rx="2" ry="2"/><line x1="12" y1="18" x2="12.01" y2="18"/></svg>',
  telegram: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2L11 13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>',
  email: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>',
  monitor: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>',
  calendar: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
  warning: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
  chat: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>'
};

// Emoji to icon name mapping
const EMOJI_MAP = {
  '⚡': 'lightning',
  '🏭': 'factory',
  '📋': 'clipboard',
  '⏱️': 'clock',
  '⏱': 'clock',
  '💰': 'money',
  '🛡️': 'shield',
  '🛡': 'shield',
  '🔧': 'wrench',
  '⚙️': 'gear',
  '⚙': 'gear',
  '🔩': 'bolt',
  '🪚': 'saw',
  '📐': 'ruler',
  '✂️': 'scissors',
  '✂': 'scissors',
  '💪': 'fist',
  '🔍': 'search',
  '🛠️': 'tools',
  '🛠': 'tools',
  '🚚': 'truck',
  '📦': 'package',
  '🚨': 'siren',
  '🚗': 'car',
  '📍': 'pin',
  '📞': 'phone',
  '📱': 'mobile',
  '✈️': 'telegram',
  '✈': 'telegram',
  '📧': 'email',
  '🖥️': 'monitor',
  '🖥': 'monitor',
  '📅': 'calendar',
  '⚠': 'warning',
  '💬': 'chat'
};

function createSVGIcon(name, size) {
  const svg = document.createElement('div');
  svg.innerHTML = ICONS[name] || '';
  const el = svg.firstElementChild;
  if (el) {
    el.style.width = size + 'px';
    el.style.height = size + 'px';
    el.style.display = 'inline-block';
    el.style.verticalAlign = 'middle';
    el.style.flexShrink = '0';
  }
  return el;
}

var SERVICE_RULES = [
  [/гильотин/, 'scissors'],
  [/листогиб/, 'ruler'],
  [/профилегиб/, 'ruler'],
  [/вальц/, 'gear'],
  [/арматурогиб/, 'bolt'],
  [/ручн/, 'tools'],
  [/трубогиб/, 'wrench'],
  [/лент|пил/, 'saw'],
  [/диагностик/, 'search'],
  [/наладк|обслуживан/, 'gear'],
  [/выезд/, 'truck'],
  [/гидропресс/, 'wrench']
];

var TRUST_RULES = [
  [/выезд|день|\bмо\b|час/, 'truck'],
  [/диагност|точн/, 'search'],
  [/срок/, 'clock'],
  [/опыт|лет|станков/, 'factory']
];

function pickIcon(rules, text, fallback) {
  for (var i = 0; i < rules.length; i++) {
    if (rules[i][0].test(text)) return rules[i][1];
  }
  return fallback;
}

function serviceIconName(el) {
  var card = el.closest('.service-card') || el.parentElement;
  var title = card ? card.querySelector('h3, h4, .service-title') : null;
  var text = ((title && title.textContent) || (card && card.textContent) || '').toLowerCase();
  return pickIcon(SERVICE_RULES, text, 'wrench');
}

function trustIconName(el) {
  var parent = el.parentElement;
  var text = ((parent && parent.textContent) || '').toLowerCase();
  return pickIcon(TRUST_RULES, text, 'shield');
}

function contextIconName(el) {
  if (el.closest('.phone-widget, .cta-call')) return 'phone';
  if (el.closest('.whatsapp')) return 'chat';
  if (el.closest('.telegram')) return 'telegram';
  if (el.closest('.email-widget')) return 'email';
  var widget = el.closest('.contact-widget');
  if (widget) {
    var link = widget.closest('a[href]') || widget.querySelector('a[href]');
    var href = (link && link.getAttribute('href')) || '';
    if (href.indexOf('tel:') === 0) return 'phone';
    if (href.indexOf('wa.me') !== -1) return 'chat';
    if (href.indexOf('t.me') !== -1) return 'telegram';
    if (href.indexOf('mailto:') === 0) return 'email';
    return 'chat';
  }
  return 'chat';
}

// Replace emojis (and empty containers left after emoji removal) with SVG icons
function replaceEmojiIcons() {
  // Elements where emoji is the only content
  document.querySelectorAll('.service-icon, .trust-icon, .blog-card-image').forEach(function(el) {
    if (el.querySelector('svg')) return;
    var text = el.textContent.trim();
    var iconName = EMOJI_MAP[text] || (el.dataset.icon && ICONS[el.dataset.icon] ? el.dataset.icon : null);
    if (!iconName && el.classList.contains('service-icon')) iconName = serviceIconName(el);
    else if (!iconName && el.classList.contains('trust-icon')) iconName = trustIconName(el);
    if (!iconName && el.classList.contains('blog-card-image')) return;
    if (iconName && ICONS[iconName]) {
      el.textContent = '';
      el.appendChild(createSVGIcon(iconName, 24));
    }
  });
  // hero-badge: emoji at start, followed by text; otherwise lightning before text
  document.querySelectorAll('.hero-badge').forEach(function(el) {
    if (el.querySelector('svg')) return;
    var text = el.textContent;
    for (var emoji in EMOJI_MAP) {
      if (text.indexOf(emoji) === 0) {
        var iconName = EMOJI_MAP[emoji];
        if (ICONS[iconName]) {
          el.textContent = '';
          el.appendChild(createSVGIcon(iconName, 16));
          el.appendChild(document.createTextNode(' ' + text.substring(emoji.length).trim()));
        }
        return;
      }
    }
    var name = el.dataset.icon && ICONS[el.dataset.icon] ? el.dataset.icon : 'lightning';
    var label = text.trim();
    el.textContent = '';
    el.appendChild(createSVGIcon(name, 16));
    if (label) el.appendChild(document.createTextNode(' ' + label));
  });
  // Icon spans (smaller)
  document.querySelectorAll('.icon').forEach(function(el) {
    if (el.querySelector('svg')) return;
    var text = el.textContent.trim();
    var iconName = EMOJI_MAP[text] || (el.dataset.icon && ICONS[el.dataset.icon] ? el.dataset.icon : null);
    if (!iconName) iconName = contextIconName(el);
    if (iconName && ICONS[iconName]) {
      el.textContent = '';
      el.appendChild(createSVGIcon(iconName, 18));
    }
  });
}

document.addEventListener('DOMContentLoaded', replaceEmojiIcons);
