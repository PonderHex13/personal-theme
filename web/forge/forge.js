/* Forge — optional behaviour for the kit. No dependencies.
   Include with <script src="forge.js" defer></script>.
   - Menu bar (shortcut keys, dropdowns)        .menubar / [data-key]
   - Command palette, top center (Ctrl+K, /)  [data-palette]
   - Editor tabs + breadcrumbs                [data-tabs] / [data-crumbs]
   - Status bar fields                        [data-sb]
   - Drawer (side panel on small screens)     .drawer-toggle[aria-controls]   */
(function () {
  "use strict";

  var Forge = window.Forge = window.Forge || {};
  Forge.commands = Forge.commands || []; // add your own: {title, group, run}
  var NAME = "forge";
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
    var box = a.closest("details");
    if (box && box.querySelector("h4")) return { name: text(box.querySelector("h4")), links: qa(":scope > a", box) };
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
    btn.addEventListener("mouseenter", function () { // slide across open menus, like a desktop menu bar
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
    if (!/^F\d+$/.test(e.key) || e.ctrlKey || e.altKey || e.metaKey) return;
    var el = doc.querySelector('[data-key="' + e.key + '"]');
    if (!el) return;
    e.preventDefault();
    var menu = el.closest(".menu");
    if (menu && menu.querySelector(".menu-list")) toggleMenu(menu, true); else el.click();
  });

  /* ================= command palette ================= */
  var MODES = { ">": "Command", "#": "Section", "@": "Page", ":": "Color" };
  var COLORS = ["bg", "surface", "border", "fg", "accent", "accent-alt",
                "red", "green", "yellow", "blue", "link-hover", "selection", "border-control", "fg2"];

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
    Forge.commands.forEach(function (c) { add({ title: c.title, group: c.group || "Command", run: c.run, href: c.href }); });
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
  Forge.palette = { open: openPalette, close: closePalette };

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
  var tabKey = "forge-tabs:" + location.pathname;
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
  function onScroll() {
    var max = doc.documentElement.scrollHeight - innerHeight, y = scrollY;
    fill("scroll", max <= 0 || y >= max - 2 ? "100%" : Math.round(Math.max(0, y) / max * 100) + "%");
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

  /* ================= drawer ================= */
  var drawers = [];
  function setDrawer(btn, panel, open) {
    panel.classList.toggle("open", open);
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) { var first = panel.querySelector("a, button, summary"); if (first) first.focus({ preventScroll: true }); }
  }
  function closeDrawers(refocus) {
    drawers.forEach(function (d) {
      if (!d.panel.classList.contains("open")) return;
      setDrawer(d.btn, d.panel, false);
      if (refocus) d.btn.focus();
    });
  }
  qa(".drawer-toggle[aria-controls]").forEach(function (btn) {
    var panel = doc.getElementById(btn.getAttribute("aria-controls"));
    if (!panel) return;
    drawers.push({ btn: btn, panel: panel });
    btn.setAttribute("aria-expanded", "false");
    btn.addEventListener("click", function (e) { e.stopPropagation(); setDrawer(btn, panel, !panel.classList.contains("open")); });
    panel.addEventListener("click", function (e) { if (e.target.closest("a[href]")) setDrawer(btn, panel, false); });
  });
  doc.addEventListener("click", function (e) {
    drawers.forEach(function (d) { if (d.panel.classList.contains("open") && !d.panel.contains(e.target)) setDrawer(d.btn, d.panel, false); });
  });

  /* ================= global keys ================= */
  doc.addEventListener("keydown", function (e) {
    var k = e.key.toLowerCase();
    if ((e.ctrlKey || e.metaKey) && k === "k") { e.preventDefault(); pal.classList.contains("open") ? closePalette() : openPalette(""); }
    else if (k === "/" && !typing(e) && !pal.classList.contains("open")) { e.preventDefault(); openPalette(""); }
    else if (e.key === "Escape") { if (pal.classList.contains("open")) closePalette(); else { closeMenus(); closeDrawers(true); } }
  });
})();
