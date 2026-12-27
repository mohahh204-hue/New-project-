const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const floatButton = $('#floatButton');
const backdrop = $('#dialogBackdrop');
const dialog = $('#dashboardDialog');
const form = $('#stateForm');
const statusLine = $('#status');
const numberFormat = new Intl.NumberFormat('ar');
let state = null;
let drag = null;
let moved = false;

function announce(message, error = false) {
  statusLine.textContent = message;
  statusLine.classList.toggle('error', error);
}

function setPosition(position) {
  const allowed = ['bottom-right', 'bottom-left', 'top-right', 'top-left'];
  if (!allowed.includes(position)) return;
  floatButton.dataset.position = position;
  localStorage.setItem('project-ai-button-position', position);
  floatButton.style.left = '';
  floatButton.style.right = '';
  floatButton.style.top = '';
  floatButton.style.bottom = '';
  if (position.includes('left')) floatButton.style.left = 'max(16px, env(safe-area-inset-left))';
  else floatButton.style.right = 'max(16px, env(safe-area-inset-right))';
  if (position.startsWith('top')) floatButton.style.top = 'max(16px, env(safe-area-inset-top))';
  else floatButton.style.bottom = 'max(20px, env(safe-area-inset-bottom))';
  floatButton.style.transform = 'none';
}

function openPanel() {
  backdrop.hidden = false;
  floatButton.setAttribute('aria-expanded', 'true');
  document.body.classList.add('dialog-open');
  dialog.focus();
}
function closePanel() {
  backdrop.hidden = true;
  floatButton.setAttribute('aria-expanded', 'false');
  document.body.classList.remove('dialog-open');
  floatButton.focus();
}
floatButton.addEventListener('click', () => { if (!moved) openPanel(); });
$('#closeButton').addEventListener('click', closePanel);
$('#settingsClose').addEventListener('click', closePanel);
backdrop.addEventListener('click', event => { if (event.target === backdrop) closePanel(); });
document.addEventListener('keydown', event => { if (event.key === 'Escape' && !backdrop.hidden) closePanel(); });

function activateView(name) {
  $$('.tab').forEach(button => button.classList.toggle('active', button.dataset.view === name));
  $$('.view').forEach(panel => panel.classList.toggle('active', panel.dataset.panel === name));
}
$$('.tab').forEach(button => button.addEventListener('click', () => activateView(button.dataset.view)));
$$('[data-jump]').forEach(button => button.addEventListener('click', () => activateView(button.dataset.jump)));
$$('[data-position]').forEach(button => button.addEventListener('click', () => setPosition(button.dataset.position)));

function renderList(element, items, type) {
  element.replaceChildren();
  if (!items.length) {
    const empty = document.createElement('div'); empty.className = 'empty-state';
    empty.textContent = 'لا توجد عناصر بعد. أضف معلومات تحققت منها بنفسك.'; element.append(empty); return;
  }
  items.forEach((item, index) => {
    const row = document.createElement('article'); row.className = 'data-item';
    const info = document.createElement('div');
    const name = document.createElement('strong'); name.textContent = item.name;
    const details = document.createElement('small');
    details.textContent = `السعر ${numberFormat.format(item.price)} • أولوية ${numberFormat.format(item.priority)}` + (type === 'building' ? ` • دخل ${numberFormat.format(item.income_per_minute)} / دقيقة` : '');
    info.append(name, details);
    const remove = document.createElement('button'); remove.type = 'button'; remove.className = 'remove-button'; remove.textContent = 'حذف'; remove.setAttribute('aria-label', `حذف ${item.name}`);
    remove.addEventListener('click', async () => {
      state[type === 'building' ? 'buildings' : 'upgrades'].splice(index, 1);
      await saveState({ [type === 'building' ? 'buildings' : 'upgrades']: state[type === 'building' ? 'buildings' : 'upgrades'] });
    });
    row.append(info, remove); element.append(row);
  });
}

function render(data) {
  state = data;
  $('#balanceView').textContent = numberFormat.format(data.balance || 0);
  $('#incomeView').textContent = numberFormat.format(data.income_per_minute || 0);
  $('#missileView').textContent = `${numberFormat.format(data.missile_count || 0)} / ${numberFormat.format(data.missile_target || 0)}`;
  $('#defenseCurrent').textContent = numberFormat.format(data.missile_count || 0);
  $('#defenseTarget').textContent = numberFormat.format(data.missile_target || 0);
  $('#defenseRemaining').textContent = numberFormat.format(Math.max(0, (data.missile_target || 0) - (data.missile_count || 0)));
  for (const [key, value] of Object.entries(data)) {
    const input = form.elements.namedItem(key);
    if (input && document.activeElement !== input) input.value = value ?? 0;
  }
  renderList($('#buildingList'), data.buildings || [], 'building');
  renderList($('#upgradeList'), data.upgrades || [], 'upgrade');
  renderRecommendations(data.recommendations || []);
}

