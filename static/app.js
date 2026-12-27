const form = document.querySelector('#stateForm');
const statusLine = document.querySelector('#status');
const recommendationBox = document.querySelector('#recommendations');
const money = new Intl.NumberFormat('ar');

function render(data) {
  document.querySelector('#balanceView').textContent = money.format(data.balance ?? 0);
  document.querySelector('#incomeView').textContent = money.format(data.income_per_minute ?? 0);
  document.querySelector('#missileView').textContent = money.format(data.missile_count ?? 0);
  document.querySelector('#targetView').textContent = `الهدف: ${money.format(data.missile_target ?? 0)}`;
  for (const [key, value] of Object.entries(data)) {
    const input = form.elements.namedItem(key);
    if (input && document.activeElement !== input) input.value = value;
  }
  const items = data.recommendations || [];
  document.querySelector('#recommendationCount').textContent = money.format(items.length);
  recommendationBox.replaceChildren();
  if (!items.length) {
    recommendationBox.innerHTML = '<div class="empty-state">لا توجد اقتراحات مناسبة للرصيد الحالي. حدّث بياناتك أو راجع الأسعار.</div>';
    return;
  }
  for (const item of items) {
    const article = document.createElement('article');
    article.className = 'recommendation-item';
    const badge = item.type === 'missile' ? 'دفاع' : item.type === 'upgrade' ? 'ترقية' : 'مبنى';
    article.innerHTML = `<div class="item-top"><span class="type-tag">${badge}</span><span class="price">${money.format(item.price)}</span></div><h3></h3><p class="item-detail"></p>${item.payback_minutes ? `<small class="payback">استرداد تقديري: ${money.format(item.payback_minutes)} دقيقة</small>` : ''}`;
    article.querySelector('h3').textContent = item.name;
    article.querySelector('.item-detail').textContent = item.detail;
    recommendationBox.append(article);
  }
}

async function loadState() {
  try {
    const response = await fetch('/api/state');
    if (!response.ok) throw new Error('تعذر تحميل بيانات اللوحة.');
    render(await response.json());
  } catch (error) {
    statusLine.textContent = error.message;
  }
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  statusLine.textContent = 'جارٍ حفظ بياناتك…';
  const payload = Object.fromEntries(new FormData(form).entries());
  for (const key of Object.keys(payload)) payload[key] = Number(payload[key]);
  try {
    const response = await fetch('/api/state', {
      method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'حدث خطأ أثناء الحفظ.');
    render(data);
    statusLine.textContent = 'تم الحفظ محليًا وتحديث الاقتراحات.';
  } catch (error) {
    statusLine.textContent = error.message;
  }
});

loadState();
