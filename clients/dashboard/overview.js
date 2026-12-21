// The service has already applied authorization and ordering. These controls
// narrow the displayed set without adding a site or changing the totals.
export function groupLabel(group) {
  return ["Clear","Underperformance","Meter check","Pending"][group] ?? "Unknown";
}

export function visible(selected, group) {
  return selected === "all" || selected === String(group);
}

// Cropping the regional map keeps the site links large on small screens.
// Hide only background labels that would be clipped or overlap a control.
function fitLabels(map) {
  const box = map.getBoundingClientRect();
  const taken = [...map.querySelectorAll(".marker, .north, .locator")].map(el => el.getBoundingClientRect());
  for (const label of map.querySelectorAll(".places g, .regions text")) {
    const rect = label.getBoundingClientRect();
    const clipped = rect.left < box.left+6 || rect.right > box.right-6 ||
      rect.top < box.top+6 || rect.bottom > box.bottom-6;
    const obscured = clipped || taken.some(other =>
      rect.left < other.right+3 && rect.right > other.left-3 &&
      rect.top < other.bottom+3 && rect.bottom > other.top-3);
    label.classList.toggle("obscured", obscured);
    if (!obscured) taken.push(rect);
  }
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
  const map = root.querySelector(".site-map");
  if (map) {
    fitLabels(map);
    new ResizeObserver(() => fitLabels(map)).observe(map);
  }
  // Reveal the destination before the browser follows its native fragment link.
  for (const link of root.querySelectorAll(".marker")) {
    link.addEventListener("click", () => {
      const target = root.getElementById(link.getAttribute("href").slice(1));
      if (target?.hidden) apply("all");
      const coverage = target?.closest(".coverage");
      if (coverage) coverage.open = true;
    });
  }
  apply("all");
  panel.hidden = false;
}
