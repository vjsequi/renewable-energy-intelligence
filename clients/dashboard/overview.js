// The service owns authorization, ordered investigations and all scoped totals.
export function groupLabel(group) {
  return ["Clear","Underperformance","Meter check","Pending","Wind planning"][group] ?? "Unknown";
}

export function visible(selected, group) {
  return selected === "all" || selected === String(group);
}

// Fit the authorized coordinates to the actual display. Cap magnification
// for single and coincident sites so the surrounding area stays recognizable.
export function projectSites(coords, width, height) {
  const lat = coords.map(([y]) => y), lon = coords.map(([,x]) => x);
  const north = Math.max(...lat), south = Math.min(...lat);
  const west = Math.min(...lon), east = Math.max(...lon);
  const middle = (north + south) / 2, meridian = (west + east) / 2;
  const ratio = Math.cos(middle * Math.PI / 180);
  const dy = Math.min(425, (height-84) / (north-south), (width-64) / ((east-west)*ratio));
  const dx = dy * ratio;
  const project = ([y,x]) => [width/2 + (x-meridian)*dx, height/2 + (middle-y)*dy];
  return {north,south,west,east,dx,dy,project,points:coords.map(project)};
}

// Coalesce overlapping tap targets, retaining a distinct destination per site.
export function groupPins(points) {
  const groups = [];
  points.forEach(([x,y], i) => {
    const members = [i];
    for (;;) {
      const match = groups.findIndex(g => Math.abs(x-g.x)<44 && Math.abs(y-g.y)<44);
      if (match < 0) break;
      const [other] = groups.splice(match,1);
      const weight = other.members.length / (other.members.length + members.length);
      x += (other.x-x)*weight;
      y += (other.y-y)*weight;
      members.push(...other.members);
    }
    groups.push({x,y,members:members.sort((a,b) => a-b)});
  });
  return groups;
}

const coordinates = el => [Number(el.dataset.lat),Number(el.dataset.lon)];
const overlaps = (a,b) => a.left < b.right+3 && a.right > b.left-3 &&
  a.top < b.bottom+3 && a.bottom > b.top-3;

function drawBase(map, frame, width, height) {
  const {north,south,east,west,dx,dy,project} = frame;
  const [x,y] = project([0,0]);
  const terrain = map.querySelector(".terrain");
  terrain.setAttribute("transform", `translate(${x} ${y}) scale(${dx} ${-dy})`);
  // The regional illustration has a limited extent. Use the national
  // boundaries when fitting a wider or more distant portfolio.
  const regional = x-12*dx <= 0 && x-3*dx >= width && y-45*dy <= 0 && y-40*dy >= height;
  terrain.classList.toggle("national", !regional);
  map.classList.toggle("wide-area", north-south > 5 || east-west > 8);
  // Fade the edges of the cropped illustration on very wide screens.
  const [left,top] = project([48,-14]), [right,bottom] = project([30,12]);
  map.querySelector(".region").style.maskImage =
    `linear-gradient(to right,transparent ${left}px,black ${left+48}px,black ${right-48}px,transparent ${right}px),`+
    `linear-gradient(transparent ${top}px,black ${top+26}px,black ${bottom-26}px,transparent ${bottom}px)`;
  for (const label of map.querySelectorAll(".region [data-lat]")) {
    const [u,v] = project(coordinates(label));
    label.setAttribute("transform", `translate(${u} ${v})`);
  }
  const extent = map.querySelector(".extent");
  const w = Math.max(14, (east-west)*12+6), h = Math.max(14, (north-south)*16+6);
  extent.setAttribute("x", 123+(east+west)*6-w/2);
  extent.setAttribute("y", 710-(north+south)*8-h/2);
  extent.setAttribute("width", w);
  extent.setAttribute("height", h);
}

