// Presentation only. dbt and the detector supply the evidence for every instant.
export function totals(sites, ids) {
  const values = {mw:0, energy:0, review:0};
  for (const id of ids) {
    const row = sites[id];
    values.mw += row.mw;
    values.energy += row.energy;
    if (row.warnings?.length) values.review++;
  }
  return values;
}

export function transitions(frames, through, ids) {
  const events = [];
  let previous = new Map();
  for (let index=0; index<=through; index++) {
    const current = new Map();
    for (const site of ids) {
      for (const {type,state} of frames[index].sites[site].warnings ?? []) {
        const key = site+"/"+type;
        const change = {index,site,type,state};
        current.set(key,change);
        if (previous.get(key)?.state !== state) events.push(change);
      }
    }
    for (const [key,event] of previous) {
      if (!current.has(key)) events.push({...event,index,state:"resolved"});
    }
    previous = current;
  }
  return events;
}

const reading = n => n.toLocaleString("en-GB",{minimumFractionDigits:2,maximumFractionDigits:2});
const powerLabel = n => reading(n)+" MW";
const kind = type => type === "frozen" ? "Frozen meter suspected" : "Underperformance";
const clock = time => time.slice(11,16);
const stamp = frame => clock(frame.at)==="00:00" ? "24:00" : clock(frame.at);

function statusOf(row, reasons) {
  if (!row.warnings) return "Reporting";
  if (row.warnings.length) return row.warnings.map(w => {
    if (w.state==="pending") return "Pending reassessment";
    if (w.progress) return "Recovering "+w.progress+"/"+w.required;
    return kind(w.type);
  }).join(" · ");
  if (row.reason==="low_light") return "Low light";
  return reasons[row.reason] ?? "No warning";
}

// The scope is a single 24-hour Madrid fixture, with only complete batches published.
export function coverage(index, count) {
  const received = (index+1)*count, expected = 288*count;
  const percentage = received===expected ? "100" : (100*received/expected).toFixed(1);
  return (received===expected ? "Complete" : "Partial")+" · "+received.toLocaleString("en-GB")+
    " / "+expected.toLocaleString("en-GB")+" readings ("+percentage+"%)";
}

export function explain(row, reasons) {
  const text = [];
  if (row.reason) text.push(reasons[row.reason]+". Assessment paused.");
  if (row.expected != null) {
    const gap = 100*(row.mw-row.expected)/row.expected;
    text.push("Expected "+powerLabel(row.expected)+" · "+Math.abs(gap).toFixed(1)+"% "+
      (gap<0 ? "below" : "above")+" expected.");
  }
  for (const w of row.warnings) {
    if (w.state==="pending") {
      text.push(kind(w.type)+" pending since "+clock(w.pending_since)+".");
      if (row.reason && w.last_shortfall_fraction!=null) {
        text.push("Historical shortfall · "+(w.last_shortfall_fraction*100).toFixed(1)+
          "% at "+clock(w.last_valid_assessment_at)+".");
      }
    }
    if (w.type==="frozen") {
      text.push("Meter held at "+w.frozen_mw+" MW while radiation varied by "+
        reading(w.radiation_range)+" W/m². Sensor fault suspected with "+w.confidence+" confidence.");
    }
    const rule = w.type==="shortfall" ? "shortfall below "+Number((w.below*100).toFixed(4))+"%" :
      "power different from "+w.frozen_mw+" MW";
    text.push("Recovery · "+w.progress+"/"+w.required+" consecutive readings with "+rule+".");
    text.push(w.next_action+(w.next_assessment_at ? " at "+clock(w.next_assessment_at) : "")+".");
  }
  return text.join(" ");
}

function plot(panel, frames, index, id, rating) {
  let actual = "", expected = "", continuous = false, peak = 0;
  const y = mw => (100 - 100*mw/rating).toFixed(2);
  for (let i=0; i<=index; i++) {
    const {mw,expected:estimate} = frames[i].sites[id];
    const x = (i+1)*2;
    actual += (i ? "L" : "M")+x+" "+y(mw);
    if (estimate!=null) expected += (continuous ? "L" : "M")+x+" "+y(estimate);
    continuous = estimate!=null;
    peak = Math.max(peak,mw);
  }
  const end = (index+1)*2;
  panel.querySelector(".actual").setAttribute("d",actual);
  panel.querySelector(".expected").setAttribute("d",expected);
  panel.querySelector(".fill").setAttribute("d",actual+"V100H2Z");
  panel.querySelector(".now").setAttribute("d","M"+end+" 0V100");
  panel.querySelector(".peak").textContent = "Peak so far · "+powerLabel(peak);
}

