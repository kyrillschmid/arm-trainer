// Trainingslog für die Tagesseiten. PAGE und BLOCKS setzt die jeweilige Seite.
// Speicherformat in localStorage["armlog"]:
// { "2026-11-30": { "montag": { "0": [ {kg:"20", reps:"12"}, ... ] } } }
const sel = document.getElementById('block');
const dateEl = document.getElementById('date');

const load = () => JSON.parse(localStorage.getItem('armlog') || '{}');
const de = v => (v || '').replace('.', ',');
const filled = s => s && (s.kg || s.reps);
const fmt = d => d.slice(8) + '.' + d.slice(5, 7) + '.';
function today() {
  const d = new Date();
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
}

function prev(log, i) {
  const ds = Object.keys(log)
    .filter(d => d < dateEl.value && log[d][PAGE] && (log[d][PAGE][i] || []).some(filled))
    .sort();
  if (!ds.length) return null;
  const d = ds[ds.length - 1];
  return { date: d, sets: log[d][PAGE][i] };
}

function put(i, k, field, value) {
  const log = load(), d = dateEl.value;
  log[d] = log[d] || {};
  const day = (log[d][PAGE] = log[d][PAGE] || {});
  const sets = (day[i] = day[i] || []);
  sets[k] = Object.assign({ kg: '', reps: '' }, sets[k]);
  sets[k][field] = value.trim().replace(',', '.');
  if (!sets.some(filled)) delete day[i];
  if (!Object.keys(day).length) delete log[d][PAGE];
  if (!Object.keys(log[d]).length) delete log[d];
  localStorage.setItem('armlog', JSON.stringify(log));
}

function field(i, k, name, value, placeholder, row) {
  const inp = document.createElement('input');
  inp.type = 'text';
  inp.inputMode = name === 'kg' ? 'decimal' : 'numeric';
  inp.value = name === 'kg' ? de(value) : value || '';
  inp.placeholder = name === 'kg' ? de(placeholder) : placeholder || '';
  inp.setAttribute('aria-label', (name === 'kg' ? 'Gewicht' : 'Wiederholungen') + ' Satz ' + (k + 1));
  inp.oninput = () => {
    put(i, k, name, inp.value);
    row.classList.toggle('done', [...row.querySelectorAll('input')].every(x => x.value.trim()));
    status();
  };
  return inp;
}

function status() {
  const cur = (load()[dateEl.value] || {})[PAGE] || {};
  const n = Object.values(cur).reduce((a, sets) => a + sets.filter(s => s && s.reps).length, 0);
  document.getElementById('status').textContent = n ? n + ' Sätze eingetragen, automatisch gespeichert' : 'Noch nichts eingetragen';
}

function render() {
  const b = +sel.value, log = load();
  const cur = (log[dateEl.value] || {})[PAGE] || {};
  let n = 0;
  document.querySelectorAll('.card[data-sets]').forEach((c, i) => {
    const planned = JSON.parse(c.dataset.sets)[b];
    const have = cur[i] || [];
    c.hidden = planned === 0 && !have.some(filled);
    if (c.hidden) return;
    n++;
    c.querySelector('.num').textContent = n;
    c.querySelector('.cnt').textContent = planned;

    const p = prev(log, i);
    c.querySelector('.last').textContent = p
      ? 'Letztes Mal (' + fmt(p.date) + '): ' + p.sets.filter(filled).map(s => (de(s.kg) || '?') + ' kg × ' + (s.reps || '?')).join(' · ')
      : 'Noch kein früherer Eintrag für diese Übung.';

    const box = c.querySelector('.sets');
    box.innerHTML = '';
    for (let k = 0; k < Math.max(planned, have.length); k++) {
      const v = have[k] || {}, pv = (p && p.sets[k]) || {};
      const row = document.createElement('div');
      row.className = 'set' + (v.kg && v.reps ? ' done' : '');
      const label = document.createElement('span');
      label.className = 'lbl';
      label.textContent = 'Satz ' + (k + 1);
      row.append(label, field(i, k, 'kg', v.kg, pv.kg, row), 'kg ×', field(i, k, 'reps', v.reps, pv.reps, row), 'Wdh.');
      box.appendChild(row);
    }
  });
  status();
}

sel.value = localStorage.getItem('arm:block') || '0';
sel.onchange = () => { localStorage.setItem('arm:block', sel.value); render(); };
dateEl.value = today();
dateEl.onchange = () => { if (!dateEl.value) dateEl.value = today(); render(); };
render();
