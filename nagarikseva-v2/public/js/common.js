/* NagarikSeva — Shared JS: API client, toast, helpers */

const API = 'http://localhost:5000/api';

/* ── TOAST ─────────────────────────────────────────────── */
function showToast(msg, type = 'success') {
  let t = document.getElementById('toast');
  if (!t) {
    t = document.createElement('div');
    t.id = 'toast'; t.className = 'toast';
    document.body.appendChild(t);
  }
  const icons = { success: '✓', error: '✕', info: 'ℹ' };
  t.innerHTML = `<span style="font-size:15px">${icons[type]||'✓'}</span> ${msg}`;
  t.className = `toast toast-${type} show`;
  clearTimeout(t._timer);
  t._timer = setTimeout(() => t.classList.remove('show'), 4000);
}

/* ── API FETCH ─────────────────────────────────────────── */
async function apiFetch(path, opts = {}) {
  try {
    const res = await fetch(API + path, {
      headers: { 'Content-Type': 'application/json' },
      ...opts,
      body: opts.body ? JSON.stringify(opts.body) : undefined
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Request failed');
    return data;
  } catch (e) {
    throw e;
  }
}

/* ── DATE FORMAT ───────────────────────────────────────── */
function fmtDate(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  return d.toLocaleDateString('en-IN', { day:'numeric', month:'short', year:'numeric' });
}

function timeAgo(iso) {
  const diff = Date.now() - new Date(iso).getTime();
  const m = Math.floor(diff / 60000);
  if (m < 1) return 'just now';
  if (m < 60) return `${m}m ago`;
  const h = Math.floor(m / 60);
  if (h < 24) return `${h}h ago`;
  return fmtDate(iso);
}

/* ── STATUS PILL ────────────────────────────────────────── */
function pill(status) {
  const map = {
    'Approved':'pill-green','Resolved':'pill-green','Paid':'pill-green',
    'Pending':'pill-amber','Open':'pill-amber','Assigned':'pill-amber',
    'Under Review':'pill-blue','In Progress':'pill-blue',
    'Rejected':'pill-red','Closed':'pill-gray',
  };
  const cls = map[status] || 'pill-gray';
  return `<span class="pill ${cls}">${status}</span>`;
}

/* ── PRIORITY BADGE ─────────────────────────────────────── */
function priorityBadge(p) {
  const map = {
    'High':'background:#FEE2E2;color:#991B1B',
    'Emergency':'background:#FEE2E2;color:#991B1B',
    'Medium':'background:#FEF3C7;color:#92400E',
    'Low':'background:#DCFCE7;color:#166534',
  };
  const style = map[p] || map['Low'];
  return `<span style="${style};padding:3px 9px;border-radius:20px;font-size:10px;font-weight:700;">${p}</span>`;
}

/* ── NAV ACTIVE LINK ────────────────────────────────────── */
(function setActiveNav() {
  const path = window.location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-link').forEach(a => {
    const href = a.getAttribute('href') || '';
    if (href === path || (path === 'index.html' && href === 'index.html') ||
        (path === '' && href === 'index.html')) {
      a.classList.add('active');
    }
  });
})();

/* ── SCROLL FADE ────────────────────────────────────────── */
const fadeObs = new IntersectionObserver(entries => {
  entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visible'); fadeObs.unobserve(e.target); } });
}, { threshold: 0.08 });

document.querySelectorAll('.fade').forEach(el => {
  el.style.cssText += 'opacity:0;transform:translateY(20px);transition:opacity .55s,transform .55s;';
  el.classList.add = (function(orig) {
    return function(cls) {
      orig.call(this, cls);
      if (cls === 'visible') { this.style.opacity = 1; this.style.transform = 'translateY(0)'; }
    };
  })(el.classList.add.bind(el));
  fadeObs.observe(el);
});

/* ── LOADING BUTTON ─────────────────────────────────────── */
function setLoading(btn, loading) {
  if (loading) {
    btn._orig = btn.innerHTML;
    btn.innerHTML = `<span class="spinner"></span> Processing...`;
    btn.disabled = true;
  } else {
    btn.innerHTML = btn._orig || btn.innerHTML;
    btn.disabled = false;
  }
}
