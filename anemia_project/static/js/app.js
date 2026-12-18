/* ════════════════════════════════════════════
   AI Hospital – app.js
════════════════════════════════════════════ */

let donutChart = null;

// ─────────────────────────────────────────────
// Init chart on load
// ─────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const total  = parseInt(document.getElementById('stat-total').textContent)  || 0;
  const anemic = parseInt(document.getElementById('stat-anemic').textContent) || 0;
  const normal = parseInt(document.getElementById('stat-normal').textContent) || 0;
  renderChart(anemic, normal);
});

// ─────────────────────────────────────────────
// Section navigation
// ─────────────────────────────────────────────
function showSection(name) {
  document.querySelectorAll('main > section').forEach(s => s.classList.add('hidden'));
  document.querySelectorAll('.nav-link').forEach(a => a.classList.remove('active'));
  document.getElementById('section-' + name).classList.remove('hidden');

  // Highlight correct nav link
  document.querySelectorAll('.nav-link').forEach(a => {
    if (a.getAttribute('onclick') && a.getAttribute('onclick').includes(name)) {
      a.classList.add('active');
    }
  });

  if (name === 'reports') updateReports();
}

// ─────────────────────────────────────────────
// Predict
// ─────────────────────────────────────────────
async function predict() {
  const name     = document.getElementById('inp-name').value.trim();
  const hb       = parseFloat(document.getElementById('inp-hb').value);
  const rbc      = parseFloat(document.getElementById('inp-rbc').value);
  const mcv      = parseFloat(document.getElementById('inp-mcv').value);
  const gender   = document.getElementById('inp-gender').value;
  const age      = parseInt(document.getElementById('inp-age').value);
  const symptoms = document.getElementById('inp-symptoms').value.trim();

  // Validation
  if (!name || isNaN(hb) || isNaN(rbc) || isNaN(mcv) || isNaN(age)) {
    showBanner('⚠️ Please fill in all required fields (Name, HB, RBC, MCV, Age).', 'warning-banner');
    return;
  }
  if (hb <= 0 || rbc <= 0 || mcv <= 0 || age <= 0) {
    showBanner('⚠️ Please enter valid positive values.', 'warning-banner');
    return;
  }

  const btn = document.querySelector('.btn-predict');
  btn.textContent = 'Predicting…';
  btn.disabled = true;

  try {
    const response = await fetch('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, hb, rbc, mcv, gender, age, symptoms })
    });

    const data = await response.json();

    if (data.success) {
      // Show result banner
      const isAnemic = data.result === 'Anemic';
      let bannerHTML = '';

      if (isAnemic) {
        bannerHTML = `🔴 Prediction Result : <strong>Patient is Anemic</strong> &nbsp;|&nbsp; Confidence: ${data.confidence}%`;
        if (data.symptom_level) bannerHTML += `&nbsp;&nbsp; ⚠️ ${data.symptom_level}`;
        showBanner(bannerHTML, 'anemic-banner');
      } else {
        bannerHTML = `✅ Prediction Result : <strong>Patient is Normal</strong> &nbsp;|&nbsp; Confidence: ${data.confidence}%`;
        if (data.symptom_level) bannerHTML += `&nbsp;&nbsp; ⚠️ ${data.symptom_level}`;
        showBanner(bannerHTML, 'normal-banner');
      }

      // Update stats
      updateStats(data.stats);

      // Add row to table
      addTableRow(data.patient);

      // Update chart
      renderChart(data.stats.anemic, data.stats.normal);

      // Clear form
      clearForm();

    } else {
      showBanner('❌ Prediction failed: ' + data.error, 'warning-banner');
    }
  } catch (err) {
    showBanner('❌ Server error. Make sure Flask is running.', 'warning-banner');
  }

  btn.textContent = 'Predict';
  btn.disabled = false;
}

