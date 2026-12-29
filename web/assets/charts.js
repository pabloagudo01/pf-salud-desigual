/* ==========================================================================
   Práctica final · La salud desigual de la población española
   Gráficos D3 v7 y lógica de interacción. Sin dependencias externas.
   Los datos llegan en window.STORY_DATA (web/data/story_data.js), generado
   por src/build_data.py desde los microdatos del INE.
   ========================================================================== */
(function () {
  'use strict';

  const S = window.STORY_DATA;
  if (!S) { console.error('story_data.js no se ha cargado'); return; }
  const IND = S.indicators;
  const WAVES = ['2023', '2025'];
  const CL = ['I', 'II', 'III', 'IV', 'V', 'VI'];
  const AGES = S.labels.age;
  const C = {
    paper: '#f6f2ea', paper2: '#efe9de', paper3: '#fbf8f2', ink: '#1b1a17',
    muted: '#6f675c', mutedStrong: '#57514a', line: '#d8d0c2', lineStrong: '#b9ae9c',
    accent: '#b4472f', accentDark: '#8e3522', teal: '#24655f', gold: '#a6772a',
    neutral: '#efe7da'
  };

  const state = {
    wave: '2025',
    hmMetric: 'bad_health', hmSex: 'women',
    mapMetric: 'good_health', selectedCcaa: '12',
    scatterMetric: 'good_health',
    barrierDim: 'income',
    evoMetric: 'good_health'
  };

  /* ---------------------------------------------------------------------
     Utilidades
     --------------------------------------------------------------------- */
  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  const fmt = (v, dec = 1) => (v == null || Number.isNaN(v)) ? '—'
    : Number(v).toLocaleString('es-ES', { minimumFractionDigits: dec, maximumFractionDigits: dec });
  const pct = (v, dec = 1) => v == null ? '—' : fmt(v, dec) + '\u00a0%';
  const sign = (v, dec = 1) => (v > 0 ? '+' : v < 0 ? '−' : '') + fmt(Math.abs(v), dec);
  const pp = (v, dec = 1) => sign(v, dec) + '\u00a0pp';
  const entero = v => v == null ? '—' : Math.round(Number(v)).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  const CLASS_GROUPS = { 'I-II': 'Clases I–II', 'III-IV': 'Clases III–IV', 'V-VI': 'Clases V–VI' };
  const millones = v => fmt(v / 1e6, 1) + ' millones';
  const unitOf = k => (IND[k] && IND[k].unit === 'mean') ? ' ptos' : '\u00a0pp';
  // +1 si «más es mejor»; −1 si «menos es mejor»; 0 si no tiene dirección clara
  const DIR = k => (IND[k] && IND[k].direction === 'down') ? -1 : (IND[k] && IND[k].direction === 'up') ? 1 : 0;
  // Cambio positivo = empeora (para ordenar la evolución); los neutros se ordenan por magnitud
  const worseDelta = (k, d) => DIR(k) === -1 ? d : DIR(k) === 1 ? -d : 0; // solo para indicadores con dirección
  const deltaColor = (k, d) => (DIR(k) === 0 || Math.abs(d) < 0.05 ? C.muted : (d * DIR(k) > 0 ? C.teal : C.accent));
  const shortLabel = k => ({
    good_health: 'Buena salud', bad_health: 'Mala salud', chronic: 'Enfermedad crónica',
    limited: 'Limitación (≥ 6 meses)', depression: 'Cuadro depresivo', dep_major: 'Depresión mayor',
    wellbeing: 'Bienestar (0–100)', obesity: 'Obesidad (18+)', daily_smoker: 'Fuma a diario',
    inactive: 'Sedentarismo', binge: 'Alcohol intensivo', caregiver: 'Persona cuidadora',
    care20: 'Cuidado ≥ 20 h', antidep: 'Antidepresivos', waiting: 'Lista de espera',
    transport: 'Transporte', cost_med: 'Coste · médica', cost_dent: 'Coste · dental',
    cost_meds: 'Coste · medicinas', unmet_mh: 'Atención de salud mental no recibida',
    mh_need: 'Necesitó atención de salud mental'
  }[k] || (IND[k] ? IND[k].short : k));
  const sexLabel = { all: 'Todos', men: 'Hombres', women: 'Mujeres' };
  const ageLabel = a => a === '75+' ? '75 y más' : a.replace('-', '–');
  const INCOME_TICKS = ['<1.100 €', '1.100–1.649', '1.650–2.299', '2.300–3.799', '≥3.800 €'];
  const HAB_LABEL = { metro: 'Grandes ciudades y capitales', medio: 'Ciudades medianas', pequeno: 'Municipios pequeños', rural: 'Municipios rurales' };
  const HAB_TICK = { metro: ['Grandes ciudades', 'y capitales'], medio: ['Ciudades', 'medianas'], pequeno: ['Municipios', 'pequeños'], rural: ['Municipios', 'rurales'] };
  const HAB_ORDER = ['metro', 'medio', 'pequeno', 'rural'];
  const nat = (wave, key) => S.national[wave].all[key];

  function tipify(sel, htmlFn) {
    sel.on('mouseenter mousemove', (event, d) => showTip(event, htmlFn(d, event)))
      .on('mouseleave', hideTip)
      .on('focus', (event, d) => showTip(event, htmlFn(d, event)))
      .on('blur', hideTip);
  }

  const tip = $('#tooltip');
  function showTip(event, html) {
    tip.innerHTML = html;
    tip.classList.add('is-visible');
    let x, y;
    if (event && event.clientX != null && event.type !== 'focus' && event.type !== 'focusin') {
      x = event.clientX; y = event.clientY;
    } else {
      const r = event.target.getBoundingClientRect();
      x = r.left + r.width / 2; y = r.top + r.height / 2;
    }
    const tr = tip.getBoundingClientRect();
    let left = x + 14, top = y + 16;
    if (left + tr.width > window.innerWidth - 8) left = x - tr.width - 14;
    if (top + tr.height > window.innerHeight - 8) top = y - tr.height - 12;
    tip.style.left = Math.max(8, left) + 'px';
    tip.style.top = Math.max(8, top) + 'px';
  }
  function hideTip() { tip.classList.remove('is-visible'); }

  const tipTitle = t => '<span class="t-title">' + t + '</span>';
  const tipRow = (a, b) => '<span class="t-row"><span>' + a + '</span><span>' + b + '</span></span>';

  /* ---------------------------------------------------------------------
     Cabecera, progreso y cifras destacadas
     --------------------------------------------------------------------- */
  function renderKPIs() {
    const w = state.wave, n = S.national[w].all;
    $$('[data-kpi]').forEach(node => { node.textContent = pct(n[node.dataset.kpi]); });
    $$('[data-kpi-sub]').forEach(node => {
      const k = node.dataset.kpiSub, other = w === '2025' ? '2023' : '2025';
      node.textContent = 'en ' + other + ': ' + pct(nat(other, k));
    });
    const cr = S.care[w];
    const tot = cr.find(r => r.sex === 'all' && r.class === 'all');
    const wo = cr.find(r => r.sex === 'women' && r.class === 'all');
    const me = cr.find(r => r.sex === 'men' && r.class === 'all');
    const shareWomen = 100 * wo.caregivers_pop / (wo.caregivers_pop + me.caregivers_pop);
    const strip = {
      depression: { v: pct(n.depression), s: 'Mujeres ' + pct(S.national[w].women.depression) + ' · hombres ' + pct(S.national[w].men.depression) },
      care_share: { v: pct(shareWomen), s: millones(tot.caregivers_pop) + ' de personas cuidan al menos una vez por semana' },
      care20: { v: pct(n.care20), s: 'Mujeres ' + pct(S.national[w].women.care20) + ' · hombres ' + pct(S.national[w].men.care20) }
    };
    $$('[data-strip]').forEach(node => { const d = strip[node.dataset.strip]; if (d) node.textContent = d.v; });
    $$('[data-strip-sub]').forEach(node => { const d = strip[node.dataset.stripSub]; if (d) node.textContent = d.s; });
  }

  /* ---------------------------------------------------------------------
     Ficha de la muestra
     --------------------------------------------------------------------- */
  function renderSample() {
    const wrap = $('#tbl-sample'); if (!wrap) return;
    const rows = S.sample.map(r => '<tr><td>' + r.wave + '</td><td class="text">' + r.title + '</td><td>' + entero(r.records) +
      '</td><td>' + entero(r.units) + '</td><td>' + entero(r.variables) + '</td><td>' + entero(r.weighted_population) +
      '</td><td class="text"><code>' + r.weight_variable + '</code></td></tr>').join('');
    wrap.innerHTML = '<table class="data-table"><caption>Registros, unidades y población representada por ola. La población del módulo de hogar son hogares; la de adultos y menores, personas.</caption>' +
      '<thead><tr><th>Ola</th><th class="text">Módulo</th><th>Registros</th><th>Unidades</th><th>Variables</th><th>Población representada</th><th class="text">Factor</th></tr></thead><tbody>' + rows + '</tbody></table>';
  }

  /* ---------------------------------------------------------------------
     Conciliación con el INE (sección 09)
     --------------------------------------------------------------------- */
  function renderReconciliation() {
    const wrap = $('#tbl-rec'); if (!wrap) return;
    const w = state.wave;
    const rows = S.reconciliation.filter(r => String(r.wave) === w);
    const compared = rows.filter(r => r.ine != null);
    const maxAbs = Math.max.apply(null, compared.map(r => Math.abs(r.microdatos - r.ine)));
    const body = rows.map(r => {
      const d = r.ine == null ? null : r.microdatos - r.ine;
      const dTxt = d == null ? '—' : sign(d, 2);
      return '<tr><td class="text">' + r.metric + '</td><td>' + fmt(r.microdatos, 2) + '</td><td>' +
        (r.ine == null ? '—' : fmt(r.ine, 2)) + '</td><td>' + dTxt + '</td><td class="text">' + r.nota + '</td></tr>';
    }).join('');
    wrap.innerHTML = '<table class="data-table"><caption>Conciliación con el INE · ola ' + w + '. Porcentajes: microdatos del proyecto (dos decimales) y cifra oficial. La diferencia es microdatos − INE en puntos porcentuales y no supera ' +
      fmt(maxAbs, 2) + ' (redondeo). Las filas sin cifra INE son indicadores propios o usan otra base.</caption>' +
      '<thead><tr><th class="text">Indicador</th><th>Microdatos</th><th>INE</th><th>Diferencia (pp)</th><th class="text">Nota</th></tr></thead><tbody>' + body + '</tbody></table>';
  }

  /* ---------------------------------------------------------------------
     02 · Mapa de calor: clase × edad (H1)
     --------------------------------------------------------------------- */
  function heatData() {
    const m = new Map();
    if (state.hmSex === 'all') {
      S.byAgeClass[state.wave].forEach(r => m.set(r.class + '|' + r.age, { n: r.n, v: r.values[state.hmMetric] }));
    } else {
      S.byAgeSexClass[state.wave].filter(r => r.sex === state.hmSex)
        .forEach(r => m.set(r.class + '|' + r.age, { n: r.n, v: r.values[state.hmMetric] }));
    }
    return m;
  }

  function renderHeatmap() {
    const wrap = $('#chart-heatmap'); if (!wrap) return;
    const metric = state.hmMetric, sex = state.hmSex, w = state.wave;
    const data = heatData();
    const metricTitle = {
      bad_health: 'Mala o muy mala salud', limited: 'Limitación por un problema de salud (≥ 6 meses)',
      depression: 'Cuadro depresivo activo'
    }[metric];
    const cap = metricTitle + ', edad y clase social · ' + sexLabel[sex] + ' · ' + w;
    $('#hm-caption').textContent = cap;
    wrap.setAttribute('aria-label', 'Mapa de calor: ' + cap);
    wrap.setAttribute('role', 'group');

    const vals = Array.from(data.values()).map(d => d.v).filter(v => v != null);
    const maxVal = Math.max(5, Math.ceil(Math.max.apply(null, vals) / 5) * 5);
    const color = d3.scaleLinear().domain([0, 0.5, 1]).range(['#f7f1e7', '#e3a18d', '#9f3a24']).clamp(true);

    const W = 720, H = 372, mL = 66, mT = 42, gap = 4;
    const cw = (W - mL - gap) / AGES.length, ch = 46;
    wrap.innerHTML = '';
    const svg = d3.select(wrap).append('svg')
      .attr('viewBox', '0 0 ' + W + ' ' + H)
      .attr('preserveAspectRatio', 'xMidYMid meet')
      .attr('aria-hidden', 'true');

    // Cabeceras de columna
    AGES.forEach((age, i) => {
      svg.append('text').attr('x', mL + i * cw + cw / 2).attr('y', 22).attr('text-anchor', 'middle')
        .attr('class', 'row-label').attr('fill', C.mutedStrong).text(ageLabel(age));
    });
    svg.append('text').attr('x', mL).attr('y', 22).attr('class', 'group-label').text('Edad');

    CL.forEach((cl, r) => {
      const y = mT + r * (ch + gap);
      svg.append('text').attr('x', mL - 12).attr('y', y + ch / 2 + 4).attr('text-anchor', 'end')
        .attr('class', 'row-label row-label--strong').text('Clase ' + cl);
      AGES.forEach((age, c) => {
        const cell = data.get(cl + '|' + age) || { v: null, n: 0 };
        const t = cell.v == null ? 0 : Math.min(1, cell.v / maxVal);
        const x = mL + c * cw;
        const rare = cell.n > 0 && cell.n < 100;
        const g = svg.append('g').attr('class', 'hm-cell').attr('tabindex', 0).attr('role', 'img');
        const txt = (cell.v == null ? '—' : fmt(cell.v, 1)) + (rare ? '*' : '') + (metric === 'wellbeing' ? '' : '\u00a0%');
        g.append('rect').attr('x', x).attr('y', y).attr('width', cw).attr('height', ch).attr('rx', 4)
          .attr('fill', cell.v == null ? '#f1ece2' : color(t));
        g.append('text').attr('x', x + cw / 2).attr('y', y + ch / 2 + 4.5).attr('text-anchor', 'middle')
          .attr('class', 'cell-label').attr('font-size', 14)
          .attr('fill', t > 0.6 ? C.paper : C.ink).text(txt);
        const aria = 'Clase ' + cl + ', ' + ageLabel(age) + ': ' + (cell.v == null ? 'sin datos' : pct(cell.v)) +
          '. ' + entero(cell.n) + ' casos' + (rare ? '. Muestra pequeña, menos de 100 casos: interpretar con cautela' : '') + '.';
        g.attr('aria-label', aria);
        g.on('mouseenter mousemove focus', ev => {
          showTip(ev, tipTitle(sexLabel[sex] + ' · ' + ageLabel(age)) +
            tipRow('Clase ' + cl + ' (' + S.labels.classLong[cl].split('· ')[1] + ')', pct(cell.v)) +
            tipRow('Casos en la muestra', entero(cell.n)) +
            (rare ? '<span class="t-row" style="color:#e9b4a4">Muestra pequeña (&lt; 100): cautela</span>' : ''));
        }).on('mouseleave blur', hideTip);
      });
    });

    $('#hm-scale').innerHTML =
      '<span>0 %</span><span class="scale-legend__bar" style="background:linear-gradient(90deg,#f7f1e7,#e3a18d,#9f3a24)"></span>' +
      '<span>' + fmt(maxVal, 0) + ' %</span><span>· <em>*</em> menos de 100 casos</span>';

    // Tabla
    const th = AGES.map(a => '<th>' + ageLabel(a) + '</th>').join('');
    const tr = CL.map(cl => '<tr><td>Clase ' + cl + '</td>' + AGES.map(age => {
      const cell = data.get(cl + '|' + age) || { v: null, n: 0 };
      return '<td>' + (cell.v == null ? '—' : pct(cell.v)) + (cell.n > 0 && cell.n < 100 ? '*' : '') + ' <span class="sub">(' + entero(cell.n) + ')</span></td>';
    }).join('') + '</tr>').join('');
    $('#tbl-heatmap').innerHTML = '<table class="data-table"><caption>' + cap + '. Entre paréntesis, casos en la muestra; * menos de 100.</caption>' +
      '<thead><tr><th>Clase</th>' + th + '</tr></thead><tbody>' + tr + '</tbody></table>';
  }

  /* ---------------------------------------------------------------------
     03 · Salud mental y cuidados: mancuernas mujer–hombre por clase (H2)
     --------------------------------------------------------------------- */
  function dumbbell(wrap, opts) {
    // opts: { rows: [{cls, women, men, nW, nM, subW, subM}], max, aria }
    const W = 500, H = 318, mL = 86, mR = 34, mT = 16, mB = 34;
    const rowH = (H - mT - mB) / CL.length;
    const maxV = Math.max.apply(null, opts.rows.flatMap(r => [r.women, r.men]));
    const x = d3.scaleLinear().domain([0, maxV * 1.16]).nice().range([mL, W - mR]);
    wrap.innerHTML = '';
    const svg = d3.select(wrap).append('svg')
      .attr('viewBox', '0 0 ' + W + ' ' + H).attr('preserveAspectRatio', 'xMidYMid meet')
      .attr('aria-hidden', 'true');

    const ticks = x.ticks(4);
    svg.append('g').selectAll('line').data(ticks).join('line')
      .attr('x1', d => x(d)).attr('x2', d => x(d)).attr('y1', mT - 4).attr('y2', H - mB)
      .attr('stroke', C.line).attr('stroke-dasharray', d => d === 0 ? null : '2 4');
    svg.append('g').selectAll('text').data(ticks).join('text')
      .attr('x', d => x(d)).attr('y', H - mB + 18).attr('text-anchor', 'middle')
      .attr('font-size', 10.5).attr('fill', C.muted).text(d => fmt(d, 0) + '\u00a0%');

    opts.rows.forEach((r, i) => {
      const y = mT + rowH * i + rowH / 2;
      svg.append('text').attr('x', mL - 12).attr('y', y + 4).attr('text-anchor', 'end')
        .attr('class', 'row-label row-label--strong').text('Clase ' + r.cls);
      // Si las dos posiciones están muy cerca, los puntos se separan en vertical
      const close = Math.abs(x(r.women) - x(r.men)) < 16;
      const wy = close ? y - 4 : y, my = close ? y + 4 : y;
      svg.append('line').attr('x1', x(r.men)).attr('x2', x(r.women)).attr('y1', my).attr('y2', wy)
        .attr('stroke', C.lineStrong).attr('stroke-width', 2);
      svg.append('line').attr('x1', x(r.men)).attr('x2', x(r.women)).attr('y1', my).attr('y2', wy)
        .attr('stroke', r.women >= r.men ? C.accent : C.teal).attr('stroke-width', 2.6).attr('stroke-opacity', .55);
      // Mujeres (arriba, terracota) · Hombres (abajo, verde azulado)
      svg.append('circle').attr('cx', x(r.women)).attr('cy', wy).attr('r', 5.2).attr('fill', C.accent).attr('stroke', C.paper3).attr('stroke-width', 1.5);
      svg.append('circle').attr('cx', x(r.men)).attr('cy', my).attr('r', 5.2).attr('fill', C.teal).attr('stroke', C.paper3).attr('stroke-width', 1.5);
      svg.append('text').attr('x', x(r.women)).attr('y', wy - 9).attr('text-anchor', 'middle')
        .attr('class', 'value').attr('font-size', 11.5).attr('fill', C.accentDark).text(fmt(r.women));
      svg.append('text').attr('x', x(r.men)).attr('y', my + 18).attr('text-anchor', 'middle')
        .attr('class', 'value').attr('font-size', 11.5).attr('fill', C.teal).text(fmt(r.men));

      const g = svg.append('g').attr('tabindex', 0).attr('role', 'img')
        .attr('aria-label', 'Clase ' + r.cls + ': mujeres ' + pct(r.women) + ', hombres ' + pct(r.men) + '; diferencia ' + pp(Math.abs(r.women - r.men)) + '.');
      g.append('rect').attr('x', 0).attr('y', y - rowH / 2).attr('width', W).attr('height', rowH).attr('fill', 'transparent');
      g.on('mouseenter mousemove focus', ev => {
        showTip(ev, tipTitle('Clase ' + r.cls + ' · ' + opts.title) +
          tipRow('Mujeres', pct(r.women) + (r.subW ? ' <span style="color:#bdb5a8">(' + r.subW + ')</span>' : '')) +
          tipRow('Hombres', pct(r.men) + (r.subM ? ' <span style="color:#bdb5a8">(' + r.subM + ')</span>' : '')) +
          tipRow('Diferencia (M − H)', pp(r.women - r.men)));
      }).on('mouseleave blur', hideTip);
    });
  }

  function renderMH() {
    const wrap = $('#chart-mh-class'); if (!wrap) return;
    const w = state.wave;
    const rows = CL.map(cl => {
      const wr = S.byClassSex[w].find(r => r.sex === 'women' && r.class === cl);
      const mr = S.byClassSex[w].find(r => r.sex === 'men' && r.class === cl);
      return {
        cls: cl, women: wr.values.depression, men: mr.values.depression,
        nW: wr.n, nM: mr.n, nWomen: entero(wr.n) + ' casos', nMen: entero(mr.n) + ' casos'
      };
    });
    dumbbell(wrap, { rows, title: 'Cuadro depresivo activo · ' + w });
    wrap.setAttribute('aria-label', 'Cuadro depresivo activo por clase social y sexo, ' + w + ': mujeres y hombres');

    $('#tbl-mh').innerHTML = '<table class="data-table"><caption>Cuadro depresivo activo (%) por clase social y sexo · ' + w + '</caption>' +
      '<thead><tr><th>Clase</th><th>Mujeres</th><th>Hombres</th><th>Diferencia</th><th>n mujeres</th><th>n hombres</th></tr></thead><tbody>' +
      rows.map(r => '<tr><td>Clase ' + r.cls + '</td><td>' + pct(r.women) + '</td><td>' + pct(r.men) + '</td><td>' + pp(r.women - r.men) + '</td><td>' + r.nW + '</td><td>' + r.nM + '</td></tr>').join('') +
      '</tbody></table>';
  }

  function renderCare() {
    const wrap = $('#chart-care'); if (!wrap) return;
    const w = state.wave;
    const rows = CL.map(cl => {
      const wr = S.care[w].find(r => r.sex === 'women' && r.class === cl);
      const mr = S.care[w].find(r => r.sex === 'men' && r.class === cl);
      return {
        cls: cl, women: wr.care20_pct, men: mr.care20_pct, nW: wr.n_care20, nM: mr.n_care20,
        subW: entero(wr.n_care20), subM: entero(mr.n_care20)
      };
    });
    dumbbell(wrap, { rows, title: '20 o más horas de cuidado · ' + w });
    wrap.setAttribute('aria-label', 'Porcentaje de personas cuidadoras que dedican 20 o más horas semanales por clase social y sexo, ' + w);

    $('#tbl-care').innerHTML = '<table class="data-table"><caption>Cuidado ≥ 20 h semanales entre quienes cuidan (%) · ' + w + '</caption>' +
      '<thead><tr><th>Clase</th><th>Mujeres</th><th>Hombres</th><th>Diferencia</th><th>n mujeres</th><th>n hombres</th></tr></thead><tbody>' +
      rows.map(r => '<tr><td>Clase ' + r.cls + '</td><td>' + pct(r.women) + '</td><td>' + pct(r.men) + '</td><td>' + pp(r.women - r.men) + '</td><td>' + r.nW + '</td><td>' + r.nM + '</td></tr>').join('') +
      '</tbody></table>';
  }

  /* ---------------------------------------------------------------------
     04 · Factores de riesgo por renta (H3)
     --------------------------------------------------------------------- */
  const RISK_METRICS = [
    ['obesity', 'obesity', 'Obesidad'], ['inactive', 'inactive', 'Sedentarismo'],
    ['daily_smoker', 'smoker', 'Tabaquismo diario'], ['binge', 'binge', 'Alcohol intensivo']
  ];

  function renderRisk() {
    const w = state.wave;
    const rows = S.byIncome[w].slice().sort((a, b) => a.key.localeCompare(b.key));
    RISK_METRICS.forEach(([key, id, label]) => {
      const wrap = $('#chart-risk-' + id); if (!wrap) return;
      const vals = rows.map(r => r.values[key]);
      const natV = nat(w, key);
      const maxV = Math.max(d3.max(vals), natV);
      const W = 430, H = 168, mL = 30, mR = 10, mT = 24, mB = 36;
      const xBand = d3.scaleBand().domain(rows.map(r => r.key)).range([mL, W - mR]).padding(0.34);
      const y = d3.scaleLinear().domain([0, maxV * 1.22]).nice().range([H - mB, mT]);
      wrap.innerHTML = '';
      wrap.setAttribute('aria-label', label + ' según ingresos mensuales del hogar, ' + w);
      const svg = d3.select(wrap).append('svg').attr('viewBox', '0 0 ' + W + ' ' + H)
        .attr('preserveAspectRatio', 'xMidYMid meet').attr('aria-hidden', 'true');

      // Rejilla y eje y
      const yt = y.ticks(3);
      svg.append('g').selectAll('line').data(yt).join('line')
        .attr('x1', mL).attr('x2', W - mR).attr('y1', d => y(d)).attr('y2', d => y(d))
        .attr('stroke', C.line).attr('stroke-dasharray', d => d === 0 ? null : '2 4');
      svg.append('g').selectAll('text').data(yt).join('text')
        .attr('x', mL - 6).attr('y', d => y(d) + 3).attr('text-anchor', 'end')
        .attr('font-size', 9.5).attr('fill', C.muted).text(d => fmt(d, 0));

      // Barras
      const bars = svg.append('g').selectAll('g').data(rows).join('g');
      bars.append('rect').attr('x', d => xBand(d.key)).attr('y', d => y(d.values[key]))
        .attr('width', xBand.bandwidth()).attr('height', d => Math.max(0, y(0) - y(d.values[key])))
        .attr('rx', 2).attr('fill', C.accent).attr('fill-opacity', key === 'binge' ? .9 : .82);
      bars.append('text').attr('x', d => xBand(d.key) + xBand.bandwidth() / 2).attr('y', d => y(d.values[key]) - 5)
        .attr('text-anchor', 'middle').attr('class', 'value').attr('font-size', 11).text(d => fmt(d.values[key]));

      // Media nacional: línea discontinua + leyenda en la esquina superior derecha
      svg.append('line').attr('x1', mL).attr('x2', W - mR).attr('y1', y(natV)).attr('y2', y(natV))
        .attr('stroke', C.ink).attr('stroke-width', 1.1).attr('stroke-dasharray', '5 3').attr('stroke-opacity', .7);
      svg.append('line').attr('x1', W - 136).attr('x2', W - 114).attr('y1', mT - 15).attr('y2', mT - 15)
        .attr('stroke', C.ink).attr('stroke-width', 1.1).attr('stroke-dasharray', '5 3').attr('stroke-opacity', .7);
      svg.append('text').attr('x', W - 110).attr('y', mT - 11.5).attr('text-anchor', 'start')
        .attr('font-size', 10).attr('fill', C.muted).text('media ' + fmt(natV) + ' %');

      // Etiquetas del eje x
      rows.forEach((d, i) => {
        svg.append('text').attr('x', xBand(d.key) + xBand.bandwidth() / 2).attr('y', H - mB + 15)
          .attr('text-anchor', 'middle').attr('font-size', 9.8).attr('fill', C.muted).text(INCOME_TICKS[i]);
      });

      // Tooltip (sin foco: la tabla de datos es la alternativa accesible)
      bars.on('mouseenter mousemove', (ev, d) => {
        showTip(ev, tipTitle(label + ' · ' + d.label) + tipRow('Valor', pct(d.values[key])) +
          tipRow('Media nacional', pct(natV)) + tipRow('Casos en la muestra', entero(d.n)));
      }).on('mouseleave', hideTip);
    });

    // Tabla
    const tr = rows.map(r => '<tr><td>' + r.label + '</td>' + RISK_METRICS.map(([k]) => '<td>' + pct(r.values[k]) + '</td>').join('') +
      '<td>' + entero(r.n) + '</td></tr>').join('');
    $('#tbl-risk').innerHTML = '<table class="data-table"><caption>Factores de riesgo (%) por ingresos mensuales del hogar · ' + w + '</caption>' +
      '<thead><tr><th>Tramo de ingresos</th><th>Obesidad (18+)</th><th>Sedentarismo</th><th>Fuma a diario</th><th>Alcohol intensivo</th><th>n</th></tr></thead><tbody>' + tr + '</tbody></table>';
  }

  /* ---------------------------------------------------------------------
     05 · Territorio: mapa de fichas y dispersión con la renta (H4)
     --------------------------------------------------------------------- */
  function mapScale() {
    const w = state.wave, metric = state.mapMetric;
    const rows = S.byCcaa[w];
    const nv = nat(w, metric);
    const diffs = rows.map(r => Math.abs(r.values[metric] - nv));
    const maxAbs = Math.max(1, Math.ceil(d3.max(diffs) * 2) / 2);
    return { rows, nv, maxAbs, color: d3.scaleLinear().domain([-1, 0, 1]).range([C.accent, C.neutral, C.teal]).clamp(true) };
  }

  function ccaaCaveat(metric) {
    if (metric === 'depression' && state.wave === '2023') return S.territorialCaveats.depression['2023'];
    return '';
  }

  function setSelectedCcaa(code, refocus) {
    state.selectedCcaa = code;
    updateMapSelection();
    updateDetail();
    renderScatter();
    if (refocus) {
      const b = $('.tile[data-code="' + code + '"]');
      if (b) b.focus();
    }
  }

  function updateMapSelection() {
    $$('#map-grid .tile').forEach(b => {
      const on = b.dataset.code === state.selectedCcaa;
      b.classList.toggle('is-selected', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.setAttribute('tabindex', on ? '0' : '-1');
    });
  }

  function renderMap() {
    const grid = $('#map-grid'); if (!grid) return;
    const w = state.wave, metric = state.mapMetric;
    const { rows, nv, maxAbs, color } = mapScale();
    const dir = DIR(metric);
    grid.innerHTML = '';
    rows.forEach(r => {
      const v = r.values[metric];
      const diff = v - nv;                  // diferencia bruta en puntos
      const better = diff * dir;            // > 0 mejor que la media
      const t = Math.max(-1, Math.min(1, diff / maxAbs));
      const bg = color(t);
      const light = Math.abs(t) > 0.66;
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'tile' + (r.code === state.selectedCcaa ? ' is-selected' : '') + (light ? ' is-light' : '');
      b.dataset.code = r.code;
      b.style.gridColumn = String(r.tile[1]);
      b.style.gridRow = String(r.tile[0]);
      b.style.background = bg;
      b.setAttribute('aria-pressed', r.code === state.selectedCcaa ? 'true' : 'false');
      b.setAttribute('tabindex', r.code === state.selectedCcaa ? '0' : '-1');
      const rel = Math.abs(diff) < 0.05 ? 'en la media' : (better > 0 ? 'mejor que la media' : 'peor que la media');
      b.setAttribute('aria-label', r.name + ': ' + pct(v) + ', ' + rel + ' (' + pp(Math.abs(diff)) + '); ' + entero(r.n) + ' casos. ' +
        'Pulsa para ver la ficha.');
      b.innerHTML = '<span class="tile__abbr">' + r.abbr + '</span><span class="tile__val">' + fmt(v) + '</span>' +
        '<span class="tile__name">' + r.short + '</span>';
      b.addEventListener('click', ev => setSelectedCcaa(r.code, ev.detail === 0));
      grid.appendChild(b);
    });

    $('#map-scale-bar').style.background = 'linear-gradient(90deg,' + C.accent + ',' + C.neutral + ',' + C.teal + ')';
    $('#map-scale-note').textContent = '± ' + fmt(maxAbs) + ' pp respecto a la media (' + pct(nv) + ')';
    const cav = $('#map-caveat');
    const cavTxt = ccaaCaveat(metric);
    cav.hidden = !cavTxt;
    cav.textContent = cavTxt ? 'Aviso: ' + cavTxt : '';
    updateDetail();

    const sorted = rows.slice().sort((a, b) => (b.values[metric] - a.values[metric]) * dir);
    $('#tbl-map').innerHTML = '<table class="data-table"><caption>' + shortLabel(metric) + ' por comunidad autónoma (%) · ' + w +
      '. Diferencia respecto a la media nacional (' + pct(nv) + ').</caption>' +
      '<thead><tr><th>Territorio</th><th>Valor</th><th>Media</th><th>Diferencia</th><th>n</th><th>Renta ECV (€)</th></tr></thead><tbody>' +
      sorted.map(r => '<tr><td>' + r.name + '</td><td>' + pct(r.values[metric]) + '</td><td>' + pct(nv) + '</td><td>' + pp(r.values[metric] - nv) +
        '</td><td>' + entero(r.n) + '</td><td>' + entero(r.renta) + '</td></tr>').join('') + '</tbody></table>';
  }

  function updateDetail() {
    const box = $('#detail'); if (!box) return;
    const w = state.wave, metric = state.mapMetric;
    const rows = S.byCcaa[w];
    const r = rows.find(x => x.code === state.selectedCcaa) || rows[0];
    if (!r) return;
    const nv = nat(w, metric), v = r.values[metric], diff = v - nv;
    const dir = DIR(metric);
    const rel = Math.abs(diff) < 0.05 ? 'en la media nacional' : (diff * dir > 0 ? 'por encima de la media' : 'por debajo de la media');
    box.setAttribute('aria-label', 'Ficha de ' + r.name);
    let html = '<p class="detail__kicker">' + shortLabel(metric) + ' · ' + w + '</p>' +
      '<h3 class="detail__name">' + r.name + '</h3>' +
      '<div class="detail__main"><span class="detail__value">' + pct(v) + '</span>' +
      '<span class="detail__vs">' + (Math.abs(diff) < 0.05 ? 'igual que la media' : pp(diff, 1) + ' ' + rel) + ' (' + pct(nv) + ')</span></div>' +
      '<p class="detail__meta">Renta neta media por persona: ' + entero(r.renta) + ' € (ECV 2025) · Población: ' + millones(r.pop) +
      ' · Muestra: ' + entero(r.n) + ' adultos (' + w + ')' + (r.n < 250 ? ' · <strong>muestra pequeña</strong>' : '') + '</p>' +
      '<ul class="detail__list">';
    ['good_health', 'bad_health', 'chronic', 'limited', 'depression', 'obesity', 'waiting', 'care20', 'unmet_mh'].forEach(k => {
      if (r.values[k] == null) return;
      const d = r.values[k] - S.national[w].all[k];
      const col = Math.abs(d) < 0.05 ? C.muted : (d * DIR(k) > 0 ? C.teal : C.accent);
      html += '<li><span>' + shortLabel(k) + '</span><span>' + pct(r.values[k]) +
        ' <em style="font-style:normal;font-weight:400;color:' + col + '">(' + (d > 0 ? '+' : d < 0 ? '−' : '') + fmt(Math.abs(d)) + ')</em></span></li>';
    });
    html += '</ul><p class="detail__meta" style="margin:12px 0 0">Entre paréntesis, diferencia en puntos porcentuales frente a la media nacional.</p>';
    box.innerHTML = html;
  }

  function bindMapKeys() {
    const grid = $('#map-grid'); if (!grid) return;
    grid.addEventListener('keydown', ev => {
      const keys = ['ArrowRight', 'ArrowLeft', 'ArrowUp', 'ArrowDown', 'Home', 'End'];
      if (keys.indexOf(ev.key) === -1) return;
      const tiles = $$('.tile', grid);
      const cur = tiles.findIndex(b => b.dataset.code === state.selectedCcaa);
      if (cur < 0) return;
      ev.preventDefault();
      if (ev.key === 'Home') { setSelectedCcaa(tiles[0].dataset.code, true); return; }
      if (ev.key === 'End') { setSelectedCcaa(tiles[tiles.length - 1].dataset.code, true); return; }
      const cr = Number(tiles[cur].style.gridRow), cc = Number(tiles[cur].style.gridColumn);
      let best = -1, bestDist = Infinity;
      const dx = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0;
      const dy = ev.key === 'ArrowDown' ? 1 : ev.key === 'ArrowUp' ? -1 : 0;
      tiles.forEach((b, i) => {
        if (i === cur) return;
        const r = Number(b.style.gridRow), c = Number(b.style.gridColumn);
        const vr = r - cr, vc = c - cc;
        // en la dirección pedida y lo más cerca posible (distancia euclídea)
        const along = vr * dy + vc * dx;
        if (along <= 0) return;
        const perp = Math.abs(vr * dx + vc * dy);
        const dist = along + perp * 2;
        if (dist < bestDist) { bestDist = dist; best = i; }
      });
      if (best >= 0) setSelectedCcaa(tiles[best].dataset.code, true);
    });
  }

  function renderScatter() {
    const wrap = $('#chart-scatter'); if (!wrap) return;
    const w = state.wave, metric = state.scatterMetric;
    const rows = S.byCcaa[w];
    const nv = nat(w, metric);
    const dir = DIR(metric);
    const corr = S.correlations.find(c => c.wave === w && c.y === metric);

    wrap.setAttribute('role', 'group');
    wrap.setAttribute('aria-label', 'Diagrama de dispersión: renta neta media por persona de la comunidad autónoma frente a ' + shortLabel(metric) + ', ' + w);
    const W = 720, H = 400, mL = 50, mR = 92, mT = 22, mB = 52;
    const xs = rows.map(r => r.renta), ys = rows.map(r => r.values[metric]);
    const x = d3.scaleLinear().domain([d3.min(xs) - 500, d3.max(xs) + 600]).nice().range([mL, W - mR]);
    const yLo = Math.max(0, d3.min(ys) - 4), yHi = d3.max(ys) + 4;
    const y = d3.scaleLinear().domain([yLo, yHi]).nice().range([H - mB, mT]);
    const popMax = d3.max(rows, r => r.pop), popMin = d3.min(rows, r => r.pop);
    const rScale = d3.scaleSqrt().domain([popMin, popMax]).range([4.5, 13]);

    wrap.innerHTML = '';
    const svg = d3.select(wrap).append('svg').attr('viewBox', '0 0 ' + W + ' ' + H)
      .attr('preserveAspectRatio', 'xMidYMid meet').attr('aria-hidden', 'true');

    // Rejilla
    svg.append('g').selectAll('line').data(y.ticks(5)).join('line')
      .attr('x1', mL).attr('x2', W - mR).attr('y1', d => y(d)).attr('y2', d => y(d))
      .attr('stroke', C.line).attr('stroke-dasharray', '2 4');
    svg.append('g').selectAll('text').data(y.ticks(5)).join('text')
      .attr('x', mL - 8).attr('y', d => y(d) + 3.5).attr('text-anchor', 'end')
      .attr('font-size', 10.5).attr('fill', C.muted).text(d => fmt(d, 0) + '\u00a0%');
    svg.append('g').selectAll('text').data(x.ticks(5)).join('text')
      .attr('x', d => x(d)).attr('y', H - mB + 18).attr('text-anchor', 'middle')
      .attr('font-size', 10.5).attr('fill', C.muted).text(d => entero(d) + ' €');
    svg.append('line').attr('x1', mL).attr('x2', W - mR).attr('y1', H - mB).attr('y2', H - mB).attr('stroke', C.lineStrong);
    svg.append('line').attr('x1', mL).attr('x2', mL).attr('y1', mT).attr('y2', H - mB).attr('stroke', C.lineStrong);
    svg.append('text').attr('x', (mL + W - mR) / 2).attr('y', H - 12).attr('text-anchor', 'middle')
      .attr('font-size', 11.5).attr('fill', C.mutedStrong).text('Renta neta media por persona (€/año) · ECV 2025');
    svg.append('text').attr('x', 14).attr('y', mT - 8).attr('font-size', 11.5).attr('fill', C.mutedStrong).text(shortLabel(metric));

    // Recta de mínimos cuadrados
    const mx = d3.mean(rows, r => r.renta), my = d3.mean(rows, r => r.values[metric]);
    const sxy = d3.sum(rows, r => (r.renta - mx) * (r.values[metric] - my));
    const sxx = d3.sum(rows, r => Math.pow(r.renta - mx, 2));
    const b1 = sxy / sxx, b0 = my - b1 * mx;
    const x0 = d3.min(xs) - 300, x1 = d3.max(xs) + 300;
    svg.append('line').attr('x1', x(x0)).attr('y1', y(b0 + b1 * x0)).attr('x2', x(x1)).attr('y2', y(b0 + b1 * x1))
      .attr('stroke', C.ink).attr('stroke-width', 1.4).attr('stroke-dasharray', '6 4').attr('stroke-opacity', .55);

    // Línea de media nacional
    svg.append('line').attr('x1', mL).attr('x2', W - mR).attr('y1', y(nv)).attr('y2', y(nv))
      .attr('stroke', C.muted).attr('stroke-width', 1).attr('stroke-dasharray', '1 4');
    svg.append('text').attr('x', W - mR + 7).attr('y', y(nv) + 3.5).attr('text-anchor', 'start')
      .attr('class', 'annot').attr('font-size', 10).text('media ' + fmt(nv) + ' %');

    // Puntos (ordenados por población descendente para que los pequeños queden encima)
    const sorted = rows.slice().sort((a, b) => b.pop - a.pop);
    const dots = svg.append('g').selectAll('g').data(sorted).join('g')
      .attr('class', 'sc-dot').attr('tabindex', 0).attr('role', 'img');
    dots.append('circle')
      .attr('cx', d => x(d.renta)).attr('cy', d => y(d.values[metric])).attr('r', d => rScale(d.pop))
      .attr('fill', d => ((d.values[metric] - nv) * dir >= 0 ? C.teal : C.accent)).attr('fill-opacity', .72)
      .attr('stroke', d => ((d.values[metric] - nv) * dir >= 0 ? '#17443f' : '#7e2f1f')).attr('stroke-width', 1.1);
    dots.filter(d => d.code === state.selectedCcaa).append('circle')
      .attr('cx', d => x(d.renta)).attr('cy', d => y(d.values[metric])).attr('r', d => rScale(d.pop) + 3.5)
      .attr('fill', 'none').attr('stroke', C.ink).attr('stroke-width', 1.8);
    dots.append('text').attr('font-size', 10).attr('fill', C.mutedStrong)
      .attr('style', 'paint-order:stroke;stroke:' + C.paper3 + ';stroke-width:3px;stroke-linejoin:round')
      .text(d => d.abbr);
    // Etiquetas con evitación sencilla de colisiones (textos ya colocados y otras burbujas)
    const placed = [];
    const bubbles = sorted.map(d => {
      const bx = x(d.renta), by = y(d.values[metric]), br = rScale(d.pop);
      return [bx - br - 1, by - br - 1, bx + br + 1, by + br + 1];
    });
    const hits = (b, list) => list.some(p => !(b[2] + 2 < p[0] || b[0] - 2 > p[2] || b[3] + 1 < p[1] || b[1] - 1 > p[3]));
    dots.each(function (d, idx) {
      const cx = x(d.renta), cy = y(d.values[metric]), rr = rScale(d.pop);
      const others = bubbles.filter((_, j) => j !== idx);
      const w = d.abbr.length * 6.3 + 4;
      const cands = [
        { a: 'middle', x: cx, y: cy - rr - 6 }, { a: 'start', x: cx + rr + 4, y: cy + 3.5 },
        { a: 'end', x: cx - rr - 4, y: cy + 3.5 }, { a: 'middle', x: cx, y: cy + rr + 13 },
        { a: 'start', x: cx + 2, y: cy - rr - 6 }, { a: 'end', x: cx - 2, y: cy - rr - 6 },
        { a: 'start', x: cx + 2, y: cy + rr + 13 }, { a: 'end', x: cx - 2, y: cy + rr + 13 }
      ];
      let pick = null;
      for (let i = 0; i < cands.length; i++) {
        const c = cands[i];
        const x0 = c.a === 'middle' ? c.x - w / 2 : c.a === 'start' ? c.x : c.x - w;
        const box = [x0, c.y - 9, x0 + w, c.y + 1];
        if (box[0] < mL + 2 || box[2] > W - mR - 2 || box[1] < mT - 2) continue;
        if (!hits(box, placed) && !hits(box, others)) { pick = c; placed.push(box); break; }
      }
      if (!pick) {
        pick = cands[0];
        const x0 = cx - w / 2; placed.push([x0, pick.y - 9, x0 + w, pick.y + 1]);
      }
      d3.select(this).select('text').attr('x', pick.x).attr('y', pick.y).attr('text-anchor', pick.a);
    });
    dots.attr('aria-label', d => d.name + ': ' + pct(d.values[metric]) + ', renta ' + entero(d.renta) + ' €, ' + entero(d.n) + ' casos');
    dots.on('mouseenter mousemove focus', (ev, d) => {
      showTip(ev, tipTitle(d.name) + tipRow(shortLabel(metric), pct(d.values[metric])) +
        tipRow('Renta media por persona', entero(d.renta) + ' €') +
        tipRow('Población', millones(d.pop)) + tipRow('Casos en la muestra', entero(d.n)) +
        '<span class="t-row" style="color:#bdb5a8"><span>Pulsa para abrir su ficha</span><span>→</span></span>');
    }).on('mouseleave blur', hideTip);
    dots.on('click', (ev, d) => setSelectedCcaa(d.code, ev.detail === 0));
    dots.on('keydown', (ev, d) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); setSelectedCcaa(d.code, true); } });

    // Texto de correlación
    const rTxt = corr ? fmt(corr.pearson_r, 2).replace('-', '−') : '—';
    const rhoTxt = corr ? fmt(corr.spearman_rho, 2).replace('-', '−') : '—';
    $('#scatter-r').innerHTML = '<strong>Correlación con la renta</strong> (19 territorios, ' + w + '): r de Pearson = ' + rTxt +
      ' · ρ de Spearman = ' + rhoTxt + '. Cada círculo es una comunidad; el tamaño, su población. ' +
      'La recta discontinua es el ajuste lineal. Pasa el cursor por un punto o pulsa para ver su ficha.';
    const sc = $('#scatter-caveat');
    const cavTxt = ccaaCaveat(metric);
    sc.hidden = !cavTxt;
    sc.textContent = cavTxt ? 'Aviso: ' + cavTxt : '';

    // Tabla
    const byRenta = rows.slice().sort((a, b) => a.renta - b.renta);
    $('#tbl-scatter').innerHTML = '<table class="data-table"><caption>' + shortLabel(metric) + ' y renta neta media por persona (ECV 2025) por comunidad · ' + w + '. r = ' + rTxt + '.</caption>' +
      '<thead><tr><th>Territorio</th><th>Renta (€/año)</th><th>' + shortLabel(metric) + '</th><th>Media</th><th>n</th></tr></thead><tbody>' +
      byRenta.map(r => '<tr><td>' + r.name + '</td><td>' + entero(r.renta) + '</td><td>' + pct(r.values[metric]) + '</td><td>' + pct(nv) + '</td><td>' + entero(r.n) + '</td></tr>').join('') +
      '</tbody></table>';
  }

  /* ---------------------------------------------------------------------
     06 · Evolución 2023 → 2025: todos los indicadores comparables (H5)
     --------------------------------------------------------------------- */
  function renderEvolution() {
    const wrap = $('#chart-evolution'); if (!wrap) return;
    const rows = S.indicatorOrder.filter(k => S.evolution[k]).map(k => {
      const b = S.evolution[k];
      return {
        k, y23: b.total.y2023, y25: b.total.y2025, d: b.total.delta,
        n23: b.total.n2023, n25: b.total.n2025,
        wd: worseDelta(k, b.total.delta), flagged: k === 'limited' || k === 'care20'
      };
    }).sort((a, b) => b.d - a.d);

    const W = 860, mL = 176, mR = 74, mT = 38, rowH = 27, H = mT + rows.length * rowH + 14;
    const maxY = Math.ceil(d3.max(rows, r => Math.max(r.y23, r.y25)) / 10) * 10;
    const x = d3.scaleLinear().domain([0, maxY]).range([mL, W - mR]);
    wrap.setAttribute('aria-label', 'Cambio de cada indicador entre 2023 y 2025: el punto claro es 2023 y el oscuro, 2025; la línea es terracota si empeora, verde azulada si mejora y gris si no es comparable.');
    wrap.innerHTML = '';
    const svg = d3.select(wrap).append('svg').attr('viewBox', '0 0 ' + W + ' ' + H)
      .attr('preserveAspectRatio', 'xMidYMid meet').attr('aria-hidden', 'true');

    // Eje superior
    const ticks = x.ticks(4);
    svg.append('g').selectAll('line').data(ticks).join('line')
      .attr('x1', d => x(d)).attr('x2', d => x(d)).attr('y1', mT - 6).attr('y2', H - 8)
      .attr('stroke', C.line).attr('stroke-dasharray', d => d === 0 ? null : '2 4');
    svg.append('g').selectAll('text').data(ticks).join('text')
      .attr('x', d => x(d)).attr('y', 18).attr('text-anchor', 'middle')
      .attr('font-size', 10.5).attr('fill', C.muted).text(d => fmt(d, 0) + ' %');
    svg.append('text').attr('x', W).attr('y', 18).attr('text-anchor', 'end').attr('font-size', 10.5).attr('fill', C.muted).text('Cambio');

    rows.forEach((r, i) => {
      const y = mT + i * rowH + rowH / 2;
      const neutral = DIR(r.k) === 0;
      const col = r.flagged ? C.muted : (r.wd > 0 ? C.accent : r.wd < 0 ? C.teal : C.muted);
      const label = shortLabel(r.k) + (r.flagged ? ' †' : '');
      svg.append('text').attr('x', 0).attr('y', y + 4).attr('class', 'row-label').text(label);

      // Conector
      const lo = Math.min(r.y23, r.y25), hi = Math.max(r.y23, r.y25);
      svg.append('line').attr('x1', x(lo)).attr('x2', x(hi)).attr('y1', y).attr('y2', y)
        .attr('stroke', col).attr('stroke-width', 2.6).attr('stroke-opacity', .75)
        .attr('stroke-dasharray', r.flagged ? '4 3' : null).attr('stroke-linecap', 'round');
      // 2023: círculo hueco · 2025: círculo lleno
      svg.append('circle').attr('cx', x(r.y23)).attr('cy', y).attr('r', 4.1).attr('fill', C.paper3).attr('stroke', C.ink).attr('stroke-width', 1.5);
      svg.append('circle').attr('cx', x(r.y25)).attr('cy', y).attr('r', 4.6).attr('fill', C.ink);

      // Etiquetas de valor: la de 2023 en gris y la de 2025 en tinta, cada una a su lado
      const leftIs23 = r.y23 <= r.y25;
      const xl = x(leftIs23 ? r.y23 : r.y25), xr = x(leftIs23 ? r.y25 : r.y23);
      svg.append('text').attr('x', xl - 8).attr('y', y + 3.6).attr('text-anchor', 'end')
        .attr('class', leftIs23 ? null : 'value').attr('font-size', 11).attr('fill', leftIs23 ? C.muted : C.ink).text(fmt(leftIs23 ? r.y23 : r.y25));
      svg.append('text').attr('x', xr + 8).attr('y', y + 3.6).attr('text-anchor', 'start')
        .attr('class', leftIs23 ? 'value' : null).attr('font-size', 11).attr('fill', leftIs23 ? C.ink : C.muted).text(fmt(leftIs23 ? r.y25 : r.y23));

      // Cambio
      svg.append('text').attr('x', W).attr('y', y + 4).attr('text-anchor', 'end')
        .attr('class', 'value').attr('font-size', 11.5).attr('fill', col)
        .text((r.d > 0 ? '+' : r.d < 0 ? '−' : '') + fmt(Math.abs(r.d)));

      // Zona interactiva
      const g = svg.append('g').attr('class', 'hit-row');
      g.append('rect').attr('x', 0).attr('y', y - rowH / 2).attr('width', W).attr('height', rowH).attr('fill', 'transparent');
      g.on('mouseenter mousemove', ev => {
        const sentido = r.flagged ? 'No comparable entre olas (†)' : neutral ? 'Sin dirección clara' : r.wd > 0 ? 'Empeora' : r.wd < 0 ? 'Mejora' : 'Sin cambio';
        showTip(ev, tipTitle(shortLabel(r.k) + (r.flagged ? ' †' : '')) +
          tipRow('2023', r.k === 'wellbeing' ? fmt(r.y23) : pct(r.y23)) +
          tipRow('2025', r.k === 'wellbeing' ? fmt(r.y25) : pct(r.y25)) +
          tipRow('Cambio', sign(r.d) + unitOf(r.k)) +
          tipRow('Lectura', sentido) +
          tipRow('Muestra de la ola (2023 / 2025)', entero(r.n23) + ' / ' + entero(r.n25)) +
          (r.flagged ? '<span class="t-row" style="color:#e9b4a4"><span>Cambio de pregunta o de tramos</span><span>†</span></span>' : ''));
      }).on('mouseleave', hideTip);
    });

    // Tabla
    $('#tbl-evolution').innerHTML = '<table class="data-table"><caption>Evolución 2023 → 2025. El bienestar es una media en escala 0–100; el resto, porcentajes. † No comparable entre olas.</caption>' +
      '<thead><tr><th>Indicador</th><th>2023</th><th>2025</th><th>Cambio</th><th>Lectura</th><th>Muestra 2023</th><th>Muestra 2025</th></tr></thead><tbody>' +
      rows.map(r => {
        const f = v => r.k === 'wellbeing' ? fmt(v) : pct(v);
        const sentido = r.flagged ? 'No comparable †' : DIR(r.k) === 0 ? 'Sin dirección clara' : r.wd > 0 ? 'Empeora' : r.wd < 0 ? 'Mejora' : 'Sin cambio';
        return '<tr><td>' + shortLabel(r.k) + (r.flagged ? ' †' : '') + '</td><td>' + f(r.y23) + '</td><td>' + f(r.y25) + '</td><td>' + sign(r.d) + unitOf(r.k) +
          '</td><td class="text">' + sentido + '</td><td>' + entero(r.n23) + '</td><td>' + entero(r.n25) + '</td></tr>';
      }).join('') + '</tbody></table>';
  }

  function renderEvoGroups() {
    const wrap = $('#chart-evo-groups'); if (!wrap) return;
    const k = state.evoMetric, b = S.evolution[k]; if (!b) return;
    const isMean = IND[k].unit === 'mean';
    const groups = [{ label: 'Total', v: b.total, sep: true }]
      .concat([{ label: 'Hombres', v: b.sex.men }, { label: 'Mujeres', v: b.sex.women, sep: true }])
      .concat(AGES.map((a, i) => ({ label: ageLabel(a), v: b.age5[a], sep: i === AGES.length - 1 })))
      .concat(CL.map(c => ({ label: 'Clase ' + c, v: b.class[c] })));
    groups.forEach(g => { g.delta = g.v.delta; g.wd = worseDelta(k, g.delta); });

    const W = 760, mL = 92, mR = 16, mT = 14, mB = 16, rowH = 26, H = mT + groups.length * rowH + mB;
    const wds = groups.map(g => g.wd);
    const lo = Math.min(0, d3.min(wds)), hi = Math.max(0, d3.max(wds));
    const span = (hi - lo) || 1;
    const x = d3.scaleLinear().domain([lo - span * 0.17, hi + span * 0.17]).range([mL, W - mR]);
    const colorOf = wd => wd > 0.05 ? C.accent : wd < -0.05 ? C.teal : C.muted;

    wrap.setAttribute('aria-label', 'Cambio entre 2023 y 2025 en ' + shortLabel(k) + ' por sexo, edad y clase social. A la derecha, empeora; a la izquierda, mejora.');
    wrap.innerHTML = '';
    const svg = d3.select(wrap).append('svg').attr('viewBox', '0 0 ' + W + ' ' + H)
      .attr('preserveAspectRatio', 'xMidYMid meet').attr('aria-hidden', 'true');

    // Línea del cero
    svg.append('line').attr('x1', x(0)).attr('x2', x(0)).attr('y1', mT - 4).attr('y2', H - mB + 2)
      .attr('stroke', C.ink).attr('stroke-width', 1).attr('stroke-opacity', .65);

    groups.forEach((g, i) => {
      const y = mT + i * rowH + rowH / 2;
      const col = colorOf(g.wd);
      svg.append('text').attr('x', mL - 12).attr('y', y + 4).attr('text-anchor', 'end')
        .attr('class', 'row-label' + (i === 0 ? ' row-label--strong' : '')).text(g.label);
      const x0 = x(0), x1 = x(g.wd);
      svg.append('rect').attr('x', Math.min(x0, x1)).attr('y', y - 7).attr('width', Math.max(1.5, Math.abs(x1 - x0))).attr('height', 14)
        .attr('rx', 2).attr('fill', col).attr('fill-opacity', .86);
      const pos = g.wd >= 0 ? Math.max(x0, x1) + 6 : Math.min(x0, x1) - 6;
      svg.append('text').attr('x', pos).attr('y', y + 4).attr('text-anchor', g.wd >= 0 ? 'start' : 'end')
        .attr('class', 'value').attr('font-size', 11).attr('fill', col)
        .text((g.wd > 0.05 ? '+' : g.wd < -0.05 ? '−' : '') + fmt(Math.abs(g.wd)));
      if (g.sep && i < groups.length - 1) {
        svg.append('line').attr('x1', mL - 84).attr('x2', W - mR).attr('y1', y + rowH / 2).attr('y2', y + rowH / 2)
          .attr('stroke', C.line).attr('stroke-dasharray', '2 4');
      }
      const hit = svg.append('g');
      hit.append('rect').attr('x', 0).attr('y', y - rowH / 2).attr('width', W).attr('height', rowH).attr('fill', 'transparent');
      hit.on('mouseenter mousemove', ev => {
        showTip(ev, tipTitle(g.label + ' · ' + shortLabel(k)) +
          tipRow('2023', isMean ? fmt(g.v.y2023) : pct(g.v.y2023)) +
          tipRow('2025', isMean ? fmt(g.v.y2025) : pct(g.v.y2025)) +
          tipRow('Cambio', sign(g.delta) + unitOf(k)) +
          tipRow('Casos (2023 / 2025)', entero(g.v.n2023) + ' / ' + entero(g.v.n2025)));
      }).on('mouseleave', hideTip);
    });

    $('#tbl-evo-groups').innerHTML = '<table class="data-table"><caption>' + shortLabel(k) + ' · cambio 2023 → 2025 por grupo (' + (isMean ? 'puntos del índice 0–100' : 'porcentaje') + ')</caption>' +
      '<thead><tr><th>Grupo</th><th>2023</th><th>2025</th><th>Cambio</th><th>Lectura</th></tr></thead><tbody>' +
      groups.map(g => '<tr><td>' + g.label + '</td><td>' + fmt(g.v.y2023) + (isMean ? '' : ' %') + '</td><td>' + fmt(g.v.y2025) + (isMean ? '' : ' %') + '</td><td>' +
        sign(g.delta) + unitOf(k) + '</td><td class="text">' + (g.wd > 0.05 ? 'Empeora' : g.wd < -0.05 ? 'Mejora' : 'Sin cambio') + '</td></tr>').join('') +
      '</tbody></table>';
  }

  /* ---------------------------------------------------------------------
     07 · Barreras de acceso por ingresos o hábitat (H6)
     --------------------------------------------------------------------- */
  const BARRIER_SERIES = [
    { k: 'waiting', name: 'Lista de espera', col: C.ink, dash: null, end: 'Lista de espera', weight: 600 },
    { k: 'cost_dent', name: 'Coste · dental', col: C.accent, dash: null, end: 'Coste dental', weight: 600 },
    { k: 'cost_med', name: 'Coste · médica', col: C.gold, dash: null },
    { k: 'cost_meds', name: 'Coste · medicinas', col: C.teal, dash: null },
    { k: 'transport', name: 'Transporte', col: C.muted, dash: '5 4' }
  ];

  function barrierCats() {
    const w = state.wave;
    if (state.barrierDim === 'income') {
      return S.byIncome[w].slice().sort((a, b) => a.key.localeCompare(b.key)).map((r, i) => ({
        key: r.key, label: r.label, tick: [INCOME_TICKS[i]], n: r.n, values: r.values
      }));
    }
    return HAB_ORDER.map(k => {
      const r = S.byHabitat[w].find(x => x.key === k);
      return { key: k, label: HAB_LABEL[k], tick: HAB_TICK[k], n: r.n, values: r.values };
    });
  }

  function renderBarriers() {
    const wrap = $('#chart-barriers'); if (!wrap) return;
    const w = state.wave, dim = state.barrierDim;
    const cats = barrierCats();
    const maxV = d3.max(cats, c => d3.max(BARRIER_SERIES, s => c.values[s.k]));
    const W = 820, H = 392, mL = 44, mR = 128, mT = 22, mB = 62;
    const x = d3.scalePoint().domain(cats.map(c => c.key)).range([mL + 36, W - mR - 14]);
    const y = d3.scaleLinear().domain([0, maxV * 1.18]).nice().range([H - mB, mT]);
    const dimName = dim === 'income' ? 'ingresos mensuales del hogar' : 'tamaño del municipio';
    wrap.setAttribute('role', 'group');
    wrap.setAttribute('aria-label', 'Barreras de acceso a la sanidad según ' + dimName + ', ' + w + ': lista de espera, coste dental, coste médico, coste de medicinas y transporte.');
    wrap.innerHTML = '';
    const svg = d3.select(wrap).append('svg').attr('viewBox', '0 0 ' + W + ' ' + H)
      .attr('preserveAspectRatio', 'xMidYMid meet').attr('aria-hidden', 'true');

    // Eje y
    const yt = y.ticks(5);
    svg.append('g').selectAll('line').data(yt).join('line')
      .attr('x1', mL).attr('x2', W - mR + 6).attr('y1', d => y(d)).attr('y2', d => y(d))
      .attr('stroke', C.line).attr('stroke-dasharray', d => d === 0 ? null : '2 4');
    svg.append('g').selectAll('text').data(yt).join('text')
      .attr('x', mL - 8).attr('y', d => y(d) + 3.5).attr('text-anchor', 'end')
      .attr('font-size', 10.5).attr('fill', C.muted).text(d => fmt(d, 0) + '\u00a0%');

    // Etiquetas del eje x
    cats.forEach(c => {
      c.tick.forEach((line, i) => {
        svg.append('text').attr('x', x(c.key)).attr('y', H - mB + 18 + i * 12.5).attr('text-anchor', 'middle')
          .attr('font-size', 10.5).attr('fill', C.muted).text(line);
      });
    });

    // Series
    BARRIER_SERIES.forEach(s => {
      const line = d3.line().x(c => x(c.key)).y(c => y(c.values[s.k]));
      svg.append('path').datum(cats).attr('d', line).attr('fill', 'none')
        .attr('stroke', s.col).attr('stroke-width', s.k === 'waiting' ? 2.4 : 2)
        .attr('stroke-dasharray', s.dash).attr('stroke-linejoin', 'round').attr('stroke-linecap', 'round');
      cats.forEach(c => {
        svg.append('circle').attr('cx', x(c.key)).attr('cy', y(c.values[s.k])).attr('r', s.k === 'waiting' ? 4.2 : 3.6)
          .attr('fill', s.col).attr('stroke', C.paper3).attr('stroke-width', 1.3);
      });
      const last = cats[cats.length - 1];
      if (s.end) {
        svg.append('text').attr('x', x(last.key) + 10).attr('y', y(last.values[s.k]) + 4)
          .attr('font-size', 11.5).attr('font-weight', s.weight || 400).attr('fill', s.col).text(s.end);
      }
    });

    // Columnas interactivas (una por categoría), accesibles con teclado
    cats.forEach(c => {
      const g = svg.append('g').attr('tabindex', 0).attr('role', 'img')
        .attr('aria-label', c.label + ': ' + BARRIER_SERIES.map(s => s.name + ' ' + pct(c.values[s.k])).join('; ') + '.');
      g.append('rect').attr('x', x(c.key) - 34).attr('y', mT).attr('width', 68).attr('height', H - mB - mT).attr('fill', 'transparent');
      g.on('mouseenter mousemove focus', ev => {
        showTip(ev, tipTitle(c.label) + BARRIER_SERIES.map(s => tipRow(s.name, pct(c.values[s.k]))).join('') +
          tipRow('Casos en la muestra', entero(c.n)));
      }).on('mouseleave blur', hideTip);
    });

    // Tabla
    $('#tbl-barriers').innerHTML = '<table class="data-table"><caption>Barreras de acceso (%) según ' + dimName + ' · ' + w + '</caption>' +
      '<thead><tr><th>' + (dim === 'income' ? 'Ingresos del hogar' : 'Tamaño de municipio') + '</th>' +
      BARRIER_SERIES.map(s => '<th>' + s.name + '</th>').join('') + '<th>n</th></tr></thead><tbody>' +
      cats.map(c => '<tr><td>' + c.label + '</td>' + BARRIER_SERIES.map(s => '<td>' + pct(c.values[s.k]) + '</td>').join('') + '<td>' + entero(c.n) + '</td></tr>').join('') +
      '</tbody></table>';
  }

  /* ---------------------------------------------------------------------
     08 · Explorador de perfiles
     --------------------------------------------------------------------- */
  const PROFILE_META = [
    ['good_health', 'Buena o muy buena salud', 'good'],
    ['bad_health', 'Mala o muy mala salud', 'bad'],
    ['limited', 'Limitación ≥ 6 meses', 'bad'],
    ['depression', 'Cuadro depresivo activo', 'bad'],
    ['obesity', 'Obesidad (18+)', 'bad'],
    ['daily_smoker', 'Fuma a diario', 'bad'],
    ['inactive', 'Sedentarismo en el tiempo libre', 'bad'],
    ['caregiver', 'Cuida al menos una vez por semana', 'neutral'],
    ['waiting', 'Sin asistencia médica por lista de espera', 'bad']
  ];

  function renderExplorer() {
    const sex = $('#sel-sex').value, age = $('#sel-age').value, cg = $('#sel-class').value;
    const w = state.wave;
    const row = S.byProfile[w].find(r => r.sex === sex && r.age === age && r.class === cg);
    if (!row) return;
    const classLabel = CLASS_GROUPS[cg] || cg;
    $('#prof-headline').textContent = sexLabel[sex] + ' · ' + (age === '75+' ? '75 y más años' : age.replace('-', '–') + ' años') + ' · ' + classLabel;
    const small = row.n < 100;
    $('#prof-meta').innerHTML = entero(row.n) + ' casos en la muestra · representan a <strong>' + millones(row.pop) + '</strong> de personas · ola ' + w +
      (small ? '<br><strong style="color:#8e3522">Muestra pequeña (menos de 100 casos): tómese con cautela.</strong>' : '');
    const html = PROFILE_META.map(([k, name, kind]) => {
      const v = row.values[k]; if (v == null) return '';
      const nv = nat(w, k), diff = v - nv;
      const fill = kind === 'good' ? 'is-good' : kind === 'bad' ? 'is-bad' : '';
      const col = kind === 'neutral' ? '' : ('style="color:' + deltaColor(k, diff) + '"');
      const dif = Math.abs(diff) < 0.05 ? 'igual que la media' : sign(diff) + ' pp vs media (' + fmt(nv) + ' %)';
      return '<li><span class="prof__name">' + name + '</span>' +
        '<span class="prof__bar" aria-hidden="true"><span class="prof__track"></span>' +
        '<span class="prof__fill ' + fill + '" style="width:' + Math.max(0, Math.min(100, v)) + '%"></span>' +
        '<span class="prof__nat" style="left:' + Math.max(0, Math.min(100, nv)) + '%"></span></span>' +
        '<span class="prof__val"><strong>' + pct(v) + '</strong><small ' + col + '>' + dif + '</small></span></li>';
    }).join('');
    $('#prof-list').innerHTML = html;
  }

  /* ---------------------------------------------------------------------
     Interacción global: ola, controles, progreso, animaciones
     --------------------------------------------------------------------- */
  function setWave(w) {
    if (WAVES.indexOf(w) === -1) return;
    state.wave = w;
    $$('.toggle__btn').forEach(b => {
      const on = b.dataset.wave === w;
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    renderKPIs();
    renderHeatmap();
    renderMH();
    renderCare();
    renderRisk();
    renderMap();
    renderScatter();
    renderBarriers();
    renderExplorer();
    renderReconciliation();
  }

  function bindControls() {
    $$('.toggle__btn').forEach(b => b.addEventListener('click', () => setWave(b.dataset.wave)));

    $('#hm-metric').addEventListener('change', e => { state.hmMetric = e.target.value; renderHeatmap(); });
    $$('#fig-heatmap .seg__btn').forEach(b => b.addEventListener('click', () => {
      state.hmSex = b.dataset.sex;
      $$('#fig-heatmap .seg__btn').forEach(x => {
        const on = x === b; x.classList.toggle('is-active', on); x.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      renderHeatmap();
    }));

    $('#map-metric').addEventListener('change', e => { state.mapMetric = e.target.value; renderMap(); });
    $('#scatter-metric').addEventListener('change', e => { state.scatterMetric = e.target.value; renderScatter(); });
    $('#sel-evo').addEventListener('change', e => { state.evoMetric = e.target.value; renderEvoGroups(); });

    $$('#fig-barriers .seg__btn').forEach(b => b.addEventListener('click', () => {
      state.barrierDim = b.dataset.dim;
      $$('#fig-barriers .seg__btn').forEach(x => {
        const on = x === b; x.classList.toggle('is-active', on); x.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      renderBarriers();
    }));

    ['#sel-sex', '#sel-age', '#sel-class'].forEach(id => $(id).addEventListener('change', renderExplorer));
  }

  function initScroll() {
    const bar = $('#progress-bar'), topbar = $('.topbar');
    let ticking = false;
    function update() {
      ticking = false;
      const doc = document.documentElement;
      const max = doc.scrollHeight - window.innerHeight;
      const p = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
      bar.style.width = (p * 100).toFixed(2) + '%';
      topbar.classList.toggle('is-scrolled', window.scrollY > 8);
    }
    window.addEventListener('scroll', () => { if (!ticking) { ticking = true; window.requestAnimationFrame(update); } }, { passive: true });
    window.addEventListener('resize', update);
    update();
  }

  function initReveal() {
    const nodes = $$('.figure, .callout, .rules, .stat-strip, .explorer, .method__grid');
    if (!('IntersectionObserver' in window)) { nodes.forEach(n => n.classList.add('is-visible')); return; }
    const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    nodes.forEach(n => n.classList.add('reveal'));
    if (reduce) { nodes.forEach(n => n.classList.add('is-visible')); return; }
    const io = new IntersectionObserver((entries) => {
      entries.forEach(en => {
        if (en.isIntersecting) { en.target.classList.add('is-visible'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.04 });
    nodes.forEach(n => io.observe(n));
  }

  function init() {
    bindControls();
    bindMapKeys();
    renderSample();
    renderEvolution();
    renderEvoGroups();
    setWave('2025');
    initScroll();
    initReveal();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
