'use strict';

// ── STATE ─────────────────────────────────────────
let currentLang = 'en';
let activeTab   = 'drugs';

const langLabels = { en:'🇬🇧 English', ta:'🇮🇳 Tamil', ml:'🇮🇳 Malayalam', te:'🇮🇳 Telugu', hi:'🇮🇳 Hindi', kn:'🇮🇳 Kannada' };
const langHints  = {
  en: 'Enter your fasting blood sugar level (mg/dL)... e.g. 140',
  ta: 'உங்கள் இரத்த சர்க்கரை அளவை உள்ளிடவும் (mg/dL)... எ.கா: 140',
  ml: 'നിങ്ങളുടെ ഷുഗർ നില ടൈപ്പ് ചെയ്യൂ (mg/dL)... ഉദാ: 140',
  te: 'మీ రక్తంలో చక్కెర స్థాయి నమోదు చేయండి (mg/dL)... ఉదా: 140',
  hi: 'अपना ब्लड शुगर लेवल दर्ज करें (mg/dL)... उदा: 140',
  kn: 'ನಿಮ್ಮ ರಕ್ತದ ಸಕ್ಕರೆ ಮಟ್ಟ ನಮೂದಿಸಿ (mg/dL)... ಉದಾ: 140'
};

const chatBody  = document.getElementById('chatBody');
const userInput = document.getElementById('userInput');
const badge     = document.getElementById('currentLangBadge');

// ── INIT ──────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  fetchWelcome();

  // Language switch
  document.querySelectorAll('.lang-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.lang-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      currentLang = btn.dataset.lang;
      badge.textContent = langLabels[currentLang];
      userInput.placeholder = langHints[currentLang];
      chatBody.innerHTML = '';
      fetchWelcome();
    });
  });

  // Quick level buttons
  document.querySelectorAll('.lvl-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const level = btn.dataset.level;
      addMessage(level + ' mg/dL', 'user');
      submitLevel(level);
    });
  });

  // Enter key
  userInput.addEventListener('keydown', e => {
    if (e.key === 'Enter') { e.preventDefault(); sendMessage(); }
  });

  // Clear
  document.getElementById('clearChat').addEventListener('click', () => {
    chatBody.innerHTML = '';
    fetchWelcome();
  });
});

// ── FETCH WELCOME ─────────────────────────────────
async function fetchWelcome() {
  const t = addTyping();
  try {
    const res  = await fetch('/welcome', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({lang: currentLang}) });
    const data = await res.json();
    removeTyping(t);
    addMessage(data.text, 'bot');
  } catch {
    removeTyping(t);
    addMessage('⚠️ Server error. Please run: python app.py', 'bot');
  }
}

// ── SEND ──────────────────────────────────────────
async function sendMessage() {
  const val = userInput.value.trim();
  if (!val) return;
  userInput.value = '';
  addMessage(val + ' mg/dL', 'user');
  submitLevel(val);
}

async function submitLevel(val) {
  const t = addTyping();
  try {
    const res  = await fetch('/chat', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({message: val, lang: currentLang}) });
    const data = await res.json();
    removeTyping(t);
    if (data.type === 'text') { addMessage(data.text, 'bot'); }
    else if (data.type === 'full_plan') { renderFullPlan(data); }
  } catch {
    removeTyping(t);
    addMessage('⚠️ Cannot reach server. Make sure Flask is running on port 5000.', 'bot');
  }
}

