// Links and selectable text work without clipboard access or JavaScript.
document.documentElement.classList.add("js");
const statusLine = document.getElementById("status");
let hide;
function announce(message) {
  statusLine.textContent = message;
  clearTimeout(hide);
  hide = setTimeout(() => { statusLine.textContent = ""; }, 3400);
}
document.addEventListener("click", async event => {
  const button = event.target.closest("button[data-copy]");
  if (!button) return;
  const field = document.getElementById(button.dataset.copy);
  const value = (field.value || field.textContent).trim();
  try {
    await navigator.clipboard.writeText(value);
    announce(field.id === "url" ? "Companion URL copied" : "Prompt copied");
  } catch {
    field.scrollIntoView({block: "center"});
    if (field.select) {
      field.focus();
      field.select();
    } else {
      const range = document.createRange();
      range.selectNodeContents(field);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
    }
    announce("Text selected. Use Copy on your device.");
  }
});

if ("ResizeObserver" in window) {
  const sizeTables = new ResizeObserver(entries => {
    for (const {target} of entries) {
      target.classList.toggle("wide", target.scrollWidth > target.clientWidth);
    }
  });
  document.querySelectorAll(".scroll").forEach(table => sizeTables.observe(table));
}
