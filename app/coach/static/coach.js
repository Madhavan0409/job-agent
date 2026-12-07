/* Interview Coach UI behaviour: progressive enhancement only. */
(function () {
  "use strict";

  // Live countdown for timed interviews.
  document.querySelectorAll("[data-countdown]").forEach(function (node) {
    var remaining = parseInt(node.getAttribute("data-countdown"), 10);
    if (!Number.isFinite(remaining) || remaining <= 0) return;
    function tick() {
      if (remaining <= 0) {
        node.textContent = "00:00";
        node.classList.add("low");
        return;
      }
      var m = Math.floor(remaining / 60);
      var s = remaining % 60;
      node.textContent = String(m).padStart(2, "0") + ":" + String(s).padStart(2, "0");
      node.classList.toggle("low", remaining < 120);
      remaining -= 1;
      window.setTimeout(tick, 1000);
    }
    tick();
  });

  // Tab inserts two spaces in the code editor instead of moving focus.
  document.querySelectorAll("textarea.code-input").forEach(function (area) {
    area.addEventListener("keydown", function (event) {
      if (event.key !== "Tab") return;
      event.preventDefault();
      var start = area.selectionStart;
      var end = area.selectionEnd;
      area.value = area.value.slice(0, start) + "  " + area.value.slice(end);
      area.selectionStart = area.selectionEnd = start + 2;
    });
  });

  // Warn before leaving a timed interview with unsaved text.
  var answer = document.querySelector("textarea[name='answer']");
  if (answer) {
    var dirty = false;
    answer.addEventListener("input", function () { dirty = true; });
    window.addEventListener("beforeunload", function (event) {
      if (!dirty || !answer.value.trim()) return;
      event.preventDefault();
      event.returnValue = "";
    });
    var form = answer.closest("form");
    if (form) form.addEventListener("submit", function () { dirty = false; });
  }

  // Character counter on answer boxes.
  document.querySelectorAll("[data-counter-for]").forEach(function (node) {
    var target = document.getElementById(node.getAttribute("data-counter-for"));
    if (!target) return;
    function update() {
      node.textContent = target.value.trim().length + " characters";
    }
    target.addEventListener("input", update);
    update();
  });

  // Collapse the "reveal solution" details when printing.
  window.addEventListener("beforeprint", function () {
    document.querySelectorAll("details").forEach(function (node) {
      node.setAttribute("open", "open");
    });
  });
})();
