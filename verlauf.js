// Verlaufsseite: zeigt alle Einträge aus localStorage["armlog"], Export und Import.
// NAMES setzt die Seite: { montag: { title: "...", exs: ["Übung 1", ...] }, ... }
const load = () => JSON.parse(localStorage.getItem('armlog') || '{}');
const de = v => (v || '').replace('.', ',');
const filled = s => s && (s.kg || s.reps);
const list = document.getElementById('list');
const DAYS = ['Sonntag', 'Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag'];

function el(tag, text, cls) {
  const x = document.createElement(tag);
  if (text != null) x.textContent = text;
  if (cls) x.className = cls;
  return x;
}
function nice(d) {
  const [y, m, day] = d.split('-').map(Number);
  return DAYS[new Date(y, m - 1, day).getDay()] + ', ' + String(day).padStart(2, '0') + '.' + String(m).padStart(2, '0') + '.' + y;
}
function exName(page, i) {
  return (NAMES[page] && NAMES[page].exs[i]) || 'Übung ' + (+i + 1);
}

function render() {
  const log = load();
  const dates = Object.keys(log).sort().reverse();
  list.innerHTML = '';
  document.getElementById('empty').hidden = dates.length > 0;
  for (const d of dates) {
    for (const page of Object.keys(log[d])) {
      const card = el('section', null, 'card');
      card.append(el('h2', nice(d)), el('p', NAMES[page] ? NAMES[page].title : page, 'target'));
      const table = el('table');
      for (const i of Object.keys(log[d][page]).sort((a, b) => a - b)) {
        const sets = log[d][page][i].filter(filled);
        if (!sets.length) continue;
        const tr = el('tr');
        tr.append(el('td', exName(page, i)), el('td', sets.map(s => (de(s.kg) || '?') + ' kg × ' + (s.reps || '?')).join(' · ')));
        table.appendChild(tr);
      }
      const wrap = el('div', null, 'scroll');
      wrap.appendChild(table);
      const del = el('button', 'Einheit löschen', 'del');
      del.onclick = () => {
        if (!confirm('Einheit vom ' + nice(d) + ' wirklich löschen?')) return;
        const l = load();
        delete l[d][page];
        if (!Object.keys(l[d]).length) delete l[d];
        localStorage.setItem('armlog', JSON.stringify(l));
        render();
      };
      card.append(wrap, del);
      list.appendChild(card);
    }
  }
}

function download(name, type, text) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], { type }));
  a.download = name;
  a.click();
  URL.revokeObjectURL(a.href);
}
const stamp = () => new Date().toISOString().slice(0, 10);

document.getElementById('json').onclick = () =>
  download('armlog-' + stamp() + '.json', 'application/json', JSON.stringify(load(), null, 2));

document.getElementById('csv').onclick = () => {
  const log = load(), rows = [['Datum', 'Einheit', 'Übung', 'Satz', 'kg', 'Wdh']];
  for (const d of Object.keys(log).sort())
    for (const page of Object.keys(log[d]))
      for (const i of Object.keys(log[d][page]))
        log[d][page][i].forEach((s, k) => {
          if (filled(s)) rows.push([d, page, exName(page, i), k + 1, de(s.kg), s.reps || '']);
        });
  const csv = rows.map(r => r.map(v => '"' + String(v).replace(/"/g, '""') + '"').join(';')).join('\n');
  download('armlog-' + stamp() + '.csv', 'text/csv', '﻿' + csv);
};

document.getElementById('import').onchange = async ev => {
  const file = ev.target.files[0];
  ev.target.value = '';
  if (!file) return;
  let data;
  try {
    data = JSON.parse(await file.text());
    if (!data || typeof data !== 'object' || Array.isArray(data) ||
        !Object.keys(data).every(d => /^\d{4}-\d{2}-\d{2}$/.test(d))) throw 0;
  } catch (e) {
    alert('Die Datei ist keine gültige Sicherung.');
    return;
  }
  const n = Object.keys(data).length;
  if (!confirm(n + ' Trainingstage importieren? Gleiche Tage und Einheiten werden überschrieben.')) return;
  const log = load();
  for (const d of Object.keys(data)) log[d] = Object.assign(log[d] || {}, data[d]);
  localStorage.setItem('armlog', JSON.stringify(log));
  render();
};

render();