function renderRecommendations(items) {
  const list = $('#recommendations'); list.replaceChildren();
  if (!state?.has_user_data || !items.length) {
    const empty = document.createElement('div'); empty.className = 'empty-state';
    empty.textContent = 'أدخل رصيدك وأضف قائمة مبانٍ أو ترقيات موثوقة لتوليد اقتراحات مناسبة.'; list.append(empty); return;
  }
  for (const item of items) {
    const row = document.createElement('article'); row.className = 'recommendation-item';
    const badge = document.createElement('span'); badge.className = 'type-tag'; badge.textContent = ({building:'مبنى', missile:'دفاع', upgrade:'ترقية'})[item.type] || 'اقتراح';
    const price = document.createElement('strong'); price.className = 'price'; price.textContent = numberFormat.format(item.price);
    const heading = document.createElement('h4'); heading.textContent = item.name;
    const detail = document.createElement('p'); detail.textContent = item.detail;
    const top = document.createElement('div'); top.className = 'item-top'; top.append(badge, price);
    row.append(top, heading, detail);
    if (item.payback_minutes) { const extra = document.createElement('small'); extra.textContent = `استرداد تقديري: ${numberFormat.format(item.payback_minutes)} دقيقة`; row.append(extra); }
    list.append(row);
  }
}

async function saveState(payload) {
  try {
    const response = await fetch('/api/state', { method: 'PUT', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload) });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'تعذر حفظ البيانات.');
    render(data); announce('تم الحفظ على الخادم المحلي.'); return true;
  } catch (error) { announce(error.message, true); return false; }
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(form).entries());
  for (const key of Object.keys(payload)) payload[key] = Number(payload[key]);
  announce('جارٍ الحفظ…'); await saveState(payload);
});

function bindAddForm(formId, collection, withIncome) {
  $(formId).addEventListener('submit', async event => {
    event.preventDefault();
    const fields = Object.fromEntries(new FormData(event.currentTarget).entries());
    const item = { name: fields.name.trim(), price: Number(fields.price), priority: Number(fields.priority) };
    if (withIncome) item.income_per_minute = Number(fields.income_per_minute);
    const updated = [...(state?.[collection] || []), item];
    if (await saveState({[collection]: updated})) event.currentTarget.reset();
  });
}
bindAddForm('#buildingForm', 'buildings', true);
bindAddForm('#upgradeForm', 'upgrades', false);

// Pointer-based drag works with mouse, touch and stylus; it only moves this prototype button.
floatButton.addEventListener('pointerdown', event => {
  if (event.target.closest('button') && event.target !== floatButton && !event.target.classList.contains('float-mark')) return;
  moved = false;
  const rect = floatButton.getBoundingClientRect();
  drag = { id: event.pointerId, x: event.clientX, y: event.clientY, left: rect.left, top: rect.top };
  floatButton.setPointerCapture(event.pointerId);
});
floatButton.addEventListener('pointermove', event => {
  if (!drag || drag.id !== event.pointerId) return;
  const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
  if (Math.abs(dx) + Math.abs(dy) > 6) moved = true;
  if (!moved) return;
  const x = Math.max(8, Math.min(innerWidth - floatButton.offsetWidth - 8, drag.left + dx));
  const y = Math.max(8, Math.min(innerHeight - floatButton.offsetHeight - 8, drag.top + dy));
  floatButton.style.left = `${x}px`; floatButton.style.top = `${y}px`;
  floatButton.style.right = 'auto'; floatButton.style.bottom = 'auto'; floatButton.style.transform = 'none';
});
floatButton.addEventListener('pointerup', () => {
  if (moved) {
    const rect = floatButton.getBoundingClientRect();
    const horizontal = rect.left + rect.width / 2 < innerWidth / 2 ? 'left' : 'right';
    const vertical = rect.top + rect.height / 2 < innerHeight / 2 ? 'top' : 'bottom';
    const position = `${vertical}-${horizontal}`;
    floatButton.dataset.position = position;
    localStorage.setItem('project-ai-button-position', position);
    floatButton.style.left = horizontal === 'left' ? `${Math.max(8, rect.left)}px` : 'auto';
    floatButton.style.right = horizontal === 'right' ? `${Math.max(8, innerWidth - rect.right)}px` : 'auto';
    floatButton.style.top = vertical === 'top' ? `${Math.max(8, rect.top)}px` : 'auto';
    floatButton.style.bottom = vertical === 'bottom' ? `${Math.max(8, innerHeight - rect.bottom)}px` : 'auto';
    setTimeout(() => { moved = false; }, 0);
  }
  drag = null;
});
floatButton.addEventListener('pointercancel', () => { drag = null; moved = false; });

setPosition(localStorage.getItem('project-ai-button-position') || 'bottom-right');
fetch('/api/state').then(response => { if (!response.ok) throw new Error('تعذر تحميل بيانات اللوحة.'); return response.json(); }).then(render).catch(error => announce(error.message, true));
