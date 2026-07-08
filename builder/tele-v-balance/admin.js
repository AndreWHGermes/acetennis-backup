// ===== Admin Panel JS =====
const API_BASE = '/booking/api/v1';

// ===== DASHBOARD =====
async function loadDashboard() {
  await Promise.all([loadStats(), loadTodayBookings()]);
}

async function loadStats() {
  const container = document.getElementById('stats-cards');
  if (!container) return;
  try {
    const resp = await fetch(API_BASE + '/stats');
    if (!resp.ok) throw new Error('Stats API error');
    const stats = await resp.json();
    container.innerHTML = `
      <div class="stat-card">
        <div class="stat-card__icon">📅</div>
        <div class="stat-card__value">${stats.today?.bookings ?? 0}</div>
        <div class="stat-card__label">Записей сегодня</div>
      </div>
      <div class="stat-card">
        <div class="stat-card__icon">📆</div>
        <div class="stat-card__value">${stats.week?.bookings ?? 0}</div>
        <div class="stat-card__label">За эту неделю</div>
      </div>
      <div class="stat-card">
        <div class="stat-card__icon">👥</div>
        <div class="stat-card__value">${stats.total?.clients ?? 0}</div>
        <div class="stat-card__label">Всего клиентов</div>
      </div>
      <div class="stat-card">
        <div class="stat-card__icon">📋</div>
        <div class="stat-card__value">${stats.total?.bookings ?? 0}</div>
        <div class="stat-card__label">Всего броней</div>
      </div>
    `;
  } catch (e) {
    container.innerHTML = `
      <div class="stat-card">
        <div class="stat-card__icon">📅</div>
        <div class="stat-card__value">—</div>
        <div class="stat-card__label">Записей сегодня</div>
      </div>
      <div class="stat-card">
        <div class="stat-card__icon">📆</div>
        <div class="stat-card__value">—</div>
        <div class="stat-card__label">За эту неделю</div>
      </div>
      <div class="stat-card">
        <div class="stat-card__icon">👥</div>
        <div class="stat-card__value">—</div>
        <div class="stat-card__label">Всего клиентов</div>
      </div>
      <div class="stat-card">
        <div class="stat-card__icon">📋</div>
        <div class="stat-card__value">—</div>
        <div class="stat-card__label">Всего броней</div>
      </div>
    `;
    console.warn('Stats load error (first load, no data yet):', e);
  }
}

async function loadTodayBookings() {
  const container = document.getElementById('today-bookings-container');
  if (!container) return;
  try {
    const resp = await fetch(API_BASE + '/today');
    if (!resp.ok) throw new Error('Today API error');
    const bookings = await resp.json();
    if (!bookings || bookings.length === 0) {
      container.innerHTML = `
        <div class="booking-row booking-row--empty">
          <span>😌 На сегодня записей нет</span>
        </div>
      `;
      return;
    }
    container.innerHTML = bookings.map(b => {
      const statusClass = b.status === 'trial' ? 'status--trial'
        : b.status === 'cancelled' ? 'status--cancelled'
        : b.status === 'completed' ? 'status--completed'
        : 'status--active';
      const statusLabel = b.status === 'trial' ? 'Пробное'
        : b.status === 'cancelled' ? 'Отменено'
        : b.status === 'completed' ? 'Выполнено'
        : 'Подтверждено';
      return `
        <div class="booking-row">
          <span class="booking-time">${b.time}</span>
          <span class="booking-client">${escapeHtml(b.clientName)}</span>
          <span class="booking-equip">${escapeHtml(b.equipName || '')}</span>
          <span class="booking-status ${statusClass}">${statusLabel}</span>
        </div>
      `;
    }).join('');
  } catch (e) {
    container.innerHTML = `
      <div class="booking-row booking-row--empty">
        <span>⏳ Не удалось загрузить записи</span>
      </div>
    `;
    console.warn('Today bookings load error (first load, no data yet):', e);
  }
}

