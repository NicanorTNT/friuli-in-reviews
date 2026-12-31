'use strict';
const D = JSON.parse(document.getElementById('D').textContent),
  {
    T,
    A,
    R,
    P
  } = D;
const $ = i => document.getElementById(i),
  MM = ['gen', 'feb', 'mar', 'apr', 'mag', 'giu', 'lug', 'ago', 'set', 'ott', 'nov', 'dic'],
  SN = ['Inverno', 'Primavera', 'Estate', 'Autunno'],
  sea = m => Math.floor(m % 12 / 3),
  TV = ['Non indicato', 'In coppia', 'In famiglia', 'Con amici', 'Da solo', 'Per affari'],
  LN = ['Italiano', 'Inglese', 'Tedesco', 'Russo', 'Altre'],
  PE = [
    ['2017-2019', 2017, 2019, 'var(--c1)'],
    ['2020-2021', 2020, 2021, 'var(--c2)'],
    ['2022', 2022, 2022, 'var(--c3)']
  ],
  Y0 = 2012,
  Y1 = 2022,
  FEW = 30;
// R: una riga per recensione [attrazione, anno, mese, voto, tipo di viaggio, lingua]
// A: [nome, tipo, categoria TripAdvisor, voto, recensioni dichiarate, raccolte, provincia]
const nf = new Intl.NumberFormat('it-IT', {
    useGrouping: 'always'
  }),
  f = (x, d = 1) => x.toLocaleString('it-IT', {
    minimumFractionDigits: d,
    maximumFractionDigits: d
  }),
  pc = (a, b, d = 1) => b ? f(100 * a / b, d) + '%' : '–';

function el(t, a, ...c) {
  const e = document.createElement(t);
  for (const k in a || {}) k === 'style' ? e.style.cssText = a[k] : k.startsWith('on') ? e.addEventListener(k.slice(2),
    a[k]) : e.setAttribute(k, a[k]);
  e.append(...c.filter(x => x != null));
  return e
}

function sv(t, a, x) {
  const e = document.createElementNS('http://www.w3.org/2000/svg', t);
  for (const k in a) e.setAttribute(k, a[k]);
  if (x != null) e.textContent = x;
  return e
}
const put = (i, ...n) => $(i).replaceChildren(...n),
  vuoto = () => el('p', {
    class: 'vz'
  }, 'Nessun dato con questi filtri.');
const cnt = (rows, k, n) => {
  const o = Array(n).fill(0);
  for (const r of rows) o[k(r)]++;
  return o
};

function table(h, rows, cls = 't', left = 1) {
  return el('table', {
    class: cls
  }, el('thead', {}, el('tr', {}, ...h.map((x, i) => el('th', {
    scope: 'col',
    class: i < left ? 'l' : ''
  }, x)))), el('tbody', {}, ...rows.map(r => el('tr', {}, ...r.map((x, i) => x instanceof Node && x.tagName ===
    'TD' ? x : i ? el('td', {
      class: i < left ? 'l' : ''
    }, x) : el('th', {
      scope: 'row',
      class: 'l'
    }, x))))))
}
const numeri = (h, rows) => {
  const d = el('details', {}, el('summary', {}, 'Vedi i numeri'), el('div', {
    class: 'tw'
  }, table(h, rows)));
  return d
};

function keep(id, h, rows) {
  const o = $(id).querySelector('details')?.open;
  const d = numeri(h, rows);
  d.open = !!o;
  put(id, d)
}

function bars(rows, max) {
  max = max || Math.max(...rows.map(r => r.v), 1e-9);
  return rows.map(r => el('div', {
    class: 'br',
    'data-tip': r.tip
  }, el('span', {}, r.l), el('div', {
    class: 'tr'
  }, el('i', {
    style: `width:calc((100% - 64px)*${r.v/max})`
  }), el('span', {}, r.t))))
}

function cell(p, max, tip, txt) {
  const x = max ? Math.min(1, p / max) : 0;
  return el('td', {
    class: 'c' + (x > .82 ? ' hi' : ''),
    style: `--p:${(x*100).toFixed(0)}%`,
    'data-tip': tip
  }, txt)
}
const nice = m => {
  const p = 10 ** Math.floor(Math.log10(m || 1));
  return [1, 2, 2.5, 5, 10].map(k => k * p).find(v => v >= m / 4) || p
};

function columns(host, lab, val, o) {
  host = $(host);
  const W = Math.max(host.clientWidth, 280),
    H = o.h || 250,
    l = 44,
    b = o.sub ? 40 : 24,
    t = 22,
    mx = Math.max(...val);
  if (!mx) {
    host.replaceChildren(vuoto());
    return
  }
  const st = nice(mx),
    top = Math.ceil(mx / st) * st,
    s = sv('svg', {
      viewBox: `0 0 ${W} ${H}`,
      height: H,
      role: 'img',
      'aria-label': o.aria
    }),
    bw = (W - l) / lab.length,
    y = v => t + (H - b - t) * (1 - v / top);
  if (o.band)
    for (const i of o.band) s.append(sv('rect', {
      x: l + i * bw,
      y: t - 14,
      width: bw,
      height: H - b - t + 14,
      fill: 'var(--band)'
    }));
  for (let v = 0; v <= top + 1e-9; v += st) {
    s.append(sv('line', {
      x1: l,
      x2: W,
      y1: y(v),
      y2: y(v),
      stroke: v ? 'var(--grid)' : 'var(--base)'
    }), sv('text', {
      x: l - 6,
      y: y(v) + 4,
      'text-anchor': 'end'
    }, o.ax(v)))
  }
  lab.forEach((q, i) => {
    const w = Math.min(24, bw - 4),
      x = l + i * bw + (bw - w) / 2,
      yy = y(val[i]),
      h = H - b - yy,
      r = Math.min(4, h),
      g = sv('g', {
        'data-tip': o.tip(i)
      });
    g.append(sv('rect', {
      x: l + i * bw,
      y: t,
      width: bw,
      height: H - b - t,
      fill: 'transparent'
    }));
    if (h > 0) g.append(sv('path', {
      d: `M${x},${H-b}V${yy+r}q0,${-r} ${r},${-r}H${x+w-r}q${r},0 ${r},${r}V${H-b}Z`,
      fill: 'var(--c1)'
    }));
    if (bw > 30 && val[i]) g.append(sv('text', {
      x: x + w / 2,
      y: yy - 5,
      'text-anchor': 'middle',
      class: 'v'
    }, o.lb(val[i])));
    g.append(sv('text', {
      x: x + w / 2,
      y: H - b + 16,
      'text-anchor': 'middle'
    }, bw > 30 ? q : String(q).slice(o.sh || 0, (o.sh || 0) + (o.sl || 2))));
    if (o.sub && bw > 44) g.append(sv('text', {
      x: x + w / 2,
      y: H - b + 32,
      'text-anchor': 'middle',
      'font-size': 11
    }, o.sub[i]));
    s.append(g)
  });
  host.replaceChildren(s)
}