// ── RENDER FULL PLAN ──────────────────────────────
function renderFullPlan(d) {
  const wrap = document.createElement('div');
  wrap.className = 'msg-wrap bot';
  wrap.style.maxWidth = '100%';

  const av = document.createElement('div');
  av.className = 'avatar bot';
  av.textContent = '🩺';

  const cont = document.createElement('div');
  cont.style.flex = '1';

  // ── Sugar level badge
  cont.innerHTML += `
    <div class="sugar-result-badge" style="background:${d.bg};color:${d.color};border:2px solid ${d.color}">
      <div>
        <div class="sugar-level-number">${d.level}</div>
        <div class="sugar-level-unit">mg/dL</div>
      </div>
      <div style="font-size:1rem;font-weight:700">${d.label}</div>
    </div>`;

  // ── Alert banner (if any)
  if (d.alert) {
    const cls = d.category === 'low' ? 'alert-low' : 'alert-critical';
    cont.innerHTML += `<div class="alert-banner ${cls}">${d.alert}</div>`;
  }

  // ── Intro
  cont.innerHTML += `<div style="font-size:0.88rem;color:#475569;margin:8px 0 4px;font-style:italic">${d.intro}</div>`;

  // ── Tab buttons
  const tabs = [
    {id:'drugs',    icon:'💊', label: d.sections.drugs},
    {id:'siddha',   icon:'🌿', label: d.sections.siddha},
    {id:'diet',     icon:'🥗', label: d.sections.diet},
    {id:'exercise', icon:'🏃', label: d.sections.exercise},
    {id:'tips',     icon:'💡', label: d.sections.tips},
  ];

  const tabRow = document.createElement('div');
  tabRow.className = 'plan-tabs';
  tabs.forEach((tab, i) => {
    const btn = document.createElement('button');
    btn.className = 'tab-btn' + (i === 0 ? ' active' : '');
    btn.dataset.tab = tab.id;
    btn.textContent = `${tab.icon} ${tab.label}`;
    btn.onclick = () => {
      tabRow.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      cont.querySelectorAll('.plan-section').forEach(s => s.classList.remove('visible'));
      cont.querySelector(`#ps-${tab.id}`).classList.add('visible');
    };
    tabRow.appendChild(btn);
  });
  cont.appendChild(tabRow);

  // ── Plan sections
  cont.innerHTML += buildDrugsSection(d);
  cont.innerHTML += buildSiddhaSection(d);
  cont.innerHTML += buildDietSection(d);
  cont.innerHTML += buildExerciseSection(d);
  cont.innerHTML += buildTipsSection(d);

  // Show first tab
  const firstSection = cont.querySelector('.plan-section');
  if (firstSection) firstSection.classList.add('visible');

  // Disclaimer + another
  cont.innerHTML += `<div class="disclaimer">${d.disclaimer}</div>`;
  cont.innerHTML += `<div style="font-size:0.78rem;color:#94a3b8;text-align:center;margin-top:8px;font-style:italic">🔄 ${d.another}</div>`;

  // Re-attach tab handlers after innerHTML updates (tabs are recreated above, so re-find)
  cont.querySelectorAll('.tab-btn').forEach(btn => {
    btn.onclick = () => {
      cont.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      cont.querySelectorAll('.plan-section').forEach(s => s.classList.remove('visible'));
      cont.querySelector(`#ps-${btn.dataset.tab}`).classList.add('visible');
    };
  });

  wrap.appendChild(av);
  wrap.appendChild(cont);
  chatBody.appendChild(wrap);
  scrollBottom();
}

// ── SECTION BUILDERS ─────────────────────────────

function buildDrugsSection(d) {
  let html = `<div class="plan-section" id="ps-drugs">`;
  if (!d.drugs || d.drugs.length === 0) {
    html += `<div class="no-data">✅ No specific medication needed for this sugar level. Focus on diet and exercise.</div>`;
  } else {
    html += `<div class="rich-card"><div class="card-hdr hdr-green">💊 ${d.sections.drugs}</div><div class="card-body">`;
    d.drugs.forEach(drug => {
      html += `<div class="drug-item">
        <div class="drug-name">${drug.name}</div>
        <div class="drug-brand">🏷️ ${drug.brand}</div>
        <div class="drug-how">💡 <strong>How it works:</strong> ${drug.how}</div>
        <div class="drug-tags">
          <span class="dtag dtag-dose">💊 ${drug.dose}</span>
          <span class="dtag dtag-side">⚠️ ${drug.side}</span>
          <span class="dtag dtag-note">📝 ${drug.note}</span>
        </div>
      </div>`;
    });
    html += `</div></div>`;
  }
  html += `</div>`;
  return html;
}