// Presentation bands are independent of the site's performance and meter rules.
export function outputBand(mw, rating) {
  if (!Number.isFinite(mw) || !Number.isFinite(rating) || mw<0 || rating<=0) return "unknown";
  if (mw===0) return "zero";
  const fraction = mw/rating;
  return fraction<0.30 ? "low" : fraction<0.70 ? "medium" : "high";
}

function outputText(mw, rating, band) {
  if (band==="unknown") return "Output unavailable";
  if (band==="zero") return "Zero output · 0%";
  // A rounded percentage must not move a reading into the next band.
  const share = Math.floor(mw*1000/rating)/10;
  const label = band[0].toUpperCase()+band.slice(1);
  return label+" output · "+(share===0 ? "<0.1" : share)+"%";
}

export function lightAt(timestamp, times) {
  const t = Date.parse(timestamp);
  const [dawn,rise,day,dusk,set,night] = times.map(x=>Date.parse(x));
  if (t<dawn || t>=night) return {phase:"Night",light:0};
  if (t>=day && t<dusk) return {phase:"Daylight",light:1};
  if (t<day) {
    return {phase:"Dawn",light:t<rise ? .5*(t-dawn)/(rise-dawn) : .5+.5*(t-rise)/(day-rise)};
  }
  return {phase:"Dusk",light:t<set ? 1-.5*(t-dusk)/(set-dusk) : .5*(night-t)/(night-set)};
}

