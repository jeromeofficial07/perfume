// ── Navbar scroll effect ─────────────────────────────────────────────────────
const navbar = document.querySelector('.navbar');
window.addEventListener('scroll', () => {
  navbar?.classList.toggle('scrolled', window.scrollY > 60);
});

// ── Hamburger menu ───────────────────────────────────────────────────────────
const hamburger  = document.querySelector('.hamburger');
const navLinks   = document.querySelector('.nav-links');
hamburger?.addEventListener('click', () => {
  navLinks.classList.toggle('mobile-open');
  hamburger.classList.toggle('active');
});

// ── Search overlay ───────────────────────────────────────────────────────────
const searchToggle  = document.querySelector('.search-toggle');
const searchOverlay = document.querySelector('.search-overlay');
const closeSearch   = document.querySelector('.close-search');
const searchInput   = document.querySelector('.search-input-wrap input');
const searchResults = document.querySelector('.search-results');

searchToggle?.addEventListener('click', () => {
  searchOverlay.classList.add('active');
  setTimeout(() => searchInput?.focus(), 100);
});
closeSearch?.addEventListener('click', closeSearchFn);
searchOverlay?.addEventListener('click', e => { if (e.target === searchOverlay) closeSearchFn(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeSearchFn(); });

function closeSearchFn() {
  searchOverlay?.classList.remove('active');
  if (searchInput) searchInput.value = '';
  if (searchResults) searchResults.innerHTML = '';
}

let searchTimer;
searchInput?.addEventListener('input', () => {
  clearTimeout(searchTimer);
  const q = searchInput.value.trim();
  if (q.length < 2) { searchResults.innerHTML = ''; return; }
  searchTimer = setTimeout(async () => {
    const res  = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
    const data = await res.json();
    searchResults.innerHTML = data.length
      ? data.map(p => `
          <a href="/product/${p.id}" class="search-result-item" onclick="closeSearchFn()">
            <span>${p.name} <small style="color:var(--text-muted)">— ${p.brand}</small></span>
            <span style="color:var(--gold)">₹${p.price.toLocaleString()}</span>
          </a>`).join('')
      : '<p style="color:var(--text-muted);padding:.75rem 0">No results found.</p>';
  }, 300);
});

// ── Qty stepper ──────────────────────────────────────────────────────────────
document.querySelectorAll('.qty-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    const input = btn.parentElement.querySelector('.qty-input');
    let val = parseInt(input.value) || 1;
    if (btn.dataset.action === 'plus')  val = Math.min(val + 1, 99);
    if (btn.dataset.action === 'minus') val = Math.max(val - 1, 1);
    input.value = val;
  });
});

// ── Flash auto-dismiss ───────────────────────────────────────────────────────
document.querySelectorAll('.flash').forEach(el => {
  setTimeout(() => el.style.transition = 'opacity .5s', 3500);
  setTimeout(() => { el.style.opacity = '0'; setTimeout(() => el.remove(), 500); }, 4000);
});

// ── Intersection observer: fade-in cards ─────────────────────────────────────
const observer = new IntersectionObserver(entries => {
  entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visible'); } });
}, { threshold: 0.1 });

document.querySelectorAll('.product-card, .value-card').forEach(el => {
  el.style.opacity = '0';
  el.style.transform = 'translateY(20px)';
  el.style.transition = 'opacity .5s ease, transform .5s ease';
  observer.observe(el);
});

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.product-card.visible, .value-card.visible').forEach(el => {
    el.style.opacity = '1'; el.style.transform = 'translateY(0)';
  });
});

// Use MutationObserver for dynamically observed elements
const styleObserver = new MutationObserver(mutations => {
  mutations.forEach(m => {
    m.target.style.opacity = '1';
    m.target.style.transform = 'translateY(0)';
  });
});
document.querySelectorAll('.product-card, .value-card').forEach(el => {
  observer.observe(el);
});

// Simple workaround: just apply to visible after small delay
setTimeout(() => {
  document.querySelectorAll('.product-card, .value-card').forEach((el, i) => {
    setTimeout(() => { el.style.opacity = '1'; el.style.transform = 'translateY(0)'; }, i * 60);
  });
}, 200);

// ── Filter form auto-submit ───────────────────────────────────────────────────
document.querySelectorAll('.sort-select').forEach(sel => {
  sel.addEventListener('change', () => sel.closest('form')?.submit());
});