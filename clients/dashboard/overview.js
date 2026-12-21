// The service has already applied authorization and ordering. These controls
// narrow the displayed set without adding a site or changing the totals.
export function groupLabel(group) {
  return ["Clear","Underperformance","Meter check","Pending"][group] ?? "Unknown";
}

export function visible(selected, group) {
  return selected === "all" || selected === String(group);
}

export function mount(root) {
  const panel = root.querySelector("#choose");
  const cards = [...root.querySelectorAll("article")];
  const status = root.querySelector("#shown");
  const buttons = [...panel.querySelectorAll("button")];
  const apply = selected => {
    let count = 0;
    for (const card of cards) {
      card.hidden = !visible(selected, card.dataset.group);
      if (!card.hidden) count++;
    }
    for (const button of buttons) {
      button.setAttribute("aria-pressed", String(selected === button.value));
    }
    status.textContent = count+" of "+cards.length+" sites shown";
  };
  for (const button of buttons) {
    if (button.value !== "all") button.textContent = groupLabel(Number(button.value));
    button.onclick = () => apply(button.value);
  }
  apply("all");
  panel.hidden = false;
}
