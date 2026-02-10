const statusEl = document.getElementById('status');
const streamEl = document.getElementById('stream');
const alertsEl = document.getElementById('alerts');
const connectBtn = document.getElementById('connect-btn');
const filterInput = document.getElementById('session-filter');

const params = new URLSearchParams(window.location.search);
const wsFromQuery = params.get('ws');
const WS_URL = wsFromQuery || window.WS_URL || 'ws://localhost:8080/ws/pharmacist';

let ws;
let currentFilter = '';

function setStatus(text) {
  statusEl.textContent = text;
}

function matchesFilter(session) {
  if (!currentFilter) return true;
  return (session || '').includes(currentFilter);
}

function addMessage(role, text, session) {
  if (!matchesFilter(session)) return;
  const div = document.createElement('div');
  div.className = 'message';
  const time = new Date().toLocaleTimeString();
  const sessionTag = session ? `세션: ${session}` : '세션: 없음';
  div.innerHTML = `<div class="meta">${time} · ${role} · ${sessionTag}</div><div>${text}</div>`;
  streamEl.appendChild(div);
  streamEl.scrollTop = streamEl.scrollHeight;
}

function addAlert(text, session) {
  if (!matchesFilter(session)) return;
  const div = document.createElement('div');
  div.className = 'alert';
  div.textContent = session ? `[${session}] ${text}` : text;
  alertsEl.appendChild(div);
}

function connect() {
  setStatus('연결 중...');
  ws = new WebSocket(WS_URL);

  ws.onopen = () => setStatus('실시간 연결됨');
  ws.onclose = () => setStatus('연결 끊김');
  ws.onerror = () => setStatus('연결 오류');

  ws.onmessage = (event) => {
    try {
      const payload = JSON.parse(event.data);
      if (payload.type === 'message') {
        addMessage(payload.role || 'patient', payload.text || '', payload.session);
      }
      if (payload.type === 'alert') {
        addAlert(payload.text || '개입이 필요합니다', payload.session);
      }
    } catch (e) {
      addMessage('system', event.data, '');
    }
  };
}

connectBtn.addEventListener('click', () => {
  addAlert('약사 연결 요청됨', currentFilter || '');
});

filterInput.addEventListener('input', (e) => {
  currentFilter = e.target.value.trim();
  streamEl.innerHTML = '';
  alertsEl.innerHTML = '';
});

connect();
