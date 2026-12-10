// Code map: labels each data cell of the stacked tables with its column header,
// so the narrow layout can show it (CSS reads data-l). In a file of its own:
// the CSP forbids inline scripts.
for (const cell of document.querySelectorAll(".stack td:not([data-l])")) {
  let index = 0;
  let previous = cell;
  while ((previous = previous.previousElementSibling)) index += previous.colSpan;
  cell.dataset.l = cell.closest("table").rows[0].cells[index]?.textContent || "";
}
