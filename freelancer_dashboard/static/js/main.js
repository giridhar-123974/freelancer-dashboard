/* ============================================================
   LancerFlow — main.js
   Global JavaScript utilities
   ============================================================ */

'use strict';

// ---- Auto-dismiss flash messages ----
document.addEventListener('DOMContentLoaded', function () {
  const alerts = document.querySelectorAll('[data-auto-dismiss]');
  alerts.forEach(el => {
    const delay = parseInt(el.dataset.autoDismiss, 10) || 4000;
    setTimeout(() => {
      el.style.transition = 'opacity 0.4s';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 400);
    }, delay);
  });

  // ---- Apply .input-field class to all bare form inputs ----
  const formInputs = document.querySelectorAll(
    'input:not([type="submit"]):not([type="checkbox"]):not([type="radio"]):not([type="file"]):not([type="hidden"]):not(.no-style), select:not(.no-style), textarea:not(.no-style)'
  );
  formInputs.forEach(el => {
    if (!el.classList.contains('input-field') && !el.closest('[data-no-style]')) {
      el.classList.add('input-field');
    }
  });

  // ---- Confirm-delete forms ----
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', e => {
      if (!confirm(el.dataset.confirm || 'Are you sure?')) e.preventDefault();
    });
  });

  // ---- Smooth scroll for anchor links ----
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
      const target = document.querySelector(a.getAttribute('href'));
      if (target) { e.preventDefault(); target.scrollIntoView({ behavior: 'smooth' }); }
    });
  });

  // ---- Avatar preview ----
  const avatarInput = document.querySelector('input[type="file"][name="avatar"], #id_avatar');
  if (avatarInput) {
    avatarInput.style.display = 'none';
    avatarInput.addEventListener('change', function () {
      const file = this.files[0];
      if (!file) return;
      const img = document.querySelector('.avatar-preview');
      if (img) {
        const reader = new FileReader();
        reader.onload = e => img.src = e.target.result;
        reader.readAsDataURL(file);
      }
    });
  }

  // ---- Tooltip initialise (title attribute fallback) ----
  document.querySelectorAll('[title]').forEach(el => {
    el.addEventListener('mouseenter', () => {
      if (el.dataset.tooltipActive) return;
    });
  });
});

// ---- Chart.js global defaults ----
if (typeof Chart !== 'undefined') {
  Chart.defaults.color = '#94A3B8';
  Chart.defaults.font.family = "'Inter', sans-serif";
  Chart.defaults.font.size = 12;
  Chart.defaults.plugins.legend.labels.usePointStyle = true;
  Chart.defaults.plugins.legend.labels.boxWidth = 8;
}

// ---- Utility: format currency ----
function formatCurrency(amount, currency = 'INR') {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency,
    minimumFractionDigits: 2,
  }).format(amount);
}

// ---- Utility: debounce ----
function debounce(fn, delay = 300) {
  let timer;
  return function (...args) {
    clearTimeout(timer);
    timer = setTimeout(() => fn.apply(this, args), delay);
  };
}

// ---- AJAX: get tasks for a project (Time Tracker) ----
function loadProjectTasks(projectId, targetSelectId) {
  const select = document.getElementById(targetSelectId);
  if (!select || !projectId) return;
  fetch(`/timetracker/tasks/?project_id=${encodeURIComponent(projectId)}`)
    .then(r => r.json())
    .then(data => {
      select.innerHTML = '<option value="">No specific task</option>';
      (data.tasks || []).forEach(t => {
        const opt = document.createElement('option');
        opt.value = t.id;
        opt.textContent = t.title;
        select.appendChild(opt);
      });
    })
    .catch(() => {});
}

// ---- Live invoice total calculator ----
function initInvoiceCalculator() {
  function recalc() {
    let subtotal = 0;
    document.querySelectorAll('.item-row').forEach(row => {
      const qty  = parseFloat(row.querySelector('[name*="-quantity"]')?.value) || 0;
      const rate = parseFloat(row.querySelector('[name*="-rate"]')?.value) || 0;
      const lineTotal = qty * rate;
      subtotal += lineTotal;
      const el = row.querySelector('.item-total');
      if (el) el.textContent = '₹' + lineTotal.toFixed(2);
    });
    const taxPct = parseFloat(document.querySelector('[name="tax_percent"]')?.value) || 0;
    const tax = subtotal * taxPct / 100;
    const total = subtotal + tax;
    const sub = document.getElementById('subtotal-display');
    const taxEl = document.getElementById('tax-display');
    const totEl = document.getElementById('total-display');
    if (sub) sub.textContent = '₹' + subtotal.toFixed(2);
    if (taxEl) taxEl.textContent = '₹' + tax.toFixed(2);
    if (totEl) totEl.textContent = '₹' + total.toFixed(2);
  }

  document.addEventListener('input', e => {
    if (e.target.closest('.item-row') || e.target.name === 'tax_percent') recalc();
  });
  recalc();
}

if (document.querySelector('.item-row')) {
  document.addEventListener('DOMContentLoaded', initInvoiceCalculator);
}