function buildSiddhaSection(d) {
  let html = `<div class="plan-section" id="ps-siddha">`;
  if (!d.siddha || d.siddha.length === 0) {
    html += `<div class="no-data">✅ Continue current Siddha prevention practices (curry leaves, amla) to maintain normal sugar.</div>`;
  } else {
    html += `<div class="rich-card"><div class="card-hdr hdr-teal">🌿 ${d.sections.siddha}</div><div class="card-body">`;
    d.siddha.forEach(m => {
      html += `<div class="sid-item">
        <div class="sid-name">${m.name}</div>
        <div class="sid-tamil">${m.tamil}</div>
        <div class="sid-how">🌿 <strong>How it works:</strong> ${m.how}</div>
        <div class="sid-tags">
          <span class="stag-dose">⏱️ ${m.dose}</span>
          <span class="stag-note">📝 ${m.note}</span>
        </div>
      </div>`;
    });
    html += `</div></div>`;
  }
  html += `</div>`;
  return html;
}

function buildDietSection(d) {
  const diet = d.diet;
  let html = `<div class="plan-section" id="ps-diet">`;
  if (!diet || Object.keys(diet).length === 0) {
    html += `<div class="no-data">No diet plan available.</div>`;
  } else {
    html += `<div class="rich-card"><div class="card-hdr hdr-green">🥗 ${d.sections.diet}</div><div class="card-body">`;

    // Special note
    if (diet.special_note) {
      const noteColor = diet.special_note.startsWith('🔴') || diet.special_note.startsWith('🚨')
        ? 'background:#fee2e2;color:#dc2626;border:1.5px solid #fca5a5;'
        : diet.special_note.startsWith('⚠️')
          ? 'background:#fef3c7;color:#d97706;border:1.5px solid #fcd34d;'
          : 'background:#dcfce7;color:#16a34a;border:1.5px solid #86efac;';
      html += `<div class="meal-note" style="${noteColor}">${diet.special_note}</div>`;
    }

    const mealMap = {
      early_morning: '🌅 Early Morning (5:30–6:00 AM)',
      breakfast:     '☀️ Breakfast (7:00–8:00 AM)',
      midmorning:    '🍎 Mid-Morning Snack (10:30 AM)',
      lunch:         '🌞 Lunch (1:00–2:00 PM)',
      evening:       '🫖 Evening Snack (4:30–5:00 PM)',
      dinner:        '🌙 Dinner (7:30–8:30 PM)',
      bedtime:       '🌛 Bedtime (10:00 PM)',
    };

    Object.entries(mealMap).forEach(([key, label]) => {
      const items = diet[key];
      if (items && items.length > 0) {
        html += `<div class="meal-block">
          <div class="meal-hdr">${label}</div>
          <div class="meal-list">${items.map(i=>`<div class="meal-li">${i}</div>`).join('')}</div>
        </div>`;
      }
    });
    html += `</div></div>`;
  }
  html += `</div>`;
  return html;
}