function lines(host, lab, ser, o) {
  const W = Math.max(host.clientWidth, 200),
    H = o.h,
    l = o.l || 40,
    t = 10,
    b = 22,
    rr = 8,
    mx = Math.max(...ser.flatMap(s => s.v || [0]));
  if (!mx) {
    host.replaceChildren(vuoto());
    return
  }
  const st = o.two ? mx : nice(mx),
    top = o.two ? mx : Math.ceil(mx / st) * st,
    x = i => l + (W - l - rr) * (lab.length > 1 ? i / (lab.length - 1) : .5),
    y = v => t + (H - b - t) * (1 - v / top),
    s = sv('svg', {
      viewBox: `0 0 ${W} ${H}`,
      height: H,
      role: 'img',
      'aria-label': o.aria
    });
  if (o.band) {
    const d = (W - l - rr) / (lab.length - 1) / 2,
      a = o.band[0],
      z = o.band[o.band.length - 1];
    s.append(sv('rect', {
      x: x(a) - d,
      y: t,
      width: x(z) - x(a) + 2 * d,
      height: H - b - t,
      fill: 'var(--band)'
    }))
  }
  for (let v = 0; v <= top + 1e-9; v += st) s.append(sv('line', {
    x1: l,
    x2: W - rr,
    y1: y(v),
    y2: y(v),
    stroke: v ? 'var(--grid)' : 'var(--base)'
  }), sv('text', {
    x: l - 6,
    y: y(v) + 4,
    'text-anchor': 'end'
  }, o.ax(v)));
  lab.forEach((q, i) => {
    if (!o.few || i === 0 || i === lab.length - 1) s.append(sv('text', {
      x: x(i),
      y: H - 5,
      'text-anchor': o.few ? (i ? 'end' : 'start') : 'middle'
    }, W < 430 && !o.few ? q[0] : q))
  });
  for (const k of ser)
    if (k.v) {
      s.append(sv('polyline', {
        points: k.v.map((v, i) => x(i) + ',' + y(v)).join(' '),
        fill: 'none',
        stroke: k.c,
        'stroke-width': 2,
        'stroke-linejoin': 'round',
        'stroke-linecap': 'round'
      }))
    }
  const c = sv('line', {
      y1: t,
      y2: H - b,
      stroke: 'var(--ink2)',
      visibility: 'hidden'
    }),
    dots = ser.filter(k => k.v).map(k => [k, sv('circle', {
      r: 4,
      fill: k.c,
      stroke: 'var(--s)',
      'stroke-width': 2,
      visibility: 'hidden'
    })]);
  s.append(c, ...dots.map(d => d[1]));
  s.addEventListener('pointermove', e => {
    const r = s.getBoundingClientRect(),
      i = Math.max(0, Math.min(lab.length - 1, Math.round((e.clientX - r.left - l) / (W - l - rr) * (lab.length -
        1))));
    c.setAttribute('x1', x(i));
    c.setAttribute('x2', x(i));
    c.setAttribute('visibility', 'visible');
    for (const [k, d] of dots) {
      d.setAttribute('cx', x(i));
      d.setAttribute('cy', y(k.v[i]));
      d.setAttribute('visibility', 'visible')
    }
    tip(o.tip(i), e.clientX, e.clientY)
  });
  s.addEventListener('pointerleave', () => {
    for (const n of [c, ...dots.map(d => d[1])]) n.setAttribute('visibility', 'hidden');
    notip()
  });
  host.replaceChildren(s)
}
const TP = $('tip');

function tip(t, x, y) {
  const [a, ...b] = t.split('\n');
  TP.replaceChildren(el('b', {}, a), b.join('\n'));
  TP.style.display = 'block';
  const r = TP.getBoundingClientRect();
  TP.style.left = Math.max(6, Math.min(x + 14, innerWidth - r.width - 6)) + 'px';
  TP.style.top = (y + r.height + 20 > innerHeight ? y - r.height - 10 : y + 14) + 'px'
}
const notip = () => TP.style.display = 'none';
document.addEventListener('pointermove', e => {
  const n = e.target.closest?.('[data-tip]');
  if (n) tip(n.dataset.tip, e.clientX, e.clientY);
  else if (!e.target.closest?.('svg')) notip()
});
document.addEventListener('scroll', notip, {
  passive: true
});
// filtri
const nR = cnt(R, r => r[0], A.length);
for (let y = 2023; y >= 2010; y--) {
  $('f0').append(el('option', {
    value: y
  }, y));
  $('f1').append(el('option', {
    value: y
  }, y))
}
$('f0').prepend(el('option', {
  value: '',
  selected: ''
}, 'Inizio'));
$('f1').prepend(el('option', {
  value: '',
  selected: ''
}, 'Fine'));
$('f0').value = $('f1').value = '';
$('ft').append(el('option', {
  value: ''
}, 'Tutti'), ...T.map((t, i) => el('option', {
  value: i
}, t)));
$('fp').append(el('option', {
  value: ''
}, 'Tutte'), ...P.map((p, i) => i).filter(i => R.some(r => A[r[0]][6] === i)).map(i => el('option', {
  value: i
}, P[i])));
// un'attrazione è visibile se rispetta i filtri tipo di visita e provincia
const okA = a => ($('ft').value === '' || A[a][1] === +$('ft').value) && ($('fp').value === '' || A[a][6] === +$(
  'fp').value);

function attOpt() {
  const t = $('ft').value,
    v = $('fa').value;
  $('fa').replaceChildren(el('option', {
    value: ''
  }, 'Tutte'), ...T.map((n, i) => i).filter(i => t === '' || +t === i).map(i => el('optgroup', {
    label: T[i]
  }, ...A.map((a, j) => j).filter(j => A[j][1] === i && nR[j] && okA(j)).sort((a, b) => nR[b] - nR[a]).map(j => el(
    'option', {
      value: j
    }, `${A[j][0]} (${nf.format(nR[j])})`)))).filter(g => g.children.length));
  $('fa').value = v;
  if ($('fa').selectedIndex < 0) $('fa').value = ''
}
let cur = 'sintesi',
  F = [],
  V = [];
