const prompt = document.querySelector("#give-to-ai");
if (prompt) {
  const field = prompt.querySelector("textarea");
  const copy = prompt.querySelector("[data-copy-prompt]");
  const status = prompt.querySelector("[data-copy-status]");
  const openPrompt = () => { prompt.open = true; };
  document.querySelector("[data-open-prompt]").addEventListener("click", openPrompt);
  if (location.hash === "#give-to-ai") openPrompt();
  copy.hidden = false;
  copy.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(field.value);
      status.textContent = "Copied.";
    } catch {
      field.focus();
      field.select();
      status.textContent = "Press Ctrl+C or Command+C to copy.";
    }
  });
}