function buildExerciseSection(d) {
  const ex = d.exercise;
  let html = `<div class="plan-section" id="ps-exercise">`;

  if (!ex) { html += `<div class="no-data">No exercise plan available.</div></div>`; return html; }

  // Special case: low sugar
  if (ex.warning) {
    html += `<div class="rich-card">
      <div class="card-hdr hdr-blue">🏃 ${d.sections.exercise}</div>
      <div class="card-body">
        <div class="meal-note" style="background:#dbeafe;color:#2563eb;border:1.5px solid #93c5fd;">${ex.warning}</div>
        ${ex.allowed ? ex.allowed.map(a=>`<div class="jog-tip">${a}</div>`).join('') : ''}
        ${ex.yoga ? ex.yoga.map(y=>`<div class="jog-tip">${y}</div>`).join('') : ''}
        <div class="meal-note" style="background:#fef3c7;color:#d97706;border:1.5px solid #fcd34d;">${ex.note || ''}</div>
      </div>
    </div>`;
    html += `</div>`; return html;
  }

  html += `<div class="rich-card"><div class="card-hdr hdr-orange">🏃 ${d.sections.exercise}</div><div class="card-body">`;

  // Morning routine
  if (ex.morning_routine && ex.morning_routine.length > 0) {
    html += `<div class="ex-sub">📅 Daily Morning Routine</div>`;
    ex.morning_routine.forEach(r => {
      html += `<div class="routine-row"><span class="r-time">${r.time}</span><span class="r-act">${r.activity}</span><span class="r-dur">${r.duration}</span></div>`;
    });
  }

  // Yoga
  if (ex.yoga && ex.yoga.length > 0) {
    html += `<div class="ex-sub" style="margin-top:12px">🧘 Yoga Poses for Diabetes</div>`;
    ex.yoga.forEach(y => {
      html += `<div class="yoga-row"><div><div class="yoga-name">${y.name}</div><div class="yoga-ben">${y.benefit}</div><div class="yoga-dur">⏱️ ${y.duration}</div></div></div>`;
    });
  }

  // Weekly plan
  if (ex.weekly && ex.weekly.length > 0) {
    html += `<div class="ex-sub" style="margin-top:12px">📆 Weekly Plan</div>
      <table class="week-table">
        <thead><tr><th>Day</th><th>🌅 Morning</th><th>🌙 Evening</th></tr></thead>
        <tbody>`;
    ex.weekly.forEach(w => {
      html += `<tr><td class="day-cell">${w.day}</td><td>${w.morning}</td><td>${w.evening}</td></tr>`;
    });
    html += `</tbody></table>`;
  }

  // Jogging tips
  if (ex.jog_tips && ex.jog_tips.length > 0) {
    html += `<div class="ex-sub" style="margin-top:12px">🏃 Jogging Safety Tips</div>`;
    ex.jog_tips.forEach(tip => {
      html += `<div class="jog-tip">${tip}</div>`;
    });
  }

  html += `</div></div></div>`;
  return html;
}

function buildTipsSection(d) {
  let html = `<div class="plan-section" id="ps-tips">`;
  if (!d.tips || d.tips.length === 0) {
    html += `<div class="no-data">No tips available.</div>`;
  } else {
    html += `<div class="rich-card"><div class="card-hdr hdr-purple">💡 ${d.sections.tips}</div><div class="card-body"><div class="tips-list">`;
    d.tips.forEach((tip, i) => {
      html += `<div class="tip-item"><div class="tip-num">${i+1}</div><div>${tip}</div></div>`;
    });
    html += `</div></div></div>`;
  }
  html += `</div>`;
  return html;
}

// ── DOM HELPERS ───────────────────────────────────
function addMessage(text, who) {
  const wrap = document.createElement('div');
  wrap.className = `msg-wrap ${who}`;
  const av = document.createElement('div');
  av.className = `avatar ${who}`;
  av.textContent = who === 'bot' ? '🩺' : '👤';
  const bub = document.createElement('div');
  bub.className = `bubble ${who}`;
  bub.textContent = text;
  wrap.appendChild(av);
  wrap.appendChild(bub);
  chatBody.appendChild(wrap);
  scrollBottom();
}

function addTyping() {
  const wrap = document.createElement('div');
  wrap.className = 'msg-wrap bot';
  wrap.innerHTML = `<div class="avatar bot">🩺</div><div class="bubble bot"><div class="typing-dots"><span></span><span></span><span></span></div></div>`;
  chatBody.appendChild(wrap);
  scrollBottom();
  return wrap;
}

function removeTyping(el) { if (el?.parentNode) el.parentNode.removeChild(el); }
function scrollBottom()   { chatBody.scrollTop = chatBody.scrollHeight; }