function escapeHtml(str) {
  if (!str) return '';
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

// ===== SETTINGS — Equipment =====
function addEquip() {
  const input = document.getElementById('new-equip-name');
  const name = input.value.trim();
  if (!name) return;
  const list = document.getElementById('equipment-list');
  const id = Date.now().toString();
  const div = document.createElement('div');
  div.className = 'equip-item';
  div.dataset.id = id;
  div.innerHTML = `<span class="equip-name">${escapeHtml(name)}</span><button class="btn-icon" onclick="removeEquip('${id}')">✕</button>`;
  list.appendChild(div);
  input.value = '';
}
function removeEquip(id) {
  const el = document.querySelector(`.equip-item[data-id="${id}"]`);
  if (el) el.remove();
}

// ===== SETTINGS — Passes =====
function addPass() {
  const nameInput = document.getElementById('new-pass-name');
  const daysInput = document.getElementById('new-pass-days');
  const name = nameInput.value.trim();
  const days = daysInput.value.trim();
  if (!name) return;
  const list = document.getElementById('pass-list');
  const id = Date.now().toString();
  const div = document.createElement('div');
  div.className = 'pass-item';
  div.dataset.id = id;
  const daysDisplay = days ? days + ' дней' : '∞';
  const badgeClass = days === '0' ? 'pass-badge--unlimited' : (!days ? 'pass-badge--unlimited' : '');
  div.innerHTML = `
    <div class="pass-item__info">
      <strong>${escapeHtml(name)}</strong>
      <span class="pass-badge ${badgeClass}">${daysDisplay}</span>
    </div>
    <button class="btn-icon" onclick="removePass('${id}')">✕</button>`;
  list.appendChild(div);
  nameInput.value = '';
  daysInput.value = '';
}
function removePass(id) {
  const el = document.querySelector(`.pass-item[data-id="${id}"]`);
  if (el) el.remove();
}

// ===== SETTINGS — Save =====
async function saveSettings() {
  const equipItems = document.querySelectorAll('#equipment-list .equip-item');
  const equipment = Array.from(equipItems).map(e => ({
    id: e.dataset.id,
    name: e.querySelector('.equip-name').textContent
  }));

  const passes = [];
  document.querySelectorAll('#pass-list .pass-item').forEach(e => {
    const name = e.querySelector('strong').textContent;
    const badge = e.querySelector('.pass-badge').textContent;
    const days = badge === '∞' ? 0 : parseInt(badge) || 30;
    passes.push({ name, days });
  });

  const settings = {
    equipment,
    passes,
    workStart: document.getElementById('work-start').value,
    workEnd: document.getElementById('work-end').value,
    slotDuration: parseInt(document.getElementById('slot-duration').value),
    maxDays: parseInt(document.getElementById('max-days').value),
    trialNoReg: document.getElementById('trial-no-reg').checked,
    trialSms: document.getElementById('trial-sms').checked,
    trialConfirmText: document.getElementById('trial-confirm-text').value,
    closedDays: Array.from(document.querySelectorAll('.day-cb input:checked')).map(cb => cb.value)
  };

  const btn = document.querySelector('.btn--gradient');
  btn.textContent = '⏳ Сохраняю...';
  btn.disabled = true;

  try {
    const resp = await fetch(API_BASE + '/settings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(settings)
    });
    if (resp.ok) {
      btn.textContent = '✅ Сохранено!';
      setTimeout(() => { btn.textContent = '💾 Сохранить настройки'; btn.disabled = false; }, 2000);
    } else {
      btn.textContent = '❌ Ошибка сервера';
      setTimeout(() => { btn.textContent = '💾 Сохранить настройки'; btn.disabled = false; }, 3000);
    }
  } catch(e) {
    btn.textContent = '❌ Ошибка сети';
    console.error(e);
    setTimeout(() => { btn.textContent = '💾 Сохранить настройки'; btn.disabled = false; }, 3000);
  }
}

// ===== SETTINGS — Load =====
async function loadSettings() {
  try {
    const resp = await fetch(API_BASE + '/settings');
    if (!resp.ok) return;
    const s = await resp.json();
    if (!s) return;

    // Equipment
    const list = document.getElementById('equipment-list');
    if (list && s.equipment) {
      list.innerHTML = '';
      s.equipment.forEach(eq => {
        const div = document.createElement('div');
        div.className = 'equip-item';
        div.dataset.id = eq.id;
        div.innerHTML = `<span class="equip-name">${escapeHtml(eq.name)}</span><button class="btn-icon" onclick="removeEquip('${eq.id}')">✕</button>`;
        list.appendChild(div);
      });
    }

    // Work hours
    const ws = document.getElementById('work-start');
    const we = document.getElementById('work-end');
    if (ws) ws.value = s.workStart || '09:00';
    if (we) we.value = s.workEnd || '22:00';

    const sd = document.getElementById('slot-duration');
    if (sd) sd.value = s.slotDuration || 60;

    const md = document.getElementById('max-days');
    if (md) md.value = s.maxDays || 14;

    // Closed days
    document.querySelectorAll('.day-cb input').forEach(cb => {
      cb.checked = s.closedDays && s.closedDays.includes(cb.value);
    });

    // Passes
    if (s.passes) {
      const plist = document.getElementById('pass-list');
      if (plist) {
        plist.innerHTML = '';
        s.passes.forEach(p => {
          const id = p.id || Date.now() + Math.random();
          const div = document.createElement('div');
          div.className = 'pass-item';
          div.dataset.id = id;
          const daysDisplay = p.days === 0 ? '∞' : p.days + ' дней';
          const badgeClass = p.days === 0 ? 'pass-badge--unlimited' : '';
          div.innerHTML = `
            <div class="pass-item__info">
              <strong>${escapeHtml(p.name)}</strong>
              <span class="pass-badge ${badgeClass}">${daysDisplay}</span>
            </div>
            <button class="btn-icon" onclick="removePass('${id}')">✕</button>`;
          plist.appendChild(div);
        });
      }
    }

    // Trial
    const tnr = document.getElementById('trial-no-reg');
    const ts = document.getElementById('trial-sms');
    const tct = document.getElementById('trial-confirm-text');
    if (tnr) tnr.checked = s.trialNoReg !== false;
    if (ts) ts.checked = s.trialSms !== false;
    if (tct && s.trialConfirmText) tct.value = s.trialConfirmText;
  } catch(e) {
    console.log('First load - no settings yet');
  }
}

// Auto-load settings on settings page
if (document.getElementById('equipment-list')) {
  loadSettings();
}