const nTxt = n => n < FEW && n > 0 ? '*' : '';

function calc() {
  const a = +$('f0').value || 0,
    b = +$('f1').value || 9999,
    s = $('fs').value,
    x = $('fa').value,
    per = $('f0').value || $('f1').value || s !== '';
  const base = R.filter(r => okA(r[0]) && (x === '' || r[0] === +x));
  F = base.filter(r => !per || (r[1] && r[1] >= a && r[1] <= b && (s === '' || sea(r[2]) === +s)));
  V = F.filter(r => r[1] >= Y0 && r[1] <= Y1);
  const sm = base.filter(r => !r[1]).length,
    fu = F.filter(r => r[1] && (r[1] < Y0 || r[1] > Y1)).length;
  $('stato').textContent = cur === 'collegamenti' ? 'In questa scheda il periodo si sceglie sopra la mappa.' :
    `${nf.format(F.length)} visite recensite su ${nf.format(R.length)}.` + (per && sm ?
      ` Escluse ${nf.format(sm)} senza mese di visita.` : '') + (F.length && F.length < FEW ?
      ' Campione piccolo: leggi le percentuali con cautela.' : '');
  document.querySelectorAll('.esc').forEach(e => e.textContent =
    `Basato su ${nf.format(V.length)} visite recensite; escluse ${nf.format(sm)} senza mese di visita e ${nf.format(fu)} fuori periodo.`
    )
}
const mean = r => r.reduce((s, x) => s + x[3], 0) / r.length,
  alti = r => pc(r.filter(x => x[3] >= 4).length, r.length);
const TOT = [f(mean(R), 2), alti(R)];

