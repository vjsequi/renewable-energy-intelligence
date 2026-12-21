// All weather in these display layers is synthetic and separate from station evidence.
export function trendAt(frames,index,site,rating) {
  const prior = frames[index-3], now = frames[index];
  if (!prior || !now || Date.parse(now.at)-Date.parse(prior.at)!==900000) return null;
  const before = prior.sites[site]?.mw, current = now.sites[site]?.mw;
  if (!Number.isFinite(before) || !Number.isFinite(current) || !(rating>0)) return null;
  const delta = current-before;
  return {delta,sense:Math.abs(delta)<rating*.01 ? "steady" : delta>0 ? "up" : "down"};
}

export function rotorRate(speed) {
  if (!Number.isFinite(speed) || speed<3 || speed>=25) return 0;
  // Illustrative revolutions per second. Cap at rated wind speed.
  return Math.min(speed,12)/30;
}

export function weatherText(weather) {
  if (Number.isFinite(weather?.cloud_pct)) return "Cloud cover "+weather.cloud_pct+"%";
  if (!Number.isFinite(weather?.wind_ms) || !Number.isFinite(weather?.toward_deg)) {
    return "Weather unavailable";
  }
  const direction = ["N","NE","E","SE","S","SW","W","NW"][Math.round(weather.toward_deg/45)%8];
  return "Wind "+weather.wind_ms.toFixed(1)+" m/s toward "+direction;
}

export function markerTimes(events,index) {
  return events.filter(event=>event.index<=index);
}

function trendText(value) {
  if (!value) return "15 min trend unavailable";
  const delta = (value.delta>0 ? "+" : "")+value.delta.toFixed(2)+" MW";
  return {up:"Rising",down:"Falling",steady:"Steady"}[value.sense]+" · "+delta+" over 15 min";
}

export function siteContext(frames,index,site,rating) {
  const sample = frames[index].sites[site].weather;
  const label = weatherText(sample);
  const change = trendAt(frames,index,site,rating);
  return {
    weather:"Simulated "+label[0].toLowerCase()+label.slice(1),
    direction:sample?.toward_deg ?? null,
    sense:change?.sense ?? null,
    trend:trendText(change)
  };
}

function showContext(container,context) {
  const template = container.ownerDocument.getElementById("site-context");
  const content = template.content.cloneNode(true);
  content.querySelector(".weather-reading").textContent = context.weather;
  const icon = content.querySelector(".weather-icon");
  icon.dataset.kind = context.direction===null ? "cloud" : "wind";
  if (context.direction!==null) icon.style.transform = "rotate("+context.direction+"deg)";
  const arrow = content.querySelector(".trend");
  arrow.hidden = !context.sense;
  if (context.sense) arrow.dataset.sense = context.sense;
  content.querySelector(".trend-reading").textContent = context.trend;
  container.append(content);
}

function mountLayers(root,pins,meta,frames,redraw,browse) {
  const get = name=>root.getElementById("layer-"+name);
  const on = name=>get(name)?.checked;
  const track = root.getElementById("event-track");
  const reduced = root.defaultView.matchMedia("(prefers-reduced-motion: reduce)");
  const motion = get("motion");
  const animations = new Map();
  for (const pin of pins) {
    const rotor = pin.querySelector(".rotor");
    if (!rotor?.animate) continue;
    const spin = rotor.animate([{transform:"rotate(0deg)"},{transform:"rotate(360deg)"}],
      {duration:1000,iterations:Infinity});
    spin.pause();
    animations.set(pin,spin);
  }
  function preferences() {
    if (!motion) return;
    motion.disabled = reduced.matches || !animations.size;
    motion.checked = !motion.disabled;
    motion.parentElement.title = reduced.matches ? "Reduced motion is enabled on this device" :
      "Turbines turn during playback";
  }
  preferences();
  reduced.addEventListener("change",()=>{preferences(); redraw();});
  for (const control of root.querySelectorAll(".layers input")) control.onchange = redraw;

  function paint(pin,index,running) {
    const animation = animations.get(pin);
    if (!animation) return;
    const rate = rotorRate(frames[index].sites[pin.hash.slice(6)].weather?.wind_ms);
    if (running && on("motion") && rate && !pin.hidden) {
      if (animation.playbackRate!==rate) animation.updatePlaybackRate(rate);
      if (animation.playState!=="running") animation.play();
    } else if (animation.playState!=="paused") animation.pause();
  }

  let previous = "";
  function markers(passed,ids) {
    const wind = ids.some(id=>meta[id].tech==="wind"), solar = ids.some(id=>meta[id].tech==="solar");
    if (motion) motion.parentElement.hidden = !wind;
    if (get("events")) get("events").parentElement.hidden = !solar;
    track.hidden = !on("events") || !solar;
    const key = ids.join()+"/"+passed.length+"/"+track.hidden;
    if (previous===key) return;
    previous=key;
    const items = [];
    if (!track.hidden) for (const event of passed) {
      const button = root.createElement("button");
      button.type = "button";
      button.dataset.state = event.state;
      const state = {active:"Opened",pending:"Pending",resolved:"Cleared"}[event.state];
      button.title = [stamp(frames[event.index]),meta[event.site].name,kind(event.type),state].join(" · ");
      button.setAttribute("aria-label",button.title);
      button.style.left = 100*event.index/287+"%";
      button.onclick = ()=>browse(event.index);
      items.push(button);
    }
    track.replaceChildren(...items);
  }

  return {paint,markers,stop:()=>animations.forEach(animation=>animation.pause())};
}
