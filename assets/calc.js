// Length calculator for the home page. Everything runs in the browser.
(function () {
  'use strict';
  var IN = { "'": 12, '"': 1, mm: 1 / 25.4, cm: 1 / 2.54, m: 1 / 0.0254, '尺': 10 / 33 / 0.0254, '寸': 1 / 33 / 0.0254, '間': 60 / 33 / 0.0254 };

  function tokens(s) {
    s = s.toLowerCase().replace(/[′’‘]/g, "'").replace(/''/g, '"').replace(/[″”“]/g, '"').replace(/[×]|x/g, '*').replace(/÷/g, '/')
      .replace(/[−–]/g, '-').replace(/\bfeet\b|\bfoot\b|ft/g, "'").replace(/\binch(es)?\b|in/g, '"').replace(/(\d),(\d)/g, '$1.$2');
    var re = /\s*(?:(\d+)(?:\s+|-)(\d+)\/(\d+)(?=\s*")|(\d+)\s+(\d+)\/(\d+)|(\d+)\/(\d+)(?!\s*['m尺寸間]|\d)|(\d+(?:\.\d+)?|\.\d+)|(mm|cm|m|['"尺寸間])|([-+*\/()]))/y;
    var out = [], m;
    s = s.trim();
    while (re.lastIndex < s.length) {
      m = re.exec(s);
      if (!m) return null;
      if (m[1]) out.push({ n: +m[1] + m[2] / m[3] });
      else if (m[4]) out.push({ n: +m[4] + m[5] / m[6] });
      else if (m[7]) out.push({ n: m[7] / m[8] });
      else if (m[9]) out.push({ n: +m[9] });
      else if (m[10]) out.push({ u: m[10] });
      else out.push({ o: m[11] });
    }
    return out;
  }

  // Returns {v, d}: value in inches^d. Throws 'dim' or 'syntax'.
  function evaluate(s) {
    var t = tokens(s), i = 0;
    if (!t || !t.length) throw 'syntax';
    function isOp(a) { return i < t.length && a.indexOf(t[i].o) >= 0; }
    function quantity() {
      var sum = 0, any = false, last = null;
      while (i < t.length && t[i].n !== undefined) {
        var n = t[i++].n;
        if (i < t.length && t[i].u) { last = t[i++].u; sum += n * IN[last]; any = true; }
        else if (last === "'") { sum += n; last = '"'; }
        else if (!any) return { v: n, d: 0 };
        else throw 'syntax';
      }
      if (!any) throw 'syntax';
      return { v: sum, d: 1 };
    }
    function factor() {
      if (isOp(['-'])) { i++; var f = factor(); return { v: -f.v, d: f.d }; }
      if (isOp(['('])) { i++; var r = sum(); if (!isOp([')'])) throw 'syntax'; i++; return r; }
      return quantity();
    }
    function product() {
      var a = factor();
      while (isOp(['*', '/'])) {
        var op = t[i++].o, b = factor();
        if (op === '/' && b.v === 0) throw 'syntax';
        a = op === '*' ? { v: a.v * b.v, d: a.d + b.d } : { v: a.v / b.v, d: a.d - b.d };
      }
      return a;
    }
    function sum() {
      var a = product();
      while (isOp(['+', '-'])) {
        var op = t[i++].o, b = product();
        if (a.d !== b.d) throw 'dim';
        a = { v: op === '+' ? a.v + b.v : a.v - b.v, d: a.d };
      }
      return a;
    }
    var r = sum();
    if (i < t.length) throw 'syntax';
    if (!isFinite(r.v) || r.d < 0 || r.d > 3) throw 'dim';
    return r;
  }

  function feetInch(v, onlyInches) {
    var k = Math.round(Math.abs(v) * 16), off = Math.abs(k / 16 - Math.abs(v)) > 1e-7;
    var neg = v < 0 && k ? '−' : '', ft = onlyInches ? 0 : Math.floor(k / 192), rest = k - ft * 192;
    var whole = Math.floor(rest / 16), num = rest % 16, den = 16;
    while (num && num % 2 === 0) { num /= 2; den /= 2; }
    var inch = (num ? (whole ? whole + ' ' : '') + num + '/' + den : whole) + '"';
    return (off ? '≈ ' : '') + neg + (ft ? ft + "' " : '') + inch;
  }

  if (typeof module !== 'undefined') { module.exports = { evaluate: evaluate, feetInch: feetInch }; return; }

  var box = document.querySelector('.calc'), input = document.getElementById('x'), main = document.getElementById('main'),
    exact = document.getElementById('exact'), conv = document.getElementById('conv'), tape = document.getElementById('tape');
  var lang = box.dataset.lang, inchFirst = lang === 'en', lastLen = null;
  function num(v, d) { return new Intl.NumberFormat(lang, { maximumFractionDigits: d, useGrouping: false }).format(v); }
  function approx(v, d) { var p = Math.pow(10, d); return (Math.abs(Math.round(v * p) / p - v) > 1e-7 ? '≈ ' : '') + num(v, d); }

  function show(r) {
    var v = r.v, mm = v * 25.4, chips = [], sub = '\u00a0';
    if (r.d === 0) main.textContent = approx(v, 4);
    else if (r.d === 1) {
      if (inchFirst) {
        main.textContent = feetInch(v);
        if (main.textContent[0] === '≈') sub = box.dataset.exact + ': ' + num(v, 4) + '"';
        chips = [feetInch(v, true), num(v / 12, 4) + ' ft', num(mm, 1) + ' mm', num(mm / 1000, 4) + ' m'];
      } else {
        main.textContent = approx(mm, 1) + ' mm';
        chips = [num(mm / 1000, 4) + ' m', num(mm / 10, 2) + ' cm', feetInch(v)];
        if (lang === 'ja') chips.push(num(mm * 33 / 10000, 3) + ' 尺');
      }
    } else {
      var e = r.d === 2 ? '²' : '³', ft = num(v / Math.pow(12, r.d), 3) + ' ft' + e, m = num(v * Math.pow(0.0254, r.d), 3) + ' m' + e;
      main.textContent = inchFirst ? ft : m;
      chips = [inchFirst ? m : ft];
      if (lang === 'ja' && r.d === 2) chips.push(num(v * 0.0254 * 0.0254 * 121 / 400, 2) + ' 坪');
      if (lang === 'ko' && r.d === 2) chips.push(num(v * 0.0254 * 0.0254 * 121 / 400, 2) + ' 평');
    }
    exact.textContent = sub;
    conv.textContent = '';
    chips.forEach(function (c) { var li = document.createElement('li'); li.textContent = c; conv.appendChild(li); });
  }

  var NS = 'http://www.w3.org/2000/svg';
  function el(name, a, text) { var n = document.createElementNS(NS, name); for (var k in a) n.setAttribute(k, a[k]); if (text !== undefined) n.textContent = text; tape.appendChild(n); }
  // Draws the stretch of tape around the result, with the mark in the middle.
  function drawTape() {
    tape.textContent = '';
    if (lastLen === null || lastLen < 0) return;
    var w = tape.clientWidth, mid = w / 2, unit = inchFirst ? 16 : 10, px = inchFirst ? 11 : 9; // px per 1/16" or 1 mm
    var pos = inchFirst ? lastLen * 16 : lastLen * 25.4, half = Math.ceil(mid / px) + 2, a = Math.max(0, Math.floor(pos) - half - unit);
    for (var k = a; k <= pos + half + unit; k++) {
      var x = mid + (k - pos) * px, r = k % unit, h;
      if (inchFirst) h = r === 0 ? 62 : r % 8 === 0 ? 46 : r % 4 === 0 ? 34 : r % 2 === 0 ? 24 : 15;
      else h = r === 0 ? 62 : r % 5 === 0 ? 38 : 20;
      el('line', { x1: x, x2: x, y1: 0, y2: h, stroke: '#15171B', 'stroke-width': r === 0 ? 2.5 : 1.5 });
      if (r === 0) el('text', { x: x + 7, y: 60 }, String(k / unit));
    }
    el('line', { x1: mid, x2: mid, y1: -14, y2: 92, stroke: '#D3202A', 'stroke-width': 3 });
    el('path', { d: 'M' + (mid - 10) + ' -20h20l-10 14z', fill: '#D3202A' });
  }

  function run() {
    try {
      var r = evaluate(input.value);
      box.classList.remove('bad');
      show(r);
      lastLen = r.d === 1 ? r.v : null;
      drawTape();
    } catch (err) {
      if (err !== 'dim' && err !== 'syntax') throw err;
      box.classList.add('bad');
      main.textContent = err === 'dim' ? box.dataset.err : box.dataset.bad;
      exact.textContent = '\u00a0'; conv.textContent = ''; lastLen = null; drawTape();
    }
  }
  input.addEventListener('input', run);
  box.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-ex]');
    if (b) { input.value = b.dataset.ex; run(); }
  });
  window.addEventListener('resize', drawTape);
  run();
})();
