// Small, dependency-free dashboard helpers.
document.addEventListener("click", async (event) => {
  const target = event.target.closest("[data-copy]");
  if (!target) return;
  event.preventDefault();
  const value = target.getAttribute("data-copy");
  try {
    await navigator.clipboard.writeText(value);
    const original = target.textContent;
    target.textContent = "Copied";
    setTimeout(() => (target.textContent = original), 1200);
  } catch (error) {
    window.prompt("Copy this value:", value);
  }
});

document.addEventListener("submit", (event) => {
  const form = event.target;
  const message = form.getAttribute("data-confirm");
  if (message && !window.confirm(message)) {
    event.preventDefault();
  }
});

// Install as an app (PWA) where the browser supports it. Static assets only
// are cached; see /static/sw.js for the privacy rule.
if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/sw.js").catch(() => {});
  });
}

