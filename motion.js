/* motion.js — أصداء المغرب. بلا اعتماديات. إن حُذف، يعمل الموقع كما هو. */
(function () {
  'use strict';

  var doc = document;

  /* 0) سنة حقوق النشر: سنة اليوم، فلا تحتاج كل صفحة تحديثا كل يناير.
     نأخذ آخر سنة في التذييل، لأن حقوق النشر آخر سطر فيه، بينما روابط
     الأرشيف في نفس التذييل تحمل سنوات يجب ألا تُمس. */
  (function () {
    var y = String(new Date().getFullYear());
    var holders = doc.querySelectorAll('.footer-rights, .site-footer');
    for (var i = 0; i < holders.length; i++) {
      var walker = doc.createTreeWalker(holders[i], 4, null, false);
      var node, last = null;
      while ((node = walker.nextNode())) {
        if (/20\d\d/.test(node.nodeValue)) { last = node; }
      }
      if (last) { last.nodeValue = last.nodeValue.replace(/20\d\d/, y); }
    }
  })();

  var reduce = false;
  try { reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
  var conn = navigator.connection || navigator.mozConnection || {};
  var lean = !!conn.saveData;

  /* 1) ظل الترويسة أثناء التمرير (الترويسة لاصقة في صفحات المقالات والأرشيف فقط) */
  var header = doc.querySelector('.site-header');
  var sticky = false;
  try {
    sticky = header && window.getComputedStyle(header).position === 'sticky';
  } catch (e) {}
  if (header && sticky) {
    var stuck = false;
    var ticking = false;
    var check = function () {
      var now = (window.pageYOffset || doc.documentElement.scrollTop) > 8;
      if (now !== stuck) {
        stuck = now;
        header.classList.toggle('m-stuck', now);
      }
      ticking = false;
    };
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; requestAnimationFrame(check); }
    }, { passive: true });
    check();
  }

  /* 2) ظهور هادئ للبطاقات ومقدمة المقال.
     لا نقيس أي موضع هنا (لا إجبار على إعادة التخطيط): نرصد العناصر فقط،
     وأول تقرير من المراقب يخبرنا أيها خارج الشاشة، فلا نخفي إلا ما لا يُرى. */
  if (reduce || lean || !('IntersectionObserver' in window)) { return; }

  var targets = doc.querySelectorAll('.card, .site-card, .related-card, .d-card, .article-lead, .article-figure');
  if (!targets.length) { return; }

  var first = true;

  var io = new IntersectionObserver(function (entries) {
    for (var i = 0; i < entries.length; i++) {
      var entry = entries[i];
      var el = entry.target;
      if (entry.isIntersecting) {
        io.unobserve(el);
        el.classList.remove('m-out');
        el.classList.add('m-in');
        continue;
      }
      if (first) {
        /* خارج الشاشة الآن: إخفاؤه لا يراه أحد، ثم يظهر عند الوصول إليه */
        el.setAttribute('data-reveal', '');
        el.style.transitionDelay = ((i % 3) * 60) + 'ms';
        el.classList.add('m-out');
      }
    }
    if (first) { first = false; }
  }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 });

  for (var t = 0; t < targets.length; t++) { io.observe(targets[t]); }
})();