// ─────────────────────────────────────────────
// UI helpers
// ─────────────────────────────────────────────
function showBanner(html, cls) {
  const banner = document.getElementById('result-banner');
  banner.innerHTML = html;
  banner.className = 'result-banner ' + cls;
  banner.classList.remove('hidden');
  banner.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function updateStats(stats) {
  document.getElementById('stat-total').textContent  = stats.total;
  document.getElementById('stat-anemic').textContent = stats.anemic;
  document.getElementById('stat-normal').textContent = stats.normal;
}

function addTableRow(p) {
  const tbody = document.getElementById('patient-tbody');

  // Remove "no data" message if present
  const noData = document.querySelector('.no-data');
  if (noData) noData.remove();

  const tr = document.createElement('tr');
  const resultClass = p.result === 'Anemic' ? 'anemic-text' : 'normal-text';
  tr.innerHTML = `
    <td>${escHtml(p.name)}</td>
    <td>${p.hb}</td>
    <td>${p.rbc}</td>
    <td>${p.mcv}</td>
    <td>${escHtml(p.gender)}</td>
    <td>${p.age}</td>
    <td>${escHtml(p.symptoms || '—')}</td>
    <td class="${resultClass}">${p.result}</td>
    <td>${p.confidence}%</td>
  `;
  tbody.prepend(tr);

  // Highlight new row briefly
  tr.style.background = 'rgba(0,191,255,0.08)';
  setTimeout(() => tr.style.background = '', 1500);
}

function clearForm() {
  ['inp-name','inp-hb','inp-rbc','inp-mcv','inp-age','inp-symptoms'].forEach(id => {
    document.getElementById(id).value = '';
  });
}

function escHtml(str) {
  return String(str)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;')
    .replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

// ─────────────────────────────────────────────
// Donut Chart
// ─────────────────────────────────────────────
function renderChart(anemic, normal) {
  const ctx = document.getElementById('donutChart').getContext('2d');

  if (donutChart) donutChart.destroy();

  const hasData = anemic > 0 || normal > 0;

  donutChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Anemic', 'Normal'],
      datasets: [{
        data: hasData ? [anemic, normal] : [1, 1],
        backgroundColor: ['#00bfff', '#00c853'],
        borderColor: ['#141820'],
        borderWidth: 3,
        hoverOffset: 8
      }]
    },
    options: {
      cutout: '55%',
      responsive: true,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => {
              if (!hasData) return ' No data yet';
              const total = anemic + normal;
              const pct   = ((ctx.parsed / total) * 100).toFixed(1);
              return ` ${ctx.label}: ${ctx.parsed} (${pct}%)`;
            }
          }
        }
      }
    }
  });
}

// ─────────────────────────────────────────────
// Export CSV
// ─────────────────────────────────────────────
function exportCSV() {
  window.location.href = '/export';
}

// ─────────────────────────────────────────────
// Reports
// ─────────────────────────────────────────────
function updateReports() {
  const total  = parseInt(document.getElementById('stat-total').textContent)  || 0;
  const anemic = parseInt(document.getElementById('stat-anemic').textContent) || 0;
  const normal = parseInt(document.getElementById('stat-normal').textContent) || 0;
  const rate   = total > 0 ? ((anemic / total) * 100).toFixed(1) + '%' : '0%';

  document.getElementById('rpt-total').textContent  = total;
  document.getElementById('rpt-anemic').textContent = anemic;
  document.getElementById('rpt-normal').textContent = normal;
  document.getElementById('rpt-rate').textContent   = rate;
}

// Allow Enter key to trigger predict
document.addEventListener('keydown', e => {
  if (e.key === 'Enter') {
    const active = document.getElementById('section-dashboard');
    if (active && !active.classList.contains('hidden')) predict();
  }
});

// ─────────────────────────────────────────────
// Chatbot Functions
// ─────────────────────────────────────────────
function toggleChatbot() {
  const modal = document.getElementById('chatbot-modal');
  modal.classList.toggle('hidden');
  
  if (!modal.classList.contains('hidden')) {
    document.getElementById('chatbot-input').focus();
  }
}

async function sendChatMessage() {
  const input = document.getElementById('chatbot-input');
  const message = input.value.trim();
  
  if (!message) return;
  
  // Add user message to chat
  addChatMessage(message, 'user');
  input.value = '';
  
  try {
    const response = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message })
    });
    
    const data = await response.json();
    
    if (data.success) {
      addChatMessage(data.response, 'bot');
    } else {
      addChatMessage('Sorry, I encountered an error. Please try again.', 'bot');
    }
  } catch (err) {
    addChatMessage('Server error. Make sure Flask is running.', 'bot');
  }
}

function addChatMessage(text, sender) {
  const messagesDiv = document.getElementById('chatbot-messages');
  const msgDiv = document.createElement('div');
  msgDiv.className = `chat-message ${sender}`;
  msgDiv.textContent = text;
  messagesDiv.appendChild(msgDiv);
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

// Allow Enter key to send message
document.addEventListener('keydown', e => {
  if (e.key === 'Enter') {
    const modal = document.getElementById('chatbot-modal');
    if (modal && !modal.classList.contains('hidden')) {
      sendChatMessage();
    }
  }
});