function draw() {
  const n = F.length,
    byA = cnt(F, r => r[0], A.length),
    byT = T.map(() => []);
  for (const r of F) byT[A[r[0]][1]].push(r);
  const tt = T.map((_, i) => i).filter(i => byT[i].length).sort((a, b) => byT[b].length - byT[a].length);
  // numeri chiave e attrazioni
  put('kp', ...[
    ['Visite recensite', nf.format(n), nf.format(R.length)],
    ['Attrazioni recensite', nf.format(byA.filter(Boolean).length), nf.format(nR.filter(Boolean).length)],
    ['Voto medio', n ? f(mean(F), 2) : '–', TOT[0]],
    ['Recensioni con 4 o 5 stelle', alti(F), TOT[1]]
  ].map(([a, b, c]) => el('div', {
    class: 'k'
  }, el('span', {
    class: 'm'
  }, a), el('b', {}, b), n < R.length ? el('small', {}, 'Senza filtri: ' + c) : null)));
  const tp = byA.map((v, i) => [v, i]).filter(x => x[0]).sort((a, b) => b[0] - a[0]);
  put('top', ...(n ? bars(tp.slice(0, 12).map(([v, i]) => ({
    l: A[i][0],
    v,
    t: nf.format(v),
    tip: `${nf.format(v)} visite recensite\n${A[i][0]}\n${T[A[i][1]]}\n${pc(v,n)} della selezione`
  }))) : [vuoto()]));
  const sx = $('fa').value;
  put('att', table(['Attrazione', 'Tipo di visita', 'Provincia', 'Visite recensite', 'Voto TripAdvisor', 'Recensioni dichiarate',
    'Raccolte nei file'
  ], A.map((a, i) => i).filter(i => okA(i) && (sx === '' || i === +sx)).sort((a, b) =>
    byA[b] - byA[a]).map(i => [A[i][0], T[A[i][1]], P[A[i][6]], nf.format(byA[i]), A[i][3] == null ? '–' : f(A[i][3]), A[i][
    4] == null ? '–' : nf.format(A[i][4]), nf.format(A[i][5])
  ]), 't', 3));
  // tipi di visita
  put('tq', ...(n ? bars(tt.map(i => ({
    l: T[i],
    v: byT[i].length,
    t: pc(byT[i].length, n),
    tip: `${pc(byT[i].length,n)} delle visite recensite\n${T[i]}\n${nf.format(byT[i].length)} recensioni`
  }))) : [vuoto()]));
  put('tq0', ...(n ? bars(tt.map(i => ({
    l: T[i],
    v: byT[i].length,
    t: pc(byT[i].length, n),
    tip: `${pc(byT[i].length,n)} delle visite recensite\n${T[i]}\n${nf.format(byT[i].length)} recensioni`
  }))) : [vuoto()]));
  put('tv', n ? table(['Tipo', 'Recensioni', 'Voto medio', '4 o 5 stelle'], tt.map(i => [T[i], nf.format(byT[
    i].length) + nTxt(byT[i].length), f(mean(byT[i]), 2), alti(byT[i])])) : vuoto(), el(
    'p', {
      class: 'm'
    }, '* meno di 30 recensioni'));
  // profilo dei visitatori
  const heatT = (id, k, labs, skip, extra) => {
    const tot = byT.map(q => {
        const c = cnt(q, r => r[k], labs.length);
        return [c, q.length - (skip != null ? c[skip] : 0)]
      }),
      ix = labs.map((_, i) => i).filter(i => i !== skip);
    const mx = Math.max(...tt.flatMap(i => tot[i][1] >= FEW ? ix.map(j => tot[i][0][j] / tot[i][1]) : [0]), .01);
    put(id, n ? table(['Tipo di visita', ...ix.map(j => labs[j]), 'Base', ...(extra ? ['Non indicato'] : [])], tt.map(
      i => {
        const [c, m] = tot[i];
        return [T[i], ...ix.map(j => cell(m ? c[j] / m : 0, mx,
          `${pc(c[j],m)} ${labs[j]}\n${T[i]}\n${nf.format(c[j])} recensioni su ${nf.format(m)}`, pc(c[j],
            m, 0))), nf.format(m) + nTxt(m), ...(extra ? [pc(c[skip], byT[i].length, 0)] : [])]
      }), 'h') : vuoto())
  };
  heatT('pv', 4, TV, 0, true);
  heatT('pl', 5, LN, null, false);
  const byP = cnt(F, r => A[r[0]][6], P.length);
  put('pq', ...(n ? bars(P.map((p, i) => i).filter(i => byP[i]).sort((a, b) => byP[b] - byP[a]).map(i => ({
    l: P[i],
    v: byP[i],
    t: pc(byP[i], n),
    tip: `${pc(byP[i],n)} delle visite recensite\n${P[i]}\n${nf.format(byP[i])} recensioni`
  }))) : [vuoto()]));
  // andamento annuale
  const ys = [];
  for (let y = Math.max(Y0, +$('f0').value || 0); y <= Math.min(Y1, +$('f1').value || 9999); y++) ys.push(y);
  const cy = ys.map(() => 0),
    ty = T.map(() => ys.map(() => 0)),
    my = ys.map(() => Array(12).fill(0)),
    tm = T.map(() => Array(12).fill(0)),
    pm = P.map(() => Array(12).fill(0)),
    mm = Array(12).fill(0);
  for (const r of V) {
    const i = r[1] - ys[0],
      t = A[r[0]][1],
      m = r[2] - 1;
    cy[i]++;
    ty[t][i]++;
    my[i][m]++;
    tm[t][m]++;
    pm[A[r[0]][6]][m]++;
    mm[m]++
  }
  const vv = cy.map((v, i) => i && cy[i - 1] ? (v >= cy[i - 1] ? '+' : '−') + f(Math.abs(v / cy[i - 1] - 1) * 100, 0) +
      '%' : '–'),
    cov = ys.map((y, i) => i).filter(i => ys[i] === 2020 || ys[i] === 2021),
    N = V.length,
    vt = tt.filter(i => ty[i].some(Boolean));
  columns('an', ys, cy, {
    h: 290,
    aria: 'Visite recensite per anno',
    band: cov,
    sub: vv,
    ax: v => nf.format(v),
    lb: v => nf.format(v),
    sh: 2,
    tip: i => `${nf.format(cy[i])} visite recensite\n${ys[i]}\nVariazione: ${vv[i]}`
  });
  columns('an0', ys, cy, {
    h: 210,
    aria: 'Visite recensite per anno',
    band: cov,
    ax: v => nf.format(v),
    lb: v => nf.format(v),
    sh: 2,
    tip: i => `${nf.format(cy[i])} visite recensite\n${ys[i]}\nVariazione: ${vv[i]}`
  });
  columns('ms0', MM, mm.map(v => N ? 100 * v / N : 0), {
    h: 200,
    aria: 'Quota per mese',
    ax: v => f(v, v % 1 ? 1 : 0) + '%',
    lb: v => f(v, 0) + '%',
    sh: 0,
    sl: 1,
    tip: i => `${pc(mm[i],N)} delle visite recensite\n${MM[i]}\n${nf.format(mm[i])} recensioni`
  });
  keep('anT', ['Anno', 'Visite recensite', 'Variazione'], ys.map((y, i) => [y, nf.format(cy[i]), vv[i]]));
  $('sm').replaceChildren();
  if (!N || ys.length < 2) put('sm', el('p', {
    class: 'vz'
  }, N ? 'Seleziona almeno due anni per vedere l’andamento.' : 'Nessun dato con questi filtri.'));
  else
    for (const i of vt) {
      const h = el('div'),
        q = el('div', {}, el('h4', {}, T[i] + nTxt(ty[i].reduce((a, b) => a + b))), h);
      $('sm').append(q);
      lines(h, ys, [{
        v: ty[i],
        c: 'var(--c1)'
      }], {
        h: 120,
        two: true,
        few: true,
        band: cov.length ? cov : null,
        aria: 'Andamento ' + T[i],
        ax: v => nf.format(v),
        tip: j => `${nf.format(ty[i][j])} visite recensite\n${T[i]}, ${ys[j]}\n${pc(ty[i][j],cy[j])} dell'anno`
      })
    }
  keep('smT', ['Tipo di visita', ...ys], vt.map(i => [T[i], ...ty[i].map(v => nf.format(v))]));
  // stagionalità
  columns('ms', MM, mm.map(v => N ? 100 * v / N : 0), {
    aria: 'Quota per mese',
    ax: v => f(v, v % 1 ? 1 : 0) + '%',
    lb: v => f(v, 0) + '%',
    sh: 0,
    sl: 1,
    tip: i => `${pc(mm[i],N)} delle visite recensite\n${MM[i]}\n${nf.format(mm[i])} recensioni`
  });
  keep('msT', ['Mese', 'Visite recensite', 'Quota'], MM.map((m, i) => [m, nf.format(mm[i]), pc(mm[i], N)]));
  const ss = [0, 0, 0, 0];
  mm.forEach((v, i) => ss[sea(i + 1)] += v);
  put('st', ...(N ? bars(SN.map((s, i) => ({
    l: s,
    v: ss[i],
    t: pc(ss[i], N),
    tip: `${pc(ss[i],N)} delle visite recensite\n${s}\n${nf.format(ss[i])} recensioni`
  }))) : [vuoto()]));
  const hrow = (rows, lab, id, h0) => {
    const s = rows.map(r => r.reduce((a, b) => a + b, 0)),
      mx = Math.max(...rows.flatMap((r, i) => s[i] >= FEW ? r.map(v => v / s[i]) : [0]), .01);
    put(id, N ? table([h0, ...MM, 'Totale'], rows.map((r, i) => [lab[i], ...r.map((v, m) => cell(s[i] ? v / s[i] : 0,
      mx, `${pc(v,s[i])}\n${lab[i]}, ${MM[m]}\n${nf.format(v)} visite recensite`, s[i] ? f(100 * v / s[i],
        0) : '–')), nf.format(s[i]) + nTxt(s[i])]), 'h') : vuoto(), el('p', {
      class: 'm'
    }, 'Valori in percentuale. * meno di 30 recensioni'))
  };
  hrow(my, ys, 'hm', 'Anno');
  hrow(vt.map(i => tm[i]), vt.map(i => T[i]), 'ht', 'Tipo di visita');
  const vp = P.map((p, i) => i).filter(i => pm[i].some(Boolean));
  hrow(vp.map(i => pm[i]), vp.map(i => P[i]), 'hp', 'Provincia');
  // confronto tra i tre periodi
  const pp = PE.map(([l, a, b, c]) => {
    const q = V.filter(r => r[1] >= a && r[1] <= b);
    return {
      l,
      c,
      n: q.length,
      t: cnt(q, r => A[r[0]][1], T.length),
      p: cnt(q, r => A[r[0]][6], P.length),
      m: cnt(q, r => r[2] - 1, 12)
    }
  });
  document.querySelectorAll('.pe').forEach(e => e.replaceChildren(...pp.map(p => el('span', {
    style: '--k:' + p.c
  }, `${p.l} (${nf.format(p.n)}${nTxt(p.n)})`))));
  const tre = (id, voci, nomi, campo, titolo) => {
    const mx = Math.max(...pp.flatMap(p => p.n ? p[campo].map(v => v / p.n) : [0]), 1e-9);
    put(id, ...(N ? voci.map(i => el('div', {
      class: 'br',
      'data-tip': `${nomi[i]}\n` + pp.map(p => `${p.l}: ${pc(p[campo][i],p.n)} (${nf.format(p[campo][i])})`)
        .join('\n')
    }, el('span', {}, nomi[i]), el('div', {
      class: 'gb'
    }, ...pp.map(p => el('div', {
      class: 'tr'
    }, el('i', {
      style: `background:${p.c};width:calc((100% - 60px)*${p.n?p[campo][i]/p.n/mx:0})`
    }), el('span', {}, pc(p[campo][i], p.n))))))) : [vuoto()]));
    keep(id + 'T', [titolo, ...pp.map(p => p.l)], voci.map(i => [nomi[i], ...pp.map(p =>
      `${pc(p[campo][i],p.n)} (${nf.format(p[campo][i])})`)]))
  };
  tre('et', vt, T, 't', 'Tipo di visita');
  tre('ep', vp, P, 'p', 'Provincia');
  lines($('em'), MM, pp.map(p => ({
    c: p.c,
    v: p.n ? p.m.map(v => 100 * v / p.n) : null
  })), {
    h: 270,
    aria: 'Quota per mese nei tre periodi',
    ax: v => f(v, v % 1 ? 1 : 0) + '%',
    tip: i => `${MM[i]}\n` + pp.map(p => `${p.l}: ${pc(p.m[i],p.n)} (${nf.format(p.m[i])})`).join('\n')
  });
  keep('emT', ['Mese', ...pp.map(p => p.l)], MM.map((m, i) => [m, ...pp.map(p =>
    `${pc(p.m[i],p.n)} (${nf.format(p.m[i])})`)]));
  const my2 = Math.max(...vt.flatMap(i => ty[i].map((v, j) => cy[j] >= FEW ? v / cy[j] : 0)), .01);
  put('ey', N ? table(['Tipo di visita', ...ys], vt.map(i => [T[i], ...ty[i].map((v, j) => cell(cy[j] ? v / cy[j] : 0,
    my2, `${pc(v,cy[j])}\n${T[i]}, ${ys[j]}\n${nf.format(v)} visite recensite su ${nf.format(cy[j])}`, cy[
    j] ? f(100 * v / cy[j], 0) : '–'))]), 'h') : vuoto(), el('p', {
    class: 'm'
  }, 'Valori in percentuale.'));
}
const go = () => {
  for (const i of ['f0', 'f1', 'fs', 'ft', 'fp', 'fa']) $(i).classList.toggle('on', $(i).value !== '');
  const k = ['f0', 'f1', 'fs', 'ft', 'fp', 'fa'].filter(i => $(i).value !== '').length;
  $('fb').textContent = k ? `Filtri (${k} attivi)` : 'Filtri';
  calc();
  draw();
  if (cur === 'collegamenti') gDraw()
};
const TABS = [...document.querySelectorAll('[role=tab]')],
  ids = TABS.map(b => b.id.slice(2));

