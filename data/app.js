(function () {
  var ORDER = ['unemployment', 'inflation', 'gdp', 'population', 'public-finance'];
  var chartInstances = [];

  function fmt(v, p) {
    if (v === null || v === undefined) return '—';
    var s = Number(v).toFixed(p);
    var parts = s.split('.');
    var int = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    return parts[1] ? int + ',' + parts[1] : int;
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  function sourceLine(d) {
    var s = d.source || {};
    var bits = ['المصدر: ' + (s.name || '—'), s.doc || ''];
    if (s.published) bits.push('نُشر: ' + s.published);
    bits.push('أُخذ الرقم: ' + (s.accessed || '—'));
    var p = el('p', 'd-source');
    p.textContent = bits.filter(Boolean).join(' · ');
    if (s.url) {
      var a = el('a', 'd-source-link', 'الوثيقة');
      a.href = s.url;
      a.rel = 'noopener';
      p.appendChild(document.createTextNode(' · '));
      p.appendChild(a);
    }
    return p;
  }

  function table(d) {
    var wrap = el('div', 'd-table-wrap');
    var t = el('table', 'd-table');
    var cap = el('caption', null, 'الأرقام المنشورة');
    t.appendChild(cap);
    var thead = el('thead');
    var hr = el('tr');
    hr.appendChild(el('th', null, 'الفترة'));
    hr.appendChild(el('th', null, 'القيمة (' + (d.unit || '') + ')'));
    thead.appendChild(hr);
    t.appendChild(thead);
    var tb = el('tbody');
    (d.history || []).forEach(function (pt) {
      var tr = el('tr');
      tr.appendChild(el('td', null, pt.period));
      tr.appendChild(el('td', null, fmt(pt.value, d.precision)));
      tb.appendChild(tr);
    });
    t.appendChild(tb);
    wrap.appendChild(t);
    return wrap;
  }

  function drawChart(canvas, d) {
    if (!window.Chart || !d.history || d.history.length < 2) return null;
    var ctx = canvas.getContext('2d');
    return new Chart(ctx, {
      type: 'bar',
      data: {
        labels: d.history.map(function (p) { return p.period; }),
        datasets: [{
          label: d.label,
          data: d.history.map(function (p) { return p.value; }),
          backgroundColor: '#9D2638',
          borderColor: '#9D2638',
          borderWidth: 0,
          borderRadius: 4,
          maxBarThickness: 56
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: { duration: 300 },
        plugins: {
          legend: { display: false },
          tooltip: {
            rtl: true,
            textDirection: 'rtl',
            callbacks: {
              label: function (c) { return fmt(c.parsed.y, d.precision) + ' ' + (d.unit || ''); }
            }
          }
        },
        scales: {
          x: {
            reverse: true,
            grid: { display: false },
            border: { color: '#8A93A0' },
            ticks: {
              color: '#14283C',
              padding: 6,
              font: { family: "'IBM Plex Sans Arabic', sans-serif", size: 14, weight: '600' }
            }
          },
          y: {
            beginAtZero: true,
            grid: { color: 'rgba(20,40,60,.14)' },
            border: { color: '#8A93A0' },
            ticks: {
              color: '#14283C',
              padding: 6,
              maxTicksLimit: 6,
              font: { family: "'IBM Plex Sans Arabic', sans-serif", size: 14, weight: '600' },
              callback: function (v) { return fmt(v, 0); }
            }
          }
        }
      }
    });
  }

  function card(d) {
    var art = el('article', 'd-card');
    art.setAttribute('aria-labelledby', 'card-' + d.id);
    var h = el('h2', 'd-card-title', d.label);
    h.id = 'card-' + d.id;
    art.appendChild(h);

    var val = el('p', 'd-value');
    if (d.status === 'verified' && d.value !== null) {
      var big = el('span', 'd-big');
      big.setAttribute('dir', 'ltr');
      big.textContent = fmt(d.value, d.precision);
      val.appendChild(big);
      val.appendChild(document.createTextNode(' '));
      val.appendChild(el('span', 'd-unit', d.unit || ''));
    } else {
      var badge = el('span', 'd-badge', 'بانتظار التحقق');
      val.appendChild(badge);
    }
    art.appendChild(val);

    art.appendChild(el('p', 'd-period', d.period_label || ''));

    if (d.status === 'placeholder' && d.forecast_value !== undefined && d.forecast_value !== null) {
      var fc = el('p', 'd-forecast');
      fc.appendChild(el('span', 'd-forecast-label', d.forecast_label || 'توقع رسمي'));
      fc.appendChild(document.createTextNode(' '));
      var fv = el('span', 'd-forecast-value');
      fv.setAttribute('dir', 'ltr');
      fv.textContent = fmt(d.forecast_value, d.precision) + ' ' + (d.unit || '');
      fc.appendChild(fv);
      art.appendChild(fc);
    }

    if (d.history && d.history.length >= 2) {
      var box = el('div', 'd-chart-box');
      var c = el('canvas');
      c.setAttribute('role', 'img');
      c.setAttribute('aria-label', 'رسم بياني: ' + d.label + ' حسب الفترة');
      box.appendChild(c);
      art.appendChild(box);
      art.appendChild(table(d));
      art.__canvas = c;
    } else {
      art.appendChild(el('p', 'd-nodata', d.status === 'placeholder'
        ? (d.placeholder_reason || 'لا توجد بيانات محققة بعد.')
        : 'لا نعرض اتجاها زمنيا: النقاط الموثقة في هذه الصفحة أقل من نقطتين.'));
      if (d.history && d.history.length === 1) art.appendChild(table(d));
    }

    if (d.note) art.appendChild(el('p', 'd-note', d.note));
    art.appendChild(sourceLine(d));
    return art;
  }

  function load(id) {
    return fetch('indicators/' + id + '.json', { cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    });
  }

  function init() {
    var host = document.getElementById('cards');
    if (!host) return;
    Promise.all(ORDER.map(load)).then(function (list) {
      list.forEach(function (d) {
        var c = card(d);
        host.appendChild(c);
        if (c.__canvas) {
          var inst = drawChart(c.__canvas, d);
          if (inst) chartInstances.push(inst);
        }
      });
      var stamp = document.getElementById('updated');
      if (stamp) {
        var dates = list.map(function (d) { return (d.source || {}).accessed; }).filter(Boolean).sort();
        if (dates.length) stamp.textContent = dates[dates.length - 1];
      }
      var summary = document.getElementById('summary');
      if (summary) {
        var v = list.filter(function (d) { return d.status === 'verified'; }).length;
        summary.textContent = v + ' من ' + list.length + ' مؤشرات موثقة اليوم، والباقي موسوم صراحة بأنه غير محقق أو توقع رسمي.';
      }
    }).catch(function (err) {
      host.innerHTML = '';
      var p = el('p', 'd-error', 'تعذر تحميل البيانات (' + err.message + '). الأرقام متاحة في ملفات JSON داخل مجلد data/indicators.');
      host.appendChild(p);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
