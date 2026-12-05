/* FORGE docs page only: code colouring, demo code blocks with Copy buttons.
   Not part of the kit. Loaded with defer, after forge.js. */
(function () {
  "use strict";

  // Demo forms don't go anywhere.
  document.querySelectorAll('.demo form').forEach(function (f) {
    f.addEventListener('submit', function (e) { e.preventDefault(); });
  });
  // Colour HTML source: tags blue, attributes grey, values green, comments muted.
  function highlightHTML(src) {
    const s = src.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    return s.replace(/&lt;!--[\s\S]*?--&gt;|(&lt;\/?)([a-zA-Z][\w-]*)((?:\s+[^\s="&]+(?:="[^"]*")?)*)(\s*\/?&gt;)/g,
      function (m, open, tag, attrs, close) {
        if (!tag) return '<span class="hl-com">' + m + '</span>';
        attrs = attrs.replace(/(\s+)([^\s="&]+)(?:=("[^"]*"))?/g, function (_, sp, name, val) {
          return sp + '<span class="hl-attr">' + name + '</span>' + (val ? '<span class="hl-punc">=</span><span class="hl-str">' + val + '</span>' : '');
        });
        return '<span class="hl-punc">' + open + '</span><span class="hl-tag">' + tag + '</span>' + attrs + '<span class="hl-punc">' + close + '</span>';
      });
  }
  // Static HTML snippets in the docs get the same colours.
  document.querySelectorAll('pre > code').forEach(function (code) {
    if (code.textContent.trim().charAt(0) === '<') code.innerHTML = highlightHTML(code.textContent);
  });
  // Show the HTML of every demo in a code block below it, with a copy button.
  document.querySelectorAll('.demo').forEach(function (demo) {
    const lines = demo.innerHTML.replace(/^\n+|\s+$/g, '').split('\n');
    const indent = Math.min.apply(null, lines.filter(function (l) { return l.trim(); })
      .map(function (l) { return l.match(/^ */)[0].length; }));
    const pre = document.createElement('pre');
    const code = document.createElement('code');
    code.innerHTML = highlightHTML(lines.map(function (l) { return l.slice(indent); }).join('\n'));
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'btn btn-ghost btn-sm copy';
    btn.textContent = 'Copy';
    btn.onclick = function () {
      navigator.clipboard.writeText(code.textContent);
      btn.textContent = 'Copied!';
      setTimeout(function () { btn.textContent = 'Copy'; }, 1200);
    };
    pre.appendChild(btn);
    pre.appendChild(code);
    demo.after(pre);
  });
})();
