let dragged;
document.querySelectorAll("[data-task][draggable]").forEach(card => card.addEventListener("dragstart", e => { dragged = card; e.dataTransfer.setData("text/plain", card.dataset.task); }));
document.querySelectorAll("[data-status]").forEach(column => {
 column.addEventListener("dragover", e => { if (dragged) e.preventDefault(); });
 column.addEventListener("drop", e => {
  e.preventDefault(); if (!dragged) return;
  const form = dragged.querySelector("form"); if (!form) return;
  form.elements.status.value = column.dataset.status;
  const before = document.createElement("input"); before.type="hidden"; before.name="before"; before.value=e.target.closest("[data-task]")?.dataset.task || ""; form.append(before); form.submit();
 });
});
document.documentElement.classList.add("js");
document.querySelectorAll(".card-foot select").forEach(select => select.addEventListener("change", () => select.form.submit()));