function show(id, foc) {
  if (!ids.includes(id)) id = 'sintesi';
  const ch = cur !== id;
  cur = id;
  if (id !== 'collegamenti' && timer) stop();
  TABS.forEach(b => {
    const on = b.id === 't-' + id;
    b.setAttribute('aria-selected', on);
    b.tabIndex = on ? 0 : -1;
    $('p-' + b.id.slice(2)).hidden = !on;
    if (on) {
      const l = b.parentNode;
      l.scrollLeft = b.offsetLeft - l.offsetLeft - (l.clientWidth - b.offsetWidth) / 2;
      if (foc) b.focus()
    }
  });
  const g = id === 'collegamenti';
  for (const i of ['f0', 'f1', 'fs']) $(i).disabled = g;
  $('ff').hidden = id === 'dati';
  $('fb').hidden = id === 'dati';
  if (g) gInit();
  go();
  if (g) gMini();
  document.title = TABS[ids.indexOf(id)].textContent + ' | Friuli-Venezia Giulia: cosa si visita, quando e come cambia';
  if (ch) {
    const y = $('bar').getBoundingClientRect().top + scrollY,
      h = document.querySelector('header').offsetHeight;
    if (scrollY > h) scrollTo(0, h)
  }
}
const nav = (id, foc) => {
  show(id, foc);
  try {
    history.replaceState(null, '', '#' + id)
  } catch {}
};
TABS.forEach((b, i) => {
  b.onclick = () => nav(ids[i]);
  b.onkeydown = e => {
    const n = TABS.length,
      j = {
        ArrowRight: (i + 1) % n,
        ArrowLeft: (i + n - 1) % n,
        Home: 0,
        End: n - 1
      } [e.key];
    if (j != null) {
      e.preventDefault();
      nav(ids[j], true)
    }
  }
});
document.addEventListener('click', e => {
  const a = e.target.closest('a[data-tab]');
  if (a) {
    e.preventDefault();
    nav(a.dataset.tab, true)
  }
});
addEventListener('hashchange', () => {
  const h = location.hash.slice(1);
  if (ids.includes(h)) show(h)
});
$('fb').onclick = () => {
  const o = $('ff').classList.toggle('open');
  $('fb').setAttribute('aria-expanded', o)
};
$('f0').onchange = () => {
  if ($('f1').value && +$('f0').value > +$('f1').value) $('f1').value = $('f0').value;
  go()
};
$('f1').onchange = () => {
  if ($('f1').value && +$('f0').value > +$('f1').value) $('f0').value = $('f1').value;
  go()
};
$('fs').onchange = go;
$('fa').onchange = () => {
  gsel = -1;
  go()
};
$('ft').onchange = $('fp').onchange = () => {
  gsel = -1;
  attOpt();
  go()
};
$('fr').onclick = () => {
  for (const i of ['f0', 'f1', 'fs', 'ft', 'fp', 'fa']) $(i).value = '';
  gsel = -1;
  attOpt();
  go()
};
$('hA').textContent = nf.format(nR.filter(Boolean).length);
{
  const g = new Map();
  A.forEach((a, i) => {
    const k = (a[2] || '(nessuna)') + '|' + a[1];
    if (!g.has(k)) g.set(k, [a[2] || '(nessuna)', a[1],
      [], 0
    ]);
    const x = g.get(k);
    x[2].push(i);
    x[3] += nR[i]
  });
  put('map', table(['Categoria TripAdvisor', 'Tipo assegnato', 'Attrazioni più recensite', 'Recensioni'], [...g.values()].sort((
    a, b) => b[3] - a[3]).map(x => [x[0], T[x[1]], x[2].sort((a, b) => nR[b] - nR[a]).slice(0, 5).map(i => A[i][0]).join(
    '; ') + (x[2].length > 5 ?
    ` e altre ${nf.format(x[2].length-5)}` : ''), nf.format(x[3])
  ]), 't', 3))
}
// mappa dei collegamenti
const G = D.G,
  NG = G.n.length,
  GRP = [
    ['Città e cultura', [0, 1, 7, 10, 11], 'var(--c1)'],
    ['Natura, mare e tempo libero', [2, 3, 4, 6, 8], 'var(--c3)'],
    ['Gusto e shopping', [5, 9], 'var(--c2)'],
    ['Altro', [12], 'var(--mut)']
  ],
  gcol = i => GRP.find(g => g[1].includes(A[G.n[i]][1]))[2],
  gn = i => A[G.n[i]][0],
  sh = (s, n = 25) => s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s;
