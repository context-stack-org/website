const normalize = value => value.toLocaleLowerCase().trim();

for (const search of document.querySelectorAll(".docs-search")) {
  search.disabled = false;
  const find = search.closest(".docs-find");
  const sidebar = search.closest("nav");
  const mobile = document.querySelector(".docs-mobile nav");
  const breakpoint = matchMedia("(max-width: 760px)");
  const updateSearch = () => {
    const sections = document.querySelectorAll(".docs-sidebar section, .docs-mobile section");
    const status = find.querySelector(".docs-search-status");
    const query = normalize(search.value);
    let count = 0;
    for (const section of sections) {
      const entries = [...section.querySelectorAll("[data-page-link]")];
      for (const entry of entries) {
        entry.hidden = !normalize(entry.textContent).includes(query);
        if (!entry.hidden && section.closest("nav") === find.parentElement) count++;
      }
      section.hidden = entries.every(entry => entry.hidden);
    }
    status.textContent = query ? `${count} matching pages and links` : "";
  };
  const moveSearch = () => {
    if (breakpoint.matches) mobile.prepend(find);
    else sidebar.querySelector(".docs-index").after(find);
    updateSearch();
  };
  search.addEventListener("input", updateSearch);
  breakpoint.addEventListener("change", moveSearch);
  moveSearch();
}

const reading = document.querySelector(".docs-reading");
if (navigator.clipboard && reading) {
  const status = reading.querySelector(".docs-status");
  const actions = [
    ["[data-copy-page]", async () => {
      const source = await fetch(reading.dataset.markdown);
      if (!source.ok) throw new Error("Cannot read page text");
      return source.text();
    }, "Page copied."],
    ["[data-copy-mcp]", () => reading.dataset.mcp, "MCP address copied."],
  ];
  for (const [selector, getText, success] of actions) {
    const button = reading.querySelector(selector);
    button.hidden = false;
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(await getText());
        status.textContent = success;
      } catch {
        status.textContent = "Copy failed. You can open View as text and copy from there.";
      }
    });
  }
}