export function mountDay(root, meta, reasons, lighting, portable) {
  const find = id => root.getElementById(id);
  const browser = root.defaultView;
  const frames = portable ?? [];
  const all = Object.keys(meta);
  const seek = find("seek"), play = find("play"), jump = find("jump"), follow = find("follow");
  const map = root.querySelector(".site-map");
  const pins = [...map.querySelectorAll(".marker")];
  const tip = find("site-tip");
  // Pause at the first visible warning. Use the morning for wind-only replays.
  const first = frames.findIndex(frame=>all.some(id=>frame.sites[id].warnings?.length));
  let ids = all, index = first>=0 ? first : Math.max(0,Math.min(119,frames.length-1));
  let playing = false, tracking = !portable, done = !!portable, timer;
  let layers, upcoming, events = [], historyKey, initialized = false;
  const solar = () => ids.some(id => meta[id].tech==="solar");
  function paintStation(id) {
    const row = frames[index].sites[id], status = statusOf(row, reasons);
    const panel = find("site-"+id);
    panel.classList.toggle("alarm", !!row.warnings?.length);
    panel.querySelector(".condition").textContent = status;
    panel.querySelector(".power").textContent = powerLabel(row.mw);
    panel.querySelector(".energy").textContent = reading(row.energy)+" MWh";
    if (!panel.open) return;
    const {rating} = meta[id];
    panel.querySelector(".output-summary").textContent =
      outputText(row.mw,rating,outputBand(row.mw,rating))+" of rated power";
    const context = panel.querySelector(".local-context");
    context.replaceChildren();
    showContext(context,siteContext(frames,index,id,rating));
    panel.querySelector(".asof").textContent = stamp(frames[index])+" Madrid";
    if (row.warnings) {
      panel.querySelector(".observation").textContent = row.measured ?
        "Simulated station · "+reading(row.radiation)+" W/m² at "+clock(row.measured)+
          (row.reason==="outdated" ? " (outdated)" : "") : "Station data unavailable";
      panel.querySelector(".diagnosis").textContent = explain(row,reasons);
    }
    plot(panel,frames,index,id,meta[id].rating);
  }

  function paintSky(at) {
    const {phase,light} = lightAt(at,lighting);
    const frame = map.parentElement;
    if (frame.dataset.phase!==phase) {
      frame.dataset.phase = phase;
      find("phase").textContent = phase;
    }
    // A warm palette at the horizon blends into daytime or nighttime colours.
    frame.style.setProperty("--night",Math.max(0,1-2*light)*100+"%");
    frame.style.setProperty("--day",Math.max(0,2*light-1)*100+"%");
  }

  function paintPin(pin) {
    const id = pin.hash.slice(6);
    const row = frames[index].sites[id];
    const band = outputBand(row.mw,meta[id].rating);
    pin.dataset.output = band;
    const output = outputText(row.mw,meta[id].rating,band);
    const reading = band==="unknown" ? output : powerLabel(row.mw)+" / "+meta[id].rating+" MW · "+output;
    const state = statusOf(row,reasons);
    layers.paint(pin,index,playing || tracking);
    const context = siteContext(frames,index,id,meta[id].rating);
    pin.classList.toggle("alarm",!!row.warnings?.length);
    pin.querySelector(".pin-reading").textContent = reading;
    pin.setAttribute("aria-label",[meta[id].name,id,meta[id].tech,reading,state,context.weather,context.trend,"View details"].join(", "));
    if (!tip.hidden && tip.querySelector("b").textContent.endsWith(" · "+id)) {
      tip.querySelector("span").textContent = reading;
      const detail = tip.querySelector("small");
      detail.textContent = state+" · "+pin.dataset.distance+" km from centre";
      showContext(detail,context);
      // Prefer the open side of the map. On narrow screens use the larger vertical gap.
      const x = pin.offsetLeft, y = pin.offsetTop, w = tip.offsetWidth;
      const width = map.clientWidth, height = map.clientHeight;
      const beside = Math.min(x,width-x) >= w+36;
      tip.classList.toggle("compact",!beside);
      const h = tip.offsetHeight;
      let left = x-w/2;
      if (beside) {
        const positions = pins.filter(p=>!p.hidden).map(p=>p.offsetLeft);
        left = x<width/2 ? Math.min(...positions)-w-30 : Math.max(...positions)+30;
      }
      const top = beside ? y-h/2 : (y<height/2 ? y+28 : y-h-28);
      tip.style.left = Math.max(6,Math.min(left,width-w-6))+"px";
      tip.style.top = Math.max(6,Math.min(top,height-h-6))+"px";
    }
  }

  function paintHistory() {
    const passed = markerTimes(events,index);
    layers.markers(passed,ids);
    const key = ids.join()+"/"+passed.length;
    upcoming = events[passed.length] ?? events[0];
    jump.hidden = !solar() || !done;
    jump.disabled = !upcoming;
    jump.textContent = upcoming?.index<=index ? "First event" : "Next event";
    if (key===historyKey) return;
    historyKey = key;
    find("history").hidden = !solar();
    find("empty").hidden = !!passed.length;
    const items = passed.reverse().map(event => {
      const item = root.createElement("li"), button = root.createElement("button");
      button.textContent = stamp(frames[event.index])+" · "+meta[event.site].name;
      button.onclick = () => {
        browse(event.index);
        reveal("site-"+event.site,true);
      };
      const label = root.createElement("span");
      label.textContent = kind(event.type)+" · "+event.state;
      item.append(button,label);
      return item;
    });
    find("history").querySelector("ol").replaceChildren(...items);
  }

  function controls() {
    play.textContent = playing || tracking ? "Pause" : index===frames.length-1 && done ? "Replay" : "Play";
    find("step").disabled = index===frames.length-1;
    follow.hidden = done || tracking;
    if (!portable) {
      find("notice").textContent = done ? "All reports received · Day complete" :
        (tracking ? "Following senders" : "Browsing history")+" · Latest report "+stamp(frames.at(-1));
    }
  }
  function draw() {
    if (!frames.length) return;
    const frame = frames[index];
    const total = totals(frame.sites,ids);
    seek.value = index;
    seek.setAttribute("aria-valuetext",stamp(frame)+" Madrid");
    find("clock").textContent = stamp(frame);
    find("clock").dateTime = frame.at;
    find("total").textContent = powerLabel(total.mw);
    find("reporting").textContent = ids.length+" / "+ids.length;
    find("energy-label").textContent = index===287 ? "Day energy" : "Day energy · Partial";
    find("energy").textContent = reading(total.energy)+" MWh";
    find("coverage").textContent = coverage(index,ids.length);
    find("review-label").textContent = solar() ? "Plants to review" : "Rated capacity";
    find("review").textContent = solar() ? total.review : ids.reduce((n,id)=>n+meta[id].rating,0)+" MW";
    for (const id of ids) paintStation(id);
    paintSky(frame.at);
    for (const pin of pins) paintPin(pin);
    paintHistory();
    const message = find("message");
    const alerts = ids.filter(id => frame.sites[id].warnings?.length);
    const text = alerts.map(id=>meta[id].name+" · "+statusOf(frame.sites[id],reasons)).join(" / ") ||
      (solar() ? "No open solar warnings" : "Wind generation only");
    if (message.textContent!==text) message.textContent = text;
    message.classList.toggle("alarm",!!alerts.length);
    controls();
  }

  function browse(to) {
    clearTimeout(timer);
    playing = tracking = false;
    index = Math.min(to,frames.length-1);
    draw();
  }
  function tick() {
    clearTimeout(timer);
    if (index===frames.length-1) {
      playing = false;
      tracking = !done;
    } else {
      timer = setTimeout(()=>{index++; tick();},300000/Number(find("speed").value));
    }
    draw();
  }
  function start() {
    if (index===frames.length-1 && done) index = 0;
    playing = true;
    tick();
  }
  function reveal(target, scroll=false) {
    const id = target.slice(5);
    if (!target.startsWith("site-") || !all.includes(id)) return;
    if (!ids.includes(id)) select?.("all");
    const panel = find(target);
    panel.open = true;
    paintStation(id);
    if (scroll) {
      panel.scrollIntoView({block:"start"});
      panel.querySelector("summary").focus({preventScroll:true});
    }
  }
  let select;
  function init() {
    initialized = true;
    find("notice").hidden = !!portable;
    find("dashboard").hidden = false;
    const filterMap = mountMap(map);
    layers = mountLayers(root,pins,meta,frames,draw,browse);
    play.onclick = () => playing || tracking ? browse(index) : start();
    find("step").onclick = () => browse(index+1);
    find("speed").onchange = () => {if (playing) tick();};
    seek.oninput = () => browse(Number(seek.value));
    jump.onclick = () => {if (upcoming) browse(upcoming.index);};
    follow.onclick = () => {
      browse(frames.length-1);
      tracking = !done;
      draw();
    };
    for (const id of all) find("site-"+id).ontoggle = () => paintStation(id);
    for (const pin of pins) {
      for (const event of ["mouseenter","focus"]) pin.addEventListener(event,()=>paintPin(pin));
      pin.addEventListener("click",()=>reveal(pin.hash.slice(1)));
    }
    if (root.querySelector(".tech-filter")) {
      select = mountFilters(root,tech=>{
        ids = all.filter(id => tech==="all" || meta[id].tech===tech);
        events = transitions(frames,frames.length-1,ids);
        filterMap(tech);
        draw();
      });
    } else {
      events = transitions(frames,frames.length-1,ids);
      draw();
    }
    function restore() {
      const hash = browser.location.hash.slice(1);
      if (hash.startsWith("site-")) reveal(hash,true);
      else if (hash!=="player") select?.(hash || "all");
    }
    browser.addEventListener("hashchange",restore);
    restore();
  }

  async function poll() {
    try {
      const response = await fetch("/api/day?after="+frames.length,
        {cache:"no-store",signal:AbortSignal.timeout(6000)});
      if (!response.ok) throw Error();
      const data = await response.json();
      if (data.frames.length) {
        frames.push(...data.frames);
        done = data.done;
        if (tracking) {
          index = frames.length-1;
          tracking = !done;
        }
        if (!initialized) init();
        else {
          events = transitions(frames,frames.length-1,ids);
          draw();
        }
      }
      setTimeout(poll,1000);
    } catch {
      clearTimeout(timer);
      layers?.stop();
      find("dashboard").hidden = true;
      find("notice").textContent = "Reports unavailable. Check the local sender session and reload.";
    }
  }
  if (portable) init();
  else poll();
}