let gfr = 4 + (2016 - 2012),
  gsel = -1,
  zoom = 1,
  pan = [0, 0],
  timer = null;
const NE = {},
  EE = new Map();
$('gf').append(el('option', {
  value: ''
}, '–'), ...[0, 1, 2, 3].map(i => el('option', {
  value: i
}, G.f[i][0])));
const ULT = G.f.length - 1,
  GCOL = ['var(--c1)', 'var(--c2)', 'var(--c3)', 'var(--c4)'],
  byG = () => $('gc').value === 'g',
  ncol = i => byG() ? (GCOL[G.g[i]] || 'var(--mut)') : gcol(i),
  gname = i => 'Provincia: ' + P[G.g[i]];
const gleg = () => put('gl', ...(byG() ? P.slice(0, 4).map((n, j) => [n, GCOL[j]]) : GRP.map(g => [g[0], g[2]])).map(g =>
  el('span', {
    style: '--k:' + g[1]
  }, g[0])));
gleg();
$('gc').onchange = () => {
  gleg();
  for (let i = 0; i < NG; i++) NE[i][1].setAttribute('fill', ncol(i));
  gDraw();
  gMini()
};

function gGroups() {
  put('gg', ...P.slice(0, 4).map((n, j) => {
    const m = G.g.map((x, i) => x === j ? i : -1).filter(i => i >= 0).sort((a, b) => G.v[b][0] - G.v[a][0]);
    return el('div', {}, el('h4', {
      class: 'lg',
      style: 'margin:0 0 6px'
    }, el('span', {
      style: '--k:' + GCOL[j]
    }, `${n} (${m.length} sulla mappa)`)), el('p', {
      style: 'margin:0'
    }, ...m.slice(0, 8).flatMap((i, k) => [k ? ', ' : '', el('button', {
      type: 'button',
      class: 'lk',
      onclick: () => {
        gsel = i;
        gDraw();
        $('gm').scrollIntoView({
          block: 'center'
        })
      }
    }, gn(i))])))
  }));
  put('gu', table(['Periodo', 'Visitatori con più attrazioni', 'Una sola provincia', 'Due province',
    'Tre o quattro'
  ], G.gu.map((c, k) => {
    const s = c.reduce((a, b) => a + b, 0);
    return [G.f[k][0], nf.format(s), ...c.map(v => pc(v, s))]
  }), 't', 1))
}
const top_ = (fr, k) => {
  const e = G.e.filter(x => x[2][fr] > (k ? 1 : 0)).sort((a, b) => b[2][fr] - a[2][fr]);
  return k ? e.slice(0, k) : e
};

function geo(W, H) {
  const m = W > 500 ? 46 : 20;
  return i => [m + G.p[i][0] * (W - 2 * m), 24 + G.p[i][1] * (H - 48)]
}

function labels(ids, xy, rr, W, H, max) {
  const out = [],
    box = ids.slice(0, 40).filter(i => rr(i) > 4.5).map(i => {
      const [x, y] = xy(i), q = rr(i) * .8;
      return [x - q, y - q, x + q, y + q, i]
    });
  for (const i of ids) {
    if (out.length >= max) break;
    const t = sh(gn(i)),
      w = t.length * 6.3,
      [x, y] = xy(i);
    for (const [lx, ly, an] of [
        [x, y - rr(i) - 5, 'middle'],
        [x, y + rr(i) + 13, 'middle'],
        [x + rr(i) + 5, y + 4, 'start'],
        [x - rr(i) - 5, y + 4, 'end']
      ]) {
      const x0 = an === 'middle' ? lx - w / 2 : an === 'start' ? lx : lx - w,
        b = [x0, ly - 11, x0 + w, ly + 3];
      if (b[0] < 2 || b[2] > W - 2 || b[1] < 2 || b[3] > H - 2 || box.some(c => c[4] !== i && b[0] < c[2] + 3 && b[2] +
          3 > c[0] && b[1] < c[3] && b[3] > c[1])) continue;
      box.push(b);
      out.push([t, lx, ly, an]);
      break
    }
  }
  return out
}

function radius(fr, s = 1) {
  const mx = Math.max(...G.v.map(v => v[fr]));
  return i => s * (3 + 17 * Math.sqrt(G.v[i][fr] / mx))
}
let gw = 0;