function placeMarkers(groups, markers, width, createCluster) {
  const occupied = groups.map(({x,y}) => ({left:x-20,right:x+20,top:y-21,bottom:y+21}));
  for (const {x,y,members} of groups) {
    const el = members.length === 1 ? markers[members[0]] : createCluster(members);
    el.style.left = x+"px";
    el.style.top = y+"px";
    if (members.length > 1) continue;

    // Prefer a label on the right, but flip at edges and avoid nearby pins.
    const tag = el.querySelector(".tag");
    tag.hidden = false;
    tag.style.maxWidth = "";
    const needed = tag.getBoundingClientRect().width;
    let left = x-22, right = width-x-22;
    for (const box of occupied) {
      if (box.top > y+20 || box.bottom < y-20) continue;
      if (box.left > x) right = Math.min(right, box.left-x-20);
      if (box.right < x) left = Math.min(left, x-box.right-20);
    }
    const flip = right-5 < needed && left > right;
    const available = (flip ? left : right) - 5;
    el.classList.toggle("flip", flip);
    if (available < 64) {
      tag.hidden = true;
      continue;
    }
    tag.style.maxWidth = available+"px";
    const length = Math.min(needed, available);
    const start = flip ? x-length-22 : x+22;
    occupied.push({left:start,right:start+length,top:y-20,bottom:y+20});
  }
}

function fitLabels(map) {
  const box = map.getBoundingClientRect();
  const taken = [...map.querySelectorAll(".pins > :not([hidden]), .pins .marker:not([hidden]) .tag:not([hidden])")]
    .map(el => el.getBoundingClientRect());
  for (const label of map.querySelectorAll(".locator, .north, .places g, .regions text")) {
    const rect = label.getBoundingClientRect();
    const clipped = rect.left < box.left+5 || rect.right > box.right-5 ||
      rect.top < box.top+5 || rect.bottom > box.bottom-5;
    const obscured = clipped || taken.some(other => overlaps(rect,other));
    label.classList.toggle("obscured", obscured);
    if (!obscured) taken.push(rect);
  }
}

function mountMap(map) {
  const pins = map.querySelector(".pins");
  const markers = [...pins.querySelectorAll(".marker")];
  const tip = map.querySelector(".map-popover");
  const list = map.querySelector(".map-list");
  const close = list.querySelector("button");
  let active;
  function dismiss(restore = true) {
    tip.hidden = true;
    if (active) {
      list.hidden = true;
      active.setAttribute("aria-expanded","false");
      if (restore) active.focus({preventScroll:true});
      active = null;
    }
  }

  function cluster(members, visibleMarkers) {
    const button = document.createElement("button");
    button.className = "cluster";
    button.type = "button";
    button.textContent = members.length;
    button.setAttribute("aria-label", `Choose from ${members.length} nearby sites`);
    button.setAttribute("aria-controls", list.id);
    button.setAttribute("aria-expanded","false");
    for (const i of members) visibleMarkers[i].hidden = true;
    const first = members.slice(0,2).map(i => nameOf(visibleMarkers[i])).join(", ");
    const more = members.length > 2 ? " and "+(members.length-2)+" more" : "";
    onPreview(button, () => {
      preview(button, members.length+" nearby sites", first+more, "Select to choose a site");
    });
    button.onclick = () => {
      const reopen = active !== button;
      dismiss();
      if (!reopen) return;
      active = button;
      button.setAttribute("aria-expanded","true");
      for (const link of list.querySelectorAll(".marker")) {
        link.hidden = true;
        pins.append(link);
      }
      for (const i of members) {
        const link = visibleMarkers[i];
        list.append(link);
        link.hidden = link.querySelector(".tag").hidden = false;
        link.querySelector(".tag").style.maxWidth = "";
      }
      list.hidden = false;
      list.scrollTop = 0;
      close.focus({preventScroll:true});
    };
    pins.append(button);
    return button;
  }
  close.onclick = () => dismiss();
  list.addEventListener("focusout", event => {
    if (event.relatedTarget && !list.contains(event.relatedTarget) && event.relatedTarget !== active) {
      dismiss(false);
    }
  });
  map.ownerDocument.addEventListener("keydown", event => {
    if (event.key === "Escape") dismiss();
  });

  function nameOf(link) {
    return link.querySelector("b").textContent+" · "+link.querySelector("small").textContent;
  }
  function preview(link, title, reading, subtitle) {
    if (active) return;
    tip.querySelector("b").textContent = title;
    tip.querySelector("span").textContent = reading;
    tip.querySelector("small").textContent = subtitle;
    tip.hidden = false;
    const x = link.offsetLeft, y = link.offsetTop;
    tip.style.left = Math.max(6, Math.min(x-tip.offsetWidth/2,map.clientWidth-tip.offsetWidth-6))+"px";
    const top = y >= tip.offsetHeight+32 ? y-tip.offsetHeight-26 : y+26;
    tip.style.top = Math.min(top,map.clientHeight-tip.offsetHeight-6)+"px";
  }
  function onPreview(link, show) {
    link.addEventListener("mouseenter", show);
    link.addEventListener("focus", show);
    link.addEventListener("mouseleave", () => {tip.hidden = true;});
    link.addEventListener("blur", () => {tip.hidden = true;});
  }
  for (const link of markers) {
    onPreview(link, () => {
      const state = link.getAttribute("href").startsWith("#coverage-") ?
        "Site coverage" : groupLabel(Number(link.dataset.group));
      preview(link, nameOf(link), link.querySelector(".pin-reading").textContent,
        state+" · ≈ "+link.dataset.distance+" km from town centre");
    });
    link.addEventListener("click", () => dismiss(false));
  }

  let technology = "all";
  function layout() {
    const width = map.clientWidth, height = map.clientHeight;
    if (!width || !height) return;
    dismiss(false);
    pins.replaceChildren(...markers);
    // Fit once per authorized extent. Filter before clustering so a hidden
    // neighbour cannot inflate the count or appear in the chooser.
    for (const link of markers) {
      link.hidden = technology !== "all" && link.dataset.tech !== technology;
    }
    const shown = markers.filter(link => !link.hidden);
    const frame = projectSites(markers.map(coordinates),width,height);
    drawBase(map,frame,width,height);
    const points = shown.map(link => frame.project(coordinates(link)));
    placeMarkers(groupPins(points), shown, width, members => cluster(members, shown));
    fitLabels(map);
  }
  map.classList.toggle("many", markers.length > 4);
  map.classList.add("ready");
  layout();
  new ResizeObserver(layout).observe(map);
  return value => {
    technology = value;
    layout();
  };
}

