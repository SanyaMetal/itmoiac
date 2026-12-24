const el = id => document.getElementById(id);
const show = (id, value) => { el(id).textContent = value || '—'; };
const colors = ['#52e2c8', '#8aa9ff', '#efad6b', '#c099f8', '#ff859c'];
const instances = new Map();
let busy = false;
let startTime = null;

function drawClock() {
  if (startTime === null) return;
  const seconds = Math.floor((performance.now() - startTime) / 1000);
  const parts = [Math.floor(seconds / 3600), Math.floor(seconds / 60) % 60, seconds % 60];
  show('uptime', parts.map(n => String(n).padStart(2, '0')).join(':'));
}

function display(data, latency) {
  const inCluster = data.runtime === 'Kubernetes';
  const docker = data.runtime === 'Docker';
  const runtime = data.runtime === 'Local' ? 'Локальный запуск' : data.runtime;
  el('status').dataset.state = 'ok';
  show('status', 'В сети');
  show('runtime', runtime);
  show('env', runtime);
  show('caption', inCluster ? 'Под, ответивший на запрос' : docker ? 'Контейнер' : 'Имя хоста');
  show('name', data.instance);
  show('nodeLabel', inCluster ? 'Нода' : 'Система');
  show('node', inCluster ? data.node_name : data.platform);
  show('nsLabel', inCluster ? 'Namespace' : 'Python');
  show('namespace', inCluster ? data.namespace : data.python);
  show('ipLabel', inCluster ? 'IP пода' : 'Адрес API');
  show('ip', inCluster ? data.pod_ip : '/api/info');
  show('version', 'v' + data.version);
  show('latency', latency);
  startTime = performance.now() - data.uptime_seconds * 1000;
  drawClock();
  el('error').hidden = true;
}

function logRequest(status, latency, data) {
  const rows = el('rows');
  const row = rows.insertRow(0);
  const time = new Date().toLocaleTimeString('ru-RU', {hour12: false});
  const values = [time, data?.instance || '—', data ? 'v' + data.version : '—', status, latency];
  for (const value of values) row.insertCell().textContent = value;
  if (data) {
    // Один и тот же под отмечен одним цветом до очистки истории.
    if (!instances.has(data.instance)) instances.set(data.instance, colors[instances.size % colors.length]);
    row.style.setProperty('--instance', instances.get(data.instance));
  } else {
    row.className = 'failed';
  }
  if (rows.rows.length > 30) rows.deleteRow(-1);
  show('count', String(rows.rows.length));
  el('empty').hidden = true;
  el('clear').disabled = false;
}

async function request() {
  if (busy) return;
  busy = true;
  el('refresh').disabled = true;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 4500);
  const started = performance.now();
  const latency = () => Math.round(performance.now() - started) + ' мс';
  let status = 'Сбой';
  try {
    const response = await fetch('/api/info', {cache: 'no-store', signal: controller.signal});
    status = String(response.status);
    if (!response.ok) throw new Error('HTTP ' + status);
    status = 'Ошибка';
    const data = await response.json();
    if (!data.instance || !data.version || !Number.isFinite(data.uptime_seconds)) throw new Error();
    const elapsed = latency();
    display(data, elapsed);
    logRequest('200 OK', elapsed, data);
  } catch (error) {
    startTime = null;
    el('status').dataset.state = 'error';
    show('status', 'Нет ответа');
    show('uptime', '—');
    show('latency', '—');
    show('error', 'Не удалось получить данные. Проверьте подключение и повторите запрос.');
    el('error').hidden = false;
    show('caption', 'Последний успешный ответ');
    if (!el('runtime').textContent) show('name', 'Нет данных');
    logRequest(error.name === 'AbortError' ? 'Таймаут' : status, latency());
  } finally {
    clearTimeout(timer);
    el('refresh').disabled = false;
    busy = false;
  }
}

el('clear').onclick = () => {
  el('rows').replaceChildren();
  instances.clear();
  show('count', '0');
  el('empty').hidden = false;
  el('clear').disabled = true;
};
el('refresh').onclick = request;
setInterval(drawClock, 1000);
setInterval(() => { if (!document.hidden && el('auto').checked) request(); }, 5000);
request();