function gInit() {
  const W = Math.max($('gm').clientWidth, 280),
    H = W > 600 ? 600 : 440;
  gw = W;
  for (const k in NE) delete NE[k];
  EE.clear();
  const s = sv('svg', {
      viewBox: `0 0 ${W} ${H}`,
      height: H,
      role: 'group',
      'aria-label': 'Mappa dei collegamenti tra attrazioni'
    }),
    z = sv('g', {
      id: 'gz'
    }),
    e = sv('g', {
      id: 'ge'
    }),
    n = sv('g', {}),
    l = sv('g', {
      id: 'gL'
    });
  z.append(e, n, l);
  s.append(z);
  const xy = geo(W, H);
  for (let i = NG - 1; i >= 0; i--) {
    const [x, y] = xy(i), g = sv('g', {
      class: 'nd',
      'data-i': i
    }), h = sv('circle', {
      cx: x,
      cy: y,
      r: 12,
      fill: 'transparent'
    }), c = sv('circle', {
      cx: x,
      cy: y,
      r: 0,
      fill: ncol(i),
      stroke: 'var(--s)',
      'stroke-width': 1.5
    });
    g.append(h, c);
    n.append(g);
    NE[i] = [g, c, h]
  }
  let d = null,
    mv = false;
  s.addEventListener('pointerdown', ev => {
    d = [ev.clientX, ev.clientY, ...pan];
    mv = false
  });
  s.addEventListener('pointermove', ev => {
    if (!d || zoom === 1) return;
    const dx = ev.clientX - d[0],
      dy = ev.clientY - d[1];
    if (Math.abs(dx) + Math.abs(dy) > 4) {
      mv = true;
      pan = [d[2] + dx, d[3] + dy];
      gz(W, H)
    }
  });
  addEventListener('pointerup', () => d = null);
  s.addEventListener('click', ev => {
    if (mv) return;
    const g = ev.target.closest('.nd');
    gsel = g && +g.dataset.i !== gsel ? +g.dataset.i : -1;
    gDraw()
  });
  put('gm', s);
  gz(W, H)
}

function gz(W, H) {
  const a = W * (zoom - 1) / 2,
    b = H * (zoom - 1) / 2;
  pan = [Math.max(-a, Math.min(a, pan[0])), Math.max(-b, Math.min(b, pan[1]))];
  $('gz').setAttribute('transform', `translate(${pan[0]-a},${pan[1]-b}) scale(${zoom})`)
}

function gDraw() {
  const W = $('gm').firstChild.viewBox.baseVal.width,
    H = $('gm').firstChild.viewBox.baseVal.height,
    xy = geo(W, H),
    fr = gfr,
    rr = radius(fr, W > 600 ? 1 : .7),
    k = +$('gk').value,
    fa = $('fa').value;
  let sel = gsel;
  if (sel < 0 && fa !== '') sel = G.n.indexOf(+fa);
  let E = top_(fr, k);
  if (sel >= 0) E = G.e.filter(e => e[2][fr] && (e[0] === sel || e[1] === sel)).sort((a, b) => b[2][fr] - a[2][fr]);
  const mx = Math.max(1, ...G.e.map(e => e[2][fr])),
    on = new Set(E.flatMap(e => [e[0], e[1]]));
  if (sel >= 0) on.add(sel);
  const okT = i => sel >= 0 || okA(G.n[i]);
  const kk = new Set();
  for (const e of E) {
    const id = e[0] + '-' + e[1];
    kk.add(id);
    let q = EE.get(id);
    if (!q) {
      const [a, b] = xy(e[0]), [c, d] = xy(e[1]);
      q = sv('line', {
        class: 'ed',
        x1: a,
        y1: b,
        x2: c,
        y2: d,
        stroke: 'var(--ink2)',
        'stroke-linecap': 'round',
        'stroke-width': 0,
        opacity: 0
      });
      $('ge').append(q);
      EE.set(id, q);
      q.getBoundingClientRect()
    }
    const w = e[2][fr] / mx;
    q.setAttribute('data-tip', `${nf.format(e[2][fr])} visitatori in comune\n${gn(e[0])}\n${gn(e[1])}\n${G.f[fr][0]}`);
    q.style.strokeWidth = .8 + 7 * w;
    q.style.opacity = okT(e[0]) || okT(e[1]) ? .22 + .4 * w : .05;
    q.style.pointerEvents = 'auto'
  }
  for (const [id, q] of EE)
    if (!kk.has(id)) {
      q.style.opacity = 0;
      q.style.strokeWidth = 0;
      q.style.pointerEvents = 'none'
    }
  for (let i = 0; i < NG; i++) {
    const [g, c, h] = NE[i], v = G.v[i][fr], o = !v ? 0 : !okT(i) ? .12 : on.has(i) ? 1 : sel >= 0 ? .12 : .35;
    c.setAttribute('r', v ? rr(i) : 0);
    c.style.r = v ? rr(i) + 'px' : '0px';
    h.setAttribute('r', v ? Math.max(12, rr(i)) : 0);
    c.style.opacity = o;
    c.setAttribute('stroke', i === sel ? 'var(--ink)' : 'var(--s)');
    g.style.pointerEvents = v ? 'auto' : 'none';
    g.setAttribute('data-tip',
      `${gn(i)}\n${T[A[G.n[i]][1]]}\n${gname(i)}\n${nf.format(v)} visitatori, ${nf.format(G.m[i][fr])} anche in altre attrazioni` +
      (G.r[i][fr] ? `\n${G.r[i][fr]}ª per centralità nella rete` : '\nNessun collegamento'))
  }
  const vm = Math.max(...G.v.map(v => v[fr]));
  const cand = [...Array(NG).keys()].filter(i => okT(i) && (on.has(i) || sel < 0 && G.v[i][fr] > .08 * vm)),
    sc = i => (i === sel ? 1e9 : 0) + (sel >= 0 ? (E.find(e => e.includes(i))?.[2][fr] || 0) * 1e3 : 0) + G.v[i][fr];
  cand.sort((a, b) => sc(b) - sc(a));
  $('gL').replaceChildren(...labels(cand, xy, rr, W, H, W > 600 ? 24 : 9).map(([t, x, y, a]) => sv('text', {
    x,
    y,
    'text-anchor': a,
    class: 'nl'
  }, t)));
  const [l, u, m] = G.f[fr];
  $('gt').textContent = l;
  $('gs').textContent =
    `${nf.format(u)} visitatori, di cui ${nf.format(m)} (${pc(m,u)}) hanno recensito almeno due attrazioni.` + (m < FEW ?
      ' Pochi casi: i collegamenti sono solo indicativi.' : '');
  const go2 = i => el('button', {
      type: 'button',
      class: 'lk',
      onclick: () => {
        gsel = i;
        gDraw()
      }
    }, gn(i)),
    R1 = E.slice(0, 10);
  put('gd', el('h3', {}, sel >= 0 ? gn(sel) : 'Collegamenti più forti'), sel >= 0 ? el('p', {
        class: 'm'
      },
      `${nf.format(G.v[sel][fr])} visitatori, ${nf.format(G.m[sel][fr])} anche in altre attrazioni. ${gname(sel)}. `,
      el('button', {
        type: 'button',
        class: 'lk',
        onclick: () => {
          gsel = -1;
          if ($('fa').value !== '') {
            $('fa').value = '';
            go()
          } else gDraw()
        }
      }, 'Mostra tutta la rete')) : '',
    R1.length ? el('div', {
      class: 'tw'
    }, el('table', {
      class: 't'
    }, el('thead', {}, el('tr', {}, el('th', {
      class: 'l',
      scope: 'col'
    }, sel >= 0 ? 'Collegata a' : 'Attrazioni'), el('th', {
      scope: 'col'
    }, 'In comune'))), el('tbody', {}, ...R1.map(e => el('tr', {}, el('td', {
      class: 'l'
    }, ...(sel >= 0 ? [go2(e[0] === sel ? e[1] : e[0])] : [go2(e[0]), ' e ', go2(e[1])])), el('td', {}, nf
      .format(e[2][fr]))))))) : el('p', {
      class: 'vz'
    }, 'Nessun collegamento in questo periodo.'));
  if (fr > 3) {
    $('gy').value = 2012 + fr - 4;
    $('gf').value = ''
  } else $('gf').value = fr;
  $('gy').setAttribute('aria-valuetext', G.f[fr][0])
}