export function mountFilters(root, filterMap) {
  const buttons = [...root.querySelectorAll(".tech-filter button")];
  const blocks = root.querySelectorAll("[data-view]");
  const select = tech => {
    if (!buttons.some(b => b.value === tech)) return;
    for (const button of buttons) {
      button.setAttribute("aria-pressed", String(button.value === tech));
    }
    for (const block of blocks) {
      block.hidden = !block.dataset.view.split(" ").includes(tech);
    }
    filterMap(tech);
  };
  for (const nav of root.querySelectorAll(".tech-filter")) nav.hidden = false;
  for (const button of buttons) {
    button.onclick = () => {
      select(button.value);
      const browser = root.defaultView;
      const hash = "#"+button.value;
      if (browser && browser.location.hash !== hash) browser.history.pushState(null,"",hash);
    };
  }
  select("all");
  return select;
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
  const filterMap = map ? mountMap(map) : () => {};
  const select = root.querySelector(".tech-filter") ? mountFilters(root, filterMap) : null;
  apply("all");
  panel.hidden = false;

  function reveal(id) {
    const target = root.getElementById(id);
    if (!target) return;
    const coverage = target.closest(".coverage");
    if (coverage) {
      coverage.open = true;
      if (target.hidden) select?.("all");
      return;
    }
    if (!id.startsWith("site-")) return;
    select?.(target.closest(".wind") ? "wind" : "solar");
    if (target.hidden) apply("all");
  }
  // Reveal the destination before the browser follows its native fragment link.
  for (const link of root.querySelectorAll(".marker, .site-summary")) {
    link.addEventListener("click", () => reveal(link.getAttribute("href").slice(1)));
  }
  if (select) {
    const browser = root.defaultView;
    const restore = () => {
      const id = browser.location.hash.slice(1);
      if (id.startsWith("site-") || id.startsWith("coverage-")) reveal(id);
      else select(id || "all");
    };
    browser.addEventListener("hashchange", restore);
    restore();
  }
}
