/* $name — optional behaviour for the kit. No dependencies.
   Include with <script src="$slug.js" defer></script>.
   - DOS menu bar (F-keys, dropdowns)        .menubar / [data-key]
   - Command palette, top center (Ctrl+K, /)  [data-palette]
   - Editor tabs + breadcrumbs                [data-tabs] / [data-crumbs]
   - Terminal panel (Ctrl+`)                  [data-terminal]
   - Status bar fields                        [data-sb]                       */
(function () {
  "use strict";

  var Ember = window.Ember = window.Ember || {};
  Ember.commands = Ember.commands || []; // add your own: {title, group, run}
  var NAME = "$slug";
  var doc = document;

  function qa(sel, root) { return Array.prototype.slice.call((root || doc).querySelectorAll(sel)); }
  function text(el) { return (el.textContent || "").replace(/\s+/g, " ").trim(); }
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }
  function typing(e) {
    var t = e.target;
    return t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)/.test(t.tagName);
  }
  function fill(name, value) {
    qa('[data-sb="' + name + '"]').forEach(function (el) { el.textContent = value; });
  }

  var sections = qa("section[id]");
  function sectionTitle(s) {
    var h = s.querySelector("h1, h2, h3");
    return h ? text(h).replace(/^#+\s*/, "") : s.id;
  }
  // the sidebar group (h4) a section belongs to, with its sibling links
  function groupOf(id) {
    var a = doc.querySelector('aside a[href="#' + id + '"]');
    if (!a) return null;
    var h = a.previousElementSibling;
    while (h && h.tagName !== "H4") h = h.previousElementSibling;
    if (!h) return null;
    var links = [], n = h.nextElementSibling;
    while (n && n.tagName !== "H4") { if (n.tagName === "A") links.push(n); n = n.nextElementSibling; }
    return { name: text(h), links: links };
  }
  var parts = location.pathname.split("/").filter(Boolean);
  var folder = parts.length > 1 ? parts[parts.length - 2] : "";
  folder = folder === "web" || folder === NAME ? "docs" : folder;

  /* ================= menu bar ================= */
  var menus = qa(".menubar .menu");

  function closeMenus(except) {
    menus.forEach(function (m) {
      if (m === except) return;
      m.classList.remove("open");
      var b = m.querySelector(":scope > button");
      if (b && b.hasAttribute("aria-expanded")) b.setAttribute("aria-expanded", "false");
    });
  }
  function toggleMenu(menu, focusFirst) {
    if (!menu.querySelector(".menu-list")) return;
    var open = !menu.classList.contains("open");
    closeMenus(menu);
    menu.classList.toggle("open", open);
    menu.querySelector(":scope > button").setAttribute("aria-expanded", String(open));
    if (open && focusFirst) {
      var first = menu.querySelector(".menu-list a");
      if (first) first.focus();
    }
  }
  menus.forEach(function (menu) {
    var btn = menu.querySelector(":scope > button");
    if (!btn || !menu.querySelector(".menu-list")) return;
    btn.setAttribute("aria-haspopup", "true");
    btn.setAttribute("aria-expanded", "false");
    btn.addEventListener("click", function () { toggleMenu(menu, false); });
    btn.addEventListener("mouseenter", function () { // slide across open menus, like DOS
      if (menus.some(function (m) { return m !== menu && m.classList.contains("open"); })) toggleMenu(menu, false);
    });
    menu.addEventListener("keydown", function (e) {
      var items = qa(".menu-list a", menu);
      var i = items.indexOf(doc.activeElement);
      if (e.key === "ArrowDown") { e.preventDefault(); (items[i + 1] || items[0]).focus(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); (items[i - 1] || items[items.length - 1]).focus(); }
      else if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        var dropdowns = menus.filter(function (m) { return m.querySelector(".menu-list"); });
        var j = dropdowns.indexOf(menu) + (e.key === "ArrowRight" ? 1 : -1);
        toggleMenu(dropdowns[(j + dropdowns.length) % dropdowns.length], true);
        e.preventDefault();
      }
    });
    qa(".menu-list a", menu).forEach(function (a) { a.addEventListener("click", function () { closeMenus(); }); });
  });

  doc.addEventListener("click", function (e) {
    if (!e.target.closest(".menubar .menu")) closeMenus();
    qa("details.crumb-drop[open]").forEach(function (d) {
      if (!d.contains(e.target) || e.target.closest("a")) d.open = false;
    });
  });

  /* F-keys: an element with data-key="F2" is clicked when F2 is pressed */
  doc.addEventListener("keydown", function (e) {
    if (!/^F\d+$$/.test(e.key) || e.ctrlKey || e.altKey || e.metaKey) return;
    var el = doc.querySelector('[data-key="' + e.key + '"]');
    if (!el) return;
    e.preventDefault();
    var menu = el.closest(".menu");
    if (menu && menu.querySelector(".menu-list")) toggleMenu(menu, true); else el.click();
  });

  /* ================= command palette ================= */
  var MODES = { ">": "Command", "#": "Section", "@": "Page", ":": "Color" };
  var COLORS = ["bg", "surface", "surface2", "border", "fg", "muted", "accent", "accent-alt", "accent-dim",
                "red", "green", "yellow", "blue", "magenta", "cyan"];

  var pal = doc.createElement("div");
  pal.className = "palette";
  pal.setAttribute("role", "dialog");
  pal.setAttribute("aria-modal", "true");
  pal.setAttribute("aria-label", "Command palette");
  pal.innerHTML =
    '<div class="palette-box">' +
    '<label class="palette-input"><input type="text" aria-label="Search" autocomplete="off" spellcheck="false"' +
    ' placeholder="Search everything, or start with  >  #  @  :"></label>' +
    '<ul class="palette-list" role="listbox"></ul>' +
    '<div class="palette-foot">' +
    '<button data-prefix="&gt;"><b>&gt;</b> commands</button><button data-prefix="#"><b>#</b> sections</button>' +
    '<button data-prefix="@"><b>@</b> pages</button><button data-prefix=":"><b>:</b> colors</button>' +
    '<span class="spacer"></span><span>↑↓ ↵ esc</span></div>' +
    "</div>";
  doc.body.appendChild(pal);
  var input = pal.querySelector("input");
  var list = pal.querySelector(".palette-list");
  var shown = [], active = 0, lastFocus = null;

  function gather() {
    var cmds = [], seen = {};
    function add(c) {
      var k = c.group + "|" + c.title + "|" + (c.href || "");
      if (!seen[k]) { seen[k] = 1; cmds.push(c); }
    }
    Ember.commands.forEach(function (c) { add({ title: c.title, group: c.group || "Command", run: c.run, href: c.href }); });
    add({ title: "Toggle terminal", group: "Command", hint: "Ctrl+`", run: function () { Ember.terminal.toggle(); } });
    add({ title: "Toggle circuit background", group: "Command", run: function () { doc.body.classList.toggle("plain"); } });
    add({ title: "Close all tabs", group: "Command", run: function () { tabs = []; saveTabs(); renderTabs(); } });
    add({ title: "Scroll to top", group: "Command", run: function () { scrollTo({ top: 0 }); } });
    add({ title: "Copy page link", group: "Command", run: function () { navigator.clipboard.writeText(location.href); } });
    sections.forEach(function (s) { add({ title: sectionTitle(s), group: "Section", hint: "#" + s.id, href: "#" + s.id }); });
    qa(".menubar a[href], nav a[href], aside a[href]").forEach(function (a) {
      var href = a.getAttribute("href");
      if (a.closest(".demo") || href.charAt(0) === "#") return;
      var t = text(a.firstChild && a.firstChild.nodeType === 3 ? a.firstChild : a).replace(/^F\d+\s*/, "");
      if (t) add({ title: t, group: "Page", hint: href.split("/").pop(), href: href });
    });
    var cs = getComputedStyle(doc.documentElement);
    COLORS.forEach(function (n) {
      var v = cs.getPropertyValue("--" + n).trim();
      if (v) add({ title: "--" + n, group: "Color", hint: v, swatch: v,
                   run: function () { navigator.clipboard.writeText(v); } });
    });
    return cmds;
  }

  // fuzzy match: letters in order; prefix and contiguous runs score higher
  function match(q, s) {
    var ls = s.toLowerCase(), idx = [], pos = 0, score = 0;
    if (!q) return { score: 0, idx: idx };
    var sub = ls.indexOf(q);
    if (sub >= 0) {
      for (var k = 0; k < q.length; k++) idx.push(sub + k);
      return { score: (sub === 0 ? 300 : 200) - sub, idx: idx };
    }
    for (var i = 0; i < q.length; i++) {
      var p = ls.indexOf(q.charAt(i), pos);
      if (p < 0) return null;
      score += idx.length && p === idx[idx.length - 1] + 1 ? 5 : 1;
      idx.push(p);
      pos = p + 1;
    }
    return { score: score, idx: idx };
  }
  function highlight(s, idx) {
    var out = "";
    for (var i = 0; i < s.length; i++) {
      var ch = esc(s.charAt(i));
      out += idx.indexOf(i) >= 0 ? "<mark>" + ch + "</mark>" : ch;
    }
    return out;
  }

  function render() {
    var raw = input.value, mode = MODES[raw.charAt(0)];
    var q = (mode ? raw.slice(1) : raw).trim().toLowerCase();
    qa("[data-prefix]", pal).forEach(function (b) { b.classList.toggle("on", MODES[b.getAttribute("data-prefix")] === mode); });
    shown = gather()
      .filter(function (c) { return mode ? c.group === mode : c.group !== "Color"; })
      .map(function (c) { var m = match(q, c.title); return m && { c: c, m: m }; })
      .filter(Boolean)
      .sort(function (a, b) { return b.m.score - a.m.score; })
      .slice(0, 60);
    active = Math.min(active, Math.max(shown.length - 1, 0));
    list.innerHTML = shown.length ? shown.map(function (r, i) {
      return '<li role="option" data-i="' + i + '"' + (i === active ? ' class="active" aria-selected="true"' : "") + "><span>" +
        (r.c.swatch ? '<i class="palette-sw" style="background:' + esc(r.c.swatch) + '"></i>' : "") +
        highlight(r.c.title, r.m.idx) + "</span><small>" + esc(r.c.hint || r.c.group) + "</small></li>";
    }).join("") : '<li class="palette-empty">No matches</li>';
    var a = list.querySelector(".active");
    if (a) a.scrollIntoView({ block: "nearest" });
  }
  function runItem(i) {
    var r = shown[i];
    if (!r) return;
    closePalette();
    if (r.c.run) r.c.run();
    else if (r.c.href) location.href = r.c.href;
  }
  function openPalette(prefix) {
    lastFocus = doc.activeElement;
    closeMenus();
    pal.classList.add("open");
    input.value = prefix || "";
    active = 0;
    render();
    input.focus();
  }
  function closePalette() {
    pal.classList.remove("open");
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  Ember.palette = { open: openPalette, close: closePalette };

  input.addEventListener("input", function () { active = 0; render(); });
  input.addEventListener("keydown", function (e) {
    var n = Math.max(shown.length, 1);
    if (e.key === "ArrowDown") { active = (active + 1) % n; render(); e.preventDefault(); }
    else if (e.key === "ArrowUp") { active = (active - 1 + n) % n; render(); e.preventDefault(); }
    else if (e.key === "Enter") { runItem(active); e.preventDefault(); }
  });
  list.addEventListener("click", function (e) {
    var li = e.target.closest("li[data-i]");
    if (li) runItem(+li.getAttribute("data-i"));
  });
  pal.addEventListener("click", function (e) {
    var b = e.target.closest("[data-prefix]");
    if (b) { input.value = b.getAttribute("data-prefix"); active = 0; render(); input.focus(); }
    else if (e.target === pal) closePalette();
  });
  qa("[data-palette]").forEach(function (b) {
    b.addEventListener("click", function () { openPalette(b.getAttribute("data-palette") || ""); });
  });
  qa("[data-cc-label]").forEach(function (el) { el.textContent = NAME + " — " + (folder || "home"); });

  /* ================= tabs + breadcrumbs ================= */
  var tabsEl = doc.querySelector("[data-tabs]");
  var crumbsEl = doc.querySelector("[data-crumbs]");
  var tabKey = "ember-tabs:" + location.pathname;
  var tabs = [];
  try { tabs = JSON.parse(localStorage.getItem(tabKey)) || []; } catch (e) { tabs = []; }
  tabs = tabs.filter(function (id) { return doc.getElementById(id); });
  if (!tabs.length && sections[0]) tabs = [sections[0].id];
  var currentId = null;

  function saveTabs() { try { localStorage.setItem(tabKey, JSON.stringify(tabs)); } catch (e) { /* private mode */ } }
  function pin(id) {
    if (!doc.getElementById(id) || tabs.indexOf(id) >= 0) return;
    tabs.push(id);
    if (tabs.length > 10) tabs.shift();
    saveTabs();
    renderTabs();
  }
  function renderTabs() {
    if (!tabsEl) return;
    var ids = tabs.slice(), preview = null;
    if (currentId && ids.indexOf(currentId) < 0) { preview = currentId; ids.push(currentId); }
    tabsEl.innerHTML = ids.map(function (id) {
      return '<a class="tab' + (id === currentId ? " active" : "") + (id === preview ? " preview" : "") +
        '" href="#' + id + '" data-id="' + id + '"' + (id === preview ? ' title="Preview tab: double-click to keep it open"' : "") +
        '><span class="tab-ic">#</span>' + esc(id) + '.md<span class="tab-x" data-close="' + id + '" aria-label="Close ' + esc(id) + '">×</span></a>';
    }).join("");
    var act = tabsEl.querySelector(".active");
    if (act && (act.offsetLeft < tabsEl.scrollLeft || act.offsetLeft + act.offsetWidth > tabsEl.scrollLeft + tabsEl.clientWidth)) {
      tabsEl.scrollLeft = act.offsetLeft - 40;
    }
  }
  if (tabsEl) {
    tabsEl.setAttribute("role", "tablist");
    tabsEl.addEventListener("click", function (e) {
      var x = e.target.closest("[data-close]");
      if (!x) return;
      e.preventDefault();
      tabs = tabs.filter(function (id) { return id !== x.getAttribute("data-close"); });
      saveTabs();
      renderTabs();
    });
    tabsEl.addEventListener("dblclick", function (e) {
      var t = e.target.closest(".tab");
      if (t) pin(t.getAttribute("data-id"));
    });
    tabsEl.addEventListener("auxclick", function (e) { // middle click closes
      var t = e.target.closest(".tab");
      if (!t || e.button !== 1) return;
      e.preventDefault();
      tabs = tabs.filter(function (id) { return id !== t.getAttribute("data-id"); });
      saveTabs();
      renderTabs();
    });
  }
  addEventListener("hashchange", function () {
    var id = location.hash.slice(1), s = doc.getElementById(id);
    pin(id);
    if (s && sections.indexOf(s) >= 0) setCurrent(s);
  });

  function renderCrumbs() {
    if (!crumbsEl || !currentId) return;
    var roots = (crumbsEl.getAttribute("data-crumbs") || NAME).split("/");
    var first = sections[0] ? "#" + sections[0].id : "#";
    var h = roots.map(function (r) { return '<a href="' + first + '">' + esc(r.trim()) + '</a><span class="sep">›</span>'; }).join("");
    var g = groupOf(currentId);
    if (g) {
      h += '<details class="crumb-drop"><summary>' + esc(g.name.toLowerCase()) + '</summary><ul class="menu-list">' +
        g.links.map(function (a) {
          return '<li><a href="' + a.getAttribute("href") + '">' + esc(text(a)) + "</a></li>";
        }).join("") + "</ul></details><span class=\"sep\">›</span>";
    }
    h += '<span class="crumb-cur">' + esc(currentId) + ".md</span>";
    crumbsEl.innerHTML = h;
  }

  /* ================= status bar + current section ================= */
  fill("file", "~/" + parts.slice(-2).join("/"));
  function clock() {
    var d = new Date();
    fill("clock", String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0"));
  }
  clock();
  setInterval(clock, 15000);
  function onScroll() {
    var max = doc.documentElement.scrollHeight - innerHeight, y = scrollY;
    fill("scroll", max <= 0 ? "All" : y <= 0 ? "Top" : y >= max - 2 ? "Bot" : Math.round(y / max * 100) + "%");
    var cur = sections[0];
    sections.forEach(function (s) { if (s.getBoundingClientRect().top < innerHeight / 3) cur = s; });
    if (cur) setCurrent(cur);
  }
  function setCurrent(cur) {
    if (cur.id === currentId) return;
    currentId = cur.id;
    fill("section", sectionTitle(cur));
    qa('aside a[href^="#"]').forEach(function (a) { a.classList.toggle("active", a.getAttribute("href") === "#" + currentId); });
    renderTabs();
    renderCrumbs();
  }
  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", onScroll);
  onScroll();
  renderTabs();

  /* ================= terminal panel ================= */
  var term = doc.createElement("div");
  term.className = "term";
  term.setAttribute("role", "region");
  term.setAttribute("aria-label", "Terminal");
  term.innerHTML =
    '<div class="term-head"><span class="term-tab">TERMINAL</span>' +
    '<span class="term-hint">type <b>help</b> · <b>Tab</b> completes · <b>Ctrl+`</b> toggles</span>' +
    '<button class="term-x" aria-label="Close terminal">×</button></div>' +
    '<div class="term-body"><div class="term-log" aria-live="polite"></div>' +
    '<label class="term-line"><span class="term-prompt"></span>' +
    '<input type="text" aria-label="Terminal input" autocomplete="off" spellcheck="false"></label></div>';
  doc.body.appendChild(term);
  var tbody = term.querySelector(".term-body");
  var tlog = term.querySelector(".term-log");
  var tin = term.querySelector("input");
  var prompt = "guest@" + NAME + ":~/" + (folder || "") + "$$ ";
  term.querySelector(".term-prompt").textContent = prompt;
  var hist = [], hpos = 0, booted = false, started = Date.now();

  function out(html, cls) {
    var d = doc.createElement("div");
    if (cls) d.className = cls;
    d.innerHTML = html;
    tlog.appendChild(d);
    tbody.scrollTop = tbody.scrollHeight;
  }
  function pages() {
    var seen = {}, res = [];
    qa("a[href]").forEach(function (a) {
      var href = a.getAttribute("href");
      if (!/\.html(#.*)?$$/.test(href) || a.closest(".demo")) return;
      var name = href.split("#")[0].split("/").pop();
      if (!seen[name]) { seen[name] = 1; res.push({ name: name, href: href }); }
    });
    return res;
  }
  function find(arg) {
    arg = arg.toLowerCase().replace(/\.(md|html)$$/, "");
    var s = sections.filter(function (x) { return x.id.indexOf(arg) === 0; })[0];
    if (s) return "#" + s.id;
    var p = pages().filter(function (x) { return x.name.toLowerCase().indexOf(arg) === 0; })[0];
    return p ? p.href : null;
  }
  function pad(s, n) { return s + " ".repeat(Math.max(1, n - s.length)); }
  var COMMANDS = {
    help: function () {
      out([
        ["ls", "list sections and pages"], ["cd <name>", "go to a section or page (also: open)"],
        ["cd ..", "go up a folder"], ["pwd", "print current location"], ["colors", "show the palette"],
        ["theme plain|circuit", "switch background"], ["palette", "open the command palette"],
        ["neofetch", "system info"], ["history", "previous commands"], ["date, whoami, echo", "the usual"],
        ["clear", "clear the screen (Ctrl+L)"], ["exit", "close the terminal (Esc)"]
      ].map(function (r) { return '<span class="hi">' + esc(pad(r[0], 22)) + '</span><span class="dim">' + esc(r[1]) + "</span>"; }).join("\n"));
    },
    ls: function () {
      if (sections.length) out('<div class="term-cols">' + sections.map(function (s) { return "<span>" + esc(s.id) + ".md</span>"; }).join("") + "</div>");
      var p = pages();
      if (p.length) out('<div class="term-cols">' + p.map(function (x) { return '<span class="hi">' + esc(x.name) + "</span>"; }).join("") + "</div>");
    },
    cd: function (args) {
      var a = args[0];
      if (!a || a === "~") { location.href = folder === "examples" ? "../index.html" : "#" + (sections[0] ? sections[0].id : ""); return; }
      if (a === "..") {
        if (folder === "examples") location.href = "../index.html";
        else out("already at the top", "dim");
        return;
      }
      var target = find(a);
      if (target) { out("→ " + esc(target), "ok"); location.href = target; }
      else out("cd: no such section or page: " + esc(a), "err");
    },
    pwd: function () { out("/home/guest/" + esc(folder) + (currentId ? "/" + esc(currentId) + ".md" : "")); },
    colors: function () {
      var cs = getComputedStyle(doc.documentElement);
      out(COLORS.map(function (n) {
        var v = cs.getPropertyValue("--" + n).trim();
        return '<span class="term-sw" style="background:' + esc(v) + '"></span>' + esc(pad("--" + n, 14)) + '<span class="dim">' + esc(v) + "</span>";
      }).join("\n"));
    },
    theme: function (args) {
      var m = args[0];
      if (m === "plain") doc.body.classList.add("plain");
      else if (m === "circuit") doc.body.classList.remove("plain");
      else { out("usage: theme plain|circuit", "dim"); return; }
      out("background: " + m, "ok");
    },
    palette: function () { closeTerm(); openPalette(""); },
    neofetch: function () {
      var cs = getComputedStyle(doc.documentElement), sw = "";
      ["accent", "accent-alt", "red", "green", "yellow", "blue", "magenta", "cyan"].forEach(function (n) {
        sw += '<span class="term-sw" style="background:' + cs.getPropertyValue("--" + n).trim() + '"></span>';
      });
      var up = Math.round((Date.now() - started) / 1000);
      var logo = ["┌──────────┐", "│ >_       │", "│          │", "└─┬──────┬─┘", "──┴──────┴──"];
      var info = [
        '<span class="hi">guest@' + NAME + "</span>", "─────────────",
        '<span class="hi">OS</span>      ' + NAME + "OS 1.0", '<span class="hi">Shell</span>   ' + NAME + ".js",
        '<span class="hi">Uptime</span>  ' + up + "s", '<span class="hi">Screen</span>  ' + innerWidth + "×" + innerHeight, sw
      ];
      var lines = [];
      for (var i = 0; i < info.length; i++) lines.push('<span class="hi">' + esc(pad(logo[i] || "", 16)) + "</span>" + info[i]);
      out(lines.join("\n"));
    },
    history: function () { out(hist.map(function (h, i) { return '<span class="dim">' + String(i + 1).padStart(3) + "</span>  " + esc(h); }).join("\n")); },
    date: function () { out(esc(new Date().toString())); },
    whoami: function () { out("guest"); },
    echo: function (args) { out(esc(args.join(" "))); },
    clear: function () { tlog.innerHTML = ""; },
    sudo: function () { out("guest is not in the sudoers file. This incident will be reported.", "err"); },
    rm: function () { out("rm: nice try", "err"); },
    exit: function () { closeTerm(); }
  };
  COMMANDS.open = COMMANDS.goto = COMMANDS.cd;
  COMMANDS.dir = COMMANDS.ls;
  COMMANDS.cls = COMMANDS.clear;

  function exec(line) {
    out('<span class="hi">' + esc(prompt) + "</span>" + esc(line));
    var argv = line.trim().split(/\s+/).filter(Boolean);
    if (!argv.length) return;
    hist.push(line.trim());
    hpos = hist.length;
    var cmd = COMMANDS[argv[0].toLowerCase()];
    if (cmd) cmd(argv.slice(1));
    else out(esc(argv[0]) + ': command not found. Type <span class="hi">help</span>.', "err");
  }
  function complete() {
    var v = tin.value, argv = v.split(" "), last = argv[argv.length - 1].toLowerCase();
    var pool = argv.length === 1 ? Object.keys(COMMANDS)
      : sections.map(function (s) { return s.id; }).concat(pages().map(function (p) { return p.name; }));
    var hits = pool.filter(function (x) { return x.toLowerCase().indexOf(last) === 0; });
    if (hits.length === 1) { argv[argv.length - 1] = hits[0]; tin.value = argv.join(" ") + (argv.length === 1 ? " " : ""); }
    else if (hits.length > 1) {
      out('<span class="hi">' + esc(prompt) + "</span>" + esc(v));
      out('<div class="term-cols">' + hits.map(function (h) { return "<span>" + esc(h) + "</span>"; }).join("") + "</div>");
    }
  }
  tin.addEventListener("keydown", function (e) {
    if (e.key === "Enter") { exec(tin.value); tin.value = ""; }
    else if (e.key === "Tab") { e.preventDefault(); complete(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); if (hpos > 0) tin.value = hist[--hpos]; }
    else if (e.key === "ArrowDown") { e.preventDefault(); hpos = Math.min(hpos + 1, hist.length); tin.value = hist[hpos] || ""; }
    else if (e.key === "l" && e.ctrlKey) { e.preventDefault(); tlog.innerHTML = ""; }
    else if (e.key === "Escape") { closeTerm(); }
  });
  tbody.addEventListener("click", function () { if (!String(getSelection())) tin.focus(); });
  term.querySelector(".term-x").addEventListener("click", function () { closeTerm(); });

  function openTerm() {
    term.classList.add("open");
    doc.body.classList.add("term-open");
    if (!booted) {
      booted = true;
      out('<span class="hi">' + NAME.toUpperCase() + " BIOS v1.0</span>  ·  memory test OK  ·  " + sections.length + " sections found", "dim");
      out('Type <span class="hi">help</span> for commands.', "dim");
    }
    tin.focus();
  }
  function closeTerm() {
    term.classList.remove("open");
    doc.body.classList.remove("term-open");
  }
  Ember.terminal = {
    open: openTerm, close: closeTerm, run: exec,
    toggle: function () { term.classList.contains("open") ? closeTerm() : openTerm(); }
  };
  qa("[data-terminal]").forEach(function (b) { b.addEventListener("click", Ember.terminal.toggle); });

  /* ================= global keys ================= */
  doc.addEventListener("keydown", function (e) {
    var k = e.key.toLowerCase();
    if ((e.ctrlKey || e.metaKey) && k === "k") { e.preventDefault(); pal.classList.contains("open") ? closePalette() : openPalette(""); }
    else if (e.ctrlKey && (e.code === "Backquote" || k === "`")) { e.preventDefault(); Ember.terminal.toggle(); }
    else if (k === "/" && !typing(e) && !pal.classList.contains("open")) { e.preventDefault(); openPalette(""); }
    else if (e.key === "Escape") { if (pal.classList.contains("open")) closePalette(); else closeMenus(); }
  });
})();
