/*
 * dash-shim.js — runtime mínimo para abrir o painel.html fora do Claude.
 *
 * O painel foi escrito para o tipo "Dashboard" dos Artifacts do Claude, que
 * oferece um objeto global `dash`. Este arquivo recria a parte desse objeto
 * que o painel usa, lendo os dados de `window.__DADOS__`:
 *   { contas: [...], saldoConta: [...], credito: [...] }
 *
 * Assim o mesmo painel.html funciona como arquivo HTML comum, aberto no
 * navegador, sem servidor.
 */
(function () {
  'use strict';
  var DADOS = window.__DADOS__ || {};
  var calcs = {};
  var cache = {};
  var draws = {};
  var ouvintes = [];
  var iniciado = false;

  function ok(data) {
    var cols = Array.isArray(data) && data[0] && typeof data[0] === 'object' ? Object.keys(data[0]) : [];
    var r = { status: 'ok', data: data, message: null, refreshing: false, meta: [] };
    r.columns = cols;
    if (Array.isArray(data)) data.columns = cols;
    return r;
  }

  function data(id) {
    if (Object.prototype.hasOwnProperty.call(DADOS, id)) return ok(DADOS[id]);
    if (calcs[id]) {
      if (!cache[id]) {
        var c = calcs[id];
        var args = (c.inputs || []).map(function (i) {
          var d = data(i);
          return d.status === 'ok' ? d.data : (calcs[i] ? null : []);
        });
        try { cache[id] = ok(c.fn.apply(null, args)); }
        catch (e) { console.error('[painel] cálculo "' + id + '" falhou:', e); cache[id] = { status: 'error', data: null, message: String(e) }; }
      }
      return cache[id];
    }
    return { status: 'missing', data: [], message: 'Fonte "' + id + '" não encontrada' };
  }

  function rodarDesenho(nome, el) {
    var d = draws[nome];
    if (!d) return;
    try {
      if (typeof d === 'function') d(el);
      else {
        if (!el.__feito && d.mount) { el.replaceChildren(); el.__feito = d.mount(el) || true; }
        if (d.update) d.update(el, el.__feito);
      }
    } catch (e) { console.error('[painel] desenho "' + nome + '" falhou:', e); }
  }

  function desenharTodos(nome) {
    var sel = nome ? '[data-draw="' + nome.replace(/"/g, '\\"') + '"]' : '[data-draw]';
    document.querySelectorAll(sel).forEach(function (el) {
      if (el.parentElement && el.parentElement.closest('[data-draw]')) return; // desenho dentro de desenho não roda
      rodarDesenho(el.getAttribute('data-draw'), el);
    });
  }

  function tudo() {
    ouvintes.forEach(function (fn) { try { fn(); } catch (e) { console.error('[painel] onData falhou:', e); } });
    desenharTodos();
  }

  var raiz = document.documentElement;
  var CORES = ['#8b5cf6', '#22d3ee', '#e046f0', '#34d399', '#fbbf24', '#60a5fa', '#fb7185', '#a3e635'];

  window.dash = {
    data: data,
    calc: function (id, def) { calcs[id] = def; delete cache[id]; },
    loader: function () {},
    draw: function (nome, fn) {
      if (fn === undefined) { if (iniciado) desenharTodos(nome); return; }
      draws[nome] = fn;
      if (iniciado) desenharTodos(nome);
    },
    onData: function (fn) { ouvintes.push(fn); if (iniciado) { try { fn(); } catch (e) { console.error(e); } } },
    refresh: function () {},
    colors: CORES,
    params: function () { return {}; },
    setParams: function () {},
    resetParams: function () {},
    setLink: function (nome) { try { history.replaceState(null, '', '#' + nome); } catch (e) {} },
    __iniciar: function () {
      iniciado = true;
      tudo();
      // Redesenha quando um bloco muda de largura (troca de aba, janela redimensionada).
      if ('ResizeObserver' in window) {
        var larguras = new WeakMap();
        var ro = new ResizeObserver(function (entradas) {
          entradas.forEach(function (en) {
            var el = en.target, w = Math.round(en.contentRect.width);
            if (larguras.get(el) === w) return;
            var primeira = !larguras.has(el);
            larguras.set(el, w);
            if (!primeira && w > 0) rodarDesenho(el.getAttribute('data-draw'), el);
            else if (primeira && w > 0 && el.closest('[hidden]') === null && el.__largura0) rodarDesenho(el.getAttribute('data-draw'), el);
          });
        });
        document.querySelectorAll('[data-draw]').forEach(function (el) { el.__largura0 = el.clientWidth === 0; ro.observe(el); });
      }
      raiz.setAttribute('data-painel', 'pronto');
    }
  };
})();