function gMini() {
  gGroups();
  $('g3').replaceChildren();
  for (const fr of [1, 2, 3]) {
    const h = el('div'),
      [l, u, m] = G.f[fr];
    $('g3').append(el('div', {}, el('h4', {}, l), el('p', {
      class: 'm'
    }, `${nf.format(m)} visitatori con almeno due attrazioni`), h));
    const W = Math.max(h.clientWidth, 220),
      H = 300,
      xy = geo(W, H),
      rr = radius(fr, .6),
      E = top_(fr, 60),
      mx = Math.max(1, ...E.map(e => e[2][fr])),
      on = new Set(E.flatMap(e => [e[0], e[1]])),
      s = sv('svg', {
        viewBox: `0 0 ${W} ${H}`,
        height: H,
        role: 'img',
        'aria-label': 'Rete ' + l
      });
    for (const e of E) {
      const [a, b] = xy(e[0]), [c, d] = xy(e[1]), w = e[2][fr] / mx;
      s.append(sv('line', {
        x1: a,
        y1: b,
        x2: c,
        y2: d,
        stroke: 'var(--ink2)',
        'stroke-width': .6 + 4.5 * w,
        opacity: .22 + .4 * w,
        'data-tip': `${nf.format(e[2][fr])} visitatori in comune\n${gn(e[0])}\n${gn(e[1])}`
      }))
    }
    const id = [...Array(NG).keys()].filter(i => G.v[i][fr]).sort((a, b) => G.v[b][fr] - G.v[a][fr]);
    for (const i of [...id].reverse()) {
      const [x, y] = xy(i);
      s.append(sv('circle', {
        cx: x,
        cy: y,
        r: rr(i),
        fill: ncol(i),
        stroke: 'var(--s)',
        'stroke-width': 1,
        opacity: on.has(i) ? 1 : .3,
        'data-tip': `${gn(i)}\n${nf.format(G.v[i][fr])} visitatori, ${nf.format(G.m[i][fr])} anche in altre attrazioni`
      }))
    }
    for (const [t, x, y, a] of labels(id, xy, rr, W, H, 6)) s.append(sv('text', {
      x,
      y,
      'text-anchor': a,
      class: 'nl'
    }, t));
    h.append(s)
  }
  const ys = G.f.slice(4),
    q = ys.map(f => 100 * f[2] / f[1]);
  columns('gq', ys.map(f => f[0]), q, {
    aria: 'Quota di visitatori con almeno due attrazioni',
    ax: v => f(v, 0) + '%',
    lb: v => f(v, 0) + '%',
    sh: 2,
    tip: i => `${f(q[i])}% dei visitatori\n${ys[i][0]}\n${nf.format(ys[i][2])} su ${nf.format(ys[i][1])}`
  });
  keep('gqT', ['Anno', 'Visitatori', 'Con almeno due attrazioni', 'Quota'], ys.map((y, i) => [y[0], nf.format(y[1]), nf
    .format(y[2]), f(q[i]) + '%'
  ]));
  const H = [...Array(NG).keys()].sort((a, b) => G.m[b][0] - G.m[a][0]).slice(0, 14),
    mx = Math.max(...H.flatMap(i => ys.map((y, j) => G.m[i][j + 4] / y[2])));
  put('gh', table(['Attrazione', ...ys.map(y => y[0] + (y[2] < FEW ? '*' : ''))], H.map(i => [gn(i), ...ys.map((y, j) =>
    cell(G.m[i][j + 4] / y[2], mx,
      `${pc(G.m[i][j+4],y[2])}\n${gn(i)}, ${y[0]}\n${nf.format(G.m[i][j+4])} visitatori su ${nf.format(y[2])}`,
      f(100 * G.m[i][j + 4] / y[2], 0)))]), 'h'), el('p', {
    class: 'm'
  }, 'Valori in percentuale. * meno di 30 visitatori con più attrazioni: valori solo indicativi.'))
}
const stop = () => {
  clearInterval(timer);
  timer = null;
  $('gp').textContent = 'Avvia animazione'
};
$('gp').onclick = () => {
  if (timer) return stop();
  $('gp').textContent = 'Ferma animazione';
  gfr = gfr > 3 && gfr < ULT ? gfr : 4;
  gDraw();
  timer = setInterval(() => {
    if (gfr >= ULT) return stop();
    gfr++;
    gDraw();
    if (gfr >= ULT) stop()
  }, 1800)
};
$('gy').oninput = () => {
  stop();
  gfr = 4 + +$('gy').value - 2012;
  gDraw()
};
$('gf').onchange = () => {
  stop();
  gfr = $('gf').value === '' ? 4 + +$('gy').value - 2012 : +$('gf').value;
  gDraw()
};
$('gk').onchange = gDraw;
const zo = k => {
  zoom = Math.max(1, Math.min(4, zoom * k));
  const b = $('gm').firstChild.viewBox.baseVal;
  gz(b.width, b.height)
};
$('gi').onclick = () => zo(1.4);
$('go').onclick = () => zo(1 / 1.4);
attOpt();
show(location.hash.slice(1));
const sp = () => document.documentElement.style.setProperty('--sp', ($('bar').offsetHeight + 8) + 'px');
sp();
let rz, ww = innerWidth;
addEventListener('resize', () => {
  if (innerWidth === ww) return;
  ww = innerWidth;
  clearTimeout(rz);
  rz = setTimeout(() => {
    sp();
    show(cur)
  }, 150)
});
