/* Top 100 mock test engine: timer, question palette, +1 / -1/3 marking, review with explanations. */
(function () {
  "use strict";
  var M = window.MOCK;
  var root = document.getElementById("mock");
  if (!M || !root) return;
  var Q = M.questions, N = Q.length, L = "ABCD";
  var KEY = "mock-" + M.id;
  var st = load() || { ans: Array(N).fill(-1), mark: Array(N).fill(false), cur: 0, left: N * 60, done: false, started: false, instant: false };
  var timer = null;

  function load() { try { var s = JSON.parse(localStorage.getItem(KEY)); return s && s.ans && s.ans.length === N ? s : null; } catch (e) { return null; } }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function rich(s) { return esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>"); }
  function stem(q) {
    var h = "<p>" + rich(q.q) + "</p>";
    if (q.items && q.items.length) h += '<ol class="mk-items">' + q.items.map(function (x) { return "<li>" + rich(x) + "</li>"; }).join("") + "</ol>";
    if (q.tail) h += "<p>" + rich(q.tail) + "</p>";
    return h;
  }
  function fmt(t) { var m = Math.floor(t / 60), s = t % 60; return m + ":" + (s < 10 ? "0" : "") + s; }
  function score() {
    var c = 0, w = 0, u = 0;
    st.ans.forEach(function (a, i) { if (a < 0) u++; else if (a === Q[i].k) c++; else w++; });
    return { c: c, w: w, u: u, s: Math.round((c - w / 3) * 100) / 100 };
  }

  function start() {
    root.innerHTML =
      '<div class="mk-start study-card">' +
      "<h2>Before you start</h2><ul>" +
      "<li><b>" + N + " questions</b>, 4 options each, APPSC Group-I Prelims level.</li>" +
      "<li><b>Time:</b> " + N + " minutes (1 minute a question, as in the real paper). The test submits itself when time runs out.</li>" +
      "<li><b>Marking:</b> +1 for a right answer, <b>&minus;1/3</b> for a wrong one, 0 if left blank (APPSC rule).</li>" +
      "<li>After you submit, every question shows the answer, a short explanation and <b>why each of the other three options is wrong</b>.</li>" +
      "<li>Your progress is saved in this browser, so you can close the page and come back.</li></ul>" +
      '<label class="mk-check"><input type="checkbox" id="mk-instant"> Practice mode: show the answer straight after each question (no timer)</label>' +
      '<div class="mk-row"><button class="primary-button" id="mk-go">Start test</button></div></div>';
    document.getElementById("mk-go").onclick = function () {
      st.instant = document.getElementById("mk-instant").checked;
      st.started = true; save(); test();
    };
  }

  function test() {
    root.innerHTML =
      '<div class="mk-bar"><span class="mk-prog"></span><span class="mk-time" aria-live="off"></span><button class="ghost-dark" id="mk-sub">Submit test</button></div>' +
      '<div class="mk-layout"><section class="mk-q study-card"></section><aside class="mk-pal"><h3>Questions</h3><div class="mk-grid"></div>' +
      '<p class="mk-legend"><span class="k a"></span>answered <span class="k m"></span>marked <span class="k"></span>not answered</p></aside></div>';
    document.getElementById("mk-sub").onclick = function () {
      var s = score();
      if (confirm("Submit now? You have answered " + (N - s.u) + " of " + N + " questions.")) finish();
    };
    if (!st.instant) {
      timer = setInterval(function () {
        st.left--; if (st.left % 5 === 0) save();
        paintTime();
        if (st.left <= 0) finish();
      }, 1000);
    }
    show();
  }

  function paintTime() {
    var t = root.querySelector(".mk-time");
    if (!t) return;
    t.textContent = st.instant ? "Practice mode" : "Time left " + fmt(Math.max(0, st.left));
    t.classList.toggle("low", !st.instant && st.left < 300);
  }

  function show() {
    var i = st.cur, q = Q[i], a = st.ans[i];
    var reveal = st.instant && a >= 0;
    var h = '<p class="mk-num">Question ' + (i + 1) + " of " + N + (q.topic ? ' <span class="mk-topic">' + esc(q.topic) + "</span>" : "") + "</p>" + stem(q) + '<div class="mk-opts">';
    q.o.forEach(function (op, j) {
      var cls = "mk-opt" + (a === j ? " sel" : "");
      if (reveal) cls += j === q.k ? " right" : (a === j ? " wrong" : "");
      h += '<button class="' + cls + '" data-j="' + j + '"' + (reveal ? " disabled" : "") + '><span class="mk-l">' + L[j] + "</span><span>" + rich(op) + "</span></button>";
    });
    h += "</div>";
    if (reveal) h += explain(q, a);
    h += '<div class="mk-nav"><button class="ghost-dark" id="mk-prev"' + (i ? "" : " disabled") + '>&larr; Previous</button>' +
      '<button class="ghost-dark" id="mk-mark">' + (st.mark[i] ? "Unmark" : "Mark for review") + "</button>" +
      (a >= 0 && !st.instant ? '<button class="ghost-dark" id="mk-clear">Clear answer</button>' : "") +
      '<button class="primary-button" id="mk-next">' + (i < N - 1 ? "Next &rarr;" : "Finish") + "</button></div>";
    root.querySelector(".mk-q").innerHTML = h;
    root.querySelectorAll(".mk-opt").forEach(function (b) {
      b.onclick = function () { st.ans[i] = +b.dataset.j; save(); show(); };
    });
    document.getElementById("mk-prev").onclick = function () { go(i - 1); };
    document.getElementById("mk-next").onclick = function () {
      if (i < N - 1) go(i + 1); else document.getElementById("mk-sub").click();
    };
    document.getElementById("mk-mark").onclick = function () { st.mark[i] = !st.mark[i]; save(); show(); };
    var c = document.getElementById("mk-clear"); if (c) c.onclick = function () { st.ans[i] = -1; save(); show(); };
    palette(); paintTime();
    var s = score();
    root.querySelector(".mk-prog").textContent = "Answered " + (N - s.u) + " / " + N;
  }

  function go(i) { st.cur = Math.max(0, Math.min(N - 1, i)); save(); show(); root.scrollIntoView({ block: "start" }); }

  function palette() {
    var g = root.querySelector(".mk-grid"), h = "";
    for (var i = 0; i < N; i++) {
      var c = "mk-p" + (st.ans[i] >= 0 ? " a" : "") + (st.mark[i] ? " m" : "") + (i === st.cur ? " cur" : "");
      if (st.instant && st.ans[i] >= 0) c += st.ans[i] === Q[i].k ? " ok" : " bad";
      h += '<button class="' + c + '" data-i="' + i + '">' + (i + 1) + "</button>";
    }
    g.innerHTML = h;
    g.querySelectorAll("button").forEach(function (b) { b.onclick = function () { go(+b.dataset.i); }; });
  }

  function explain(q, a) {
    var h = '<div class="mk-exp"><p class="mk-verdict ' + (a === q.k ? "ok" : a < 0 ? "skip" : "bad") + '">' +
      (a < 0 ? "Not answered." : a === q.k ? "Correct." : "Wrong: you chose " + L[a] + ".") +
      " Answer: <b>" + L[q.k] + "</b></p><p>" + rich(q.e) + '</p><ul class="mk-why">';
    q.o.forEach(function (op, j) {
      if (j !== q.k) h += "<li><b>" + L[j] + " is wrong:</b> " + rich(q.w[j] || "") + "</li>";
    });
    return h + "</ul></div>";
  }

  function finish() {
    if (timer) clearInterval(timer);
    st.done = true; save();
    var s = score(), pct = Math.round(s.s / N * 100);
    var h = '<div class="mk-result study-card"><h2>Your result</h2><div class="mk-stats">' +
      "<div><b>" + s.s + "</b><span>score out of " + N + "</span></div>" +
      '<div class="ok"><b>' + s.c + "</b><span>correct</span></div>" +
      '<div class="bad"><b>' + s.w + "</b><span>wrong (&minus;" + (Math.round(s.w / 3 * 100) / 100) + ")</span></div>" +
      "<div><b>" + s.u + "</b><span>not answered</span></div></div>" +
      '<p class="mk-note">' + (pct >= 60 ? "Strong score: keep revising the wrong ones below." : pct >= 40 ? "Fair score. Read the explanations for every wrong answer and revise those chapters." : "Read every explanation below, then revisit the chapters and try again.") +
      ' Tip: with 1/3 negative marking, answer when you can rule out two options.</p>' +
      '<div class="mk-row"><button class="primary-button" id="mk-again">Take the test again</button>' +
      '<label class="mk-check"><input type="checkbox" id="mk-onlywrong"> Show only wrong and unanswered</label></div></div><div class="mk-review"></div>';
    root.innerHTML = h;
    document.getElementById("mk-again").onclick = function () {
      if (!confirm("Clear your answers and start again?")) return;
      try { localStorage.removeItem(KEY); } catch (e) {}
      st = { ans: Array(N).fill(-1), mark: Array(N).fill(false), cur: 0, left: N * 60, done: false, started: false, instant: false };
      start(); root.scrollIntoView();
    };
    var ow = document.getElementById("mk-onlywrong");
    ow.onchange = review; review();
    root.scrollIntoView({ block: "start" });
  }

  function review() {
    var only = document.getElementById("mk-onlywrong").checked, h = "";
    Q.forEach(function (q, i) {
      var a = st.ans[i];
      if (only && a === q.k) return;
      h += '<article class="mk-rq study-card"><p class="mk-num">Question ' + (i + 1) + (q.topic ? ' <span class="mk-topic">' + esc(q.topic) + "</span>" : "") + "</p>" + stem(q) + '<ol class="mk-ropts">';
      q.o.forEach(function (op, j) {
        h += '<li class="' + (j === q.k ? "right" : a === j ? "wrong" : "") + '"><span class="mk-l">' + L[j] + "</span> " + rich(op) + "</li>";
      });
      h += "</ol>" + explain(q, a) + "</article>";
    });
    root.querySelector(".mk-review").innerHTML = h || "<p>No wrong answers. Excellent!</p>";
  }

  if (st.done) finish(); else if (st.started) test(); else start();
})();
