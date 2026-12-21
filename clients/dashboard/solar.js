// The portable exercise replays approved synthetic frames. In service mode the
// page receives only the current response, and cannot choose a server clock.
const el = id => document.getElementById(id);
const madrid = new Intl.DateTimeFormat("en-GB", { timeZone:"Europe/Madrid", hour:"2-digit", minute:"2-digit" });
const hm = at => at == null ? "—" : madrid.format(new Date(at));
const num = (x, places=3) => x == null ? "—" : String(Number(x.toFixed(places)));
const label = type => type === "frozen" ? "Suspected frozen sensor" : "Solar underperformance";
const phase = {active:"Active", pending:"Pending reassessment", resolved:"Resolved"};
const original = el("view").cloneNode(true);
let shown = null, disconnected = false, paused = false, lastAnnouncement = "";

function add(parent, tag, text, className="") {
  const part = document.createElement(tag);
  part.textContent = text;
  part.className = className;
  parent.append(part);
  return part;
}
function metric(id, value, unit) {
  const node=el(id);
  node.textContent = num(value);
  if (value != null) add(node,"span"," "+unit);
}
function plot(trace) {
  const svg=el("plot");
  if (!svg.clientWidth) return;
  const w=svg.clientWidth, h=svg.clientHeight;
  const x = i => 36 + i*(w-57)/Math.max(1,trace.length-1);
  const y = value => h-27-value*(h-48)/8;
  svg.replaceChildren();
  function draw(tag, attrs, text) {
    const part=document.createElementNS("http://www.w3.org/2000/svg",tag);
    for (const [k,v] of Object.entries(attrs)) part.setAttribute(k,v);
    if (text) part.textContent=text;
    svg.append(part);
  }
  for (const level of [0,2,4,6,8]) {
    draw("line",{x1:36,x2:w-21,y1:y(level),y2:y(level),stroke:"#dce6e1"});
    draw("text",{x:1,y:y(level)+4},level===8?"8 MW":String(level));
  }
  const stride = Math.max(1,Math.ceil((trace.length-1)/Math.max(1,Math.floor((w-57)/70))));
  trace.forEach((r,i)=>{
    const remaining = trace.length-1-i;
    if (i===0 || remaining===0 || (i%stride===0 && remaining>=stride)) {
      draw("text",{x:x(i),y:h-4,"text-anchor":"middle"},hm(r.end));
    }
  });
  for (const [key,color] of [["expected","#c3710a"],["mw","#067361"]]) {
    let path="", join=false;
    trace.forEach((row,i)=>{
      const v=row[key];
      if (v==null) {join=false;return;}
      path+=(join?"L":"M")+x(i)+" "+y(v)+" ";
      join=true;
    });
    draw("path",{d:path,stroke:color,fill:"none","stroke-width":key==="mw"?3:2.4,
      "stroke-dasharray":key==="mw"?"none":"6 5","stroke-linejoin":"round"});
    trace.forEach((row,i)=>{
      if (row[key]!=null && (i===trace.length-1 || key==="mw")) {
        draw("circle",{cx:x(i),cy:y(row[key]),r:i===trace.length-1?4.7:3,
          fill:color,stroke:"white","stroke-width":1.2});
      }
    });
  }
}
function warning(w) {
  const box=add(el("warnings"),"div","","alert");
  add(box,"span",phase[w.state],"badge "+w.state);
  add(box,"h3",label(w.type));
  if (w.type==="shortfall") {
    const value = w.shortfall ?? w.last_shortfall_fraction;
    const when = w.shortfall == null ? "Last assessed at "+hm(w.last_valid_assessment_at)+" · " : "";
    add(box,"p",when+num(100*value,2)+"% below expected");
  } else {
    add(box,"p",num(w.frozen_mw)+" MW unchanged · "+w.confidence+" confidence");
  }
  if (w.state==="pending") add(box,"p","Pending since "+hm(w.pending_since));
  if (w.reasons.includes("outdated")) add(box,"p","Insufficient current weather data");
  if (w.reasons.includes("missing")) add(box,"p","Generation unavailable");
  const rule = w.type==="shortfall" ? "shortfall below "+num(w.below*100)+"%" : "different from "+num(w.frozen_mw)+" MW";
  add(box,"p","Recovery "+w.progress+" of "+w.required+" · "+rule,"progress");
  add(box,"p",w.next_action+(w.next_assessment_at ? " at "+hm(w.next_assessment_at) : ""));
}
function display(f) {
  const o=f.overview;
  shown=f;
  metric("actual",o.mw,"MW");
  metric("expected",f.expected,"MW");
  metric("sun",f.weather.radiation,"W/m²");
  metric("energy",f.energy,"MWh");
  el("slot").textContent=(o.mw==null?o.sites[0].status:"Reported")+" · "+hm(o.end);
  el("weather").textContent=f.weather.status+" · "+hm(f.weather.measured);
  const fraction = f.expected>0 && o.mw!=null ? (o.mw-f.expected)/f.expected : null;
  el("difference").textContent=fraction==null?"Assessment paused":fraction===0?"On target":
    num(Math.abs(fraction)*100,1)+"% "+(fraction<0?"below":"above")+" expected";
  const n=f.trace.filter(r=>r.mw!=null).length;
  el("coverage").textContent=n+" of "+f.trace.length+" intervals";
  const note=el("note");
  const messages={
    "Report due":"Waiting for the report. The two-minute grace period is still open.",
    "Report missing":"Generation unavailable. The last reading was "+num(o.previous?.mw)+" MW at "+hm(o.previous?.end)+" (outdated).",
    "Late report":f.late && "The "+hm(f.late.end)+" report arrived at "+hm(f.at)+". Energy increased by "+
      num(f.late.energy_delta)+" MWh. The "+hm(o.end)+" reading remains current.",
    "Weather restored":"Current weather restored. The 10:20 reading has been reassessed.",
  };
  note.dataset.attention=String(o.mw==null || f.weather.status==="Outdated");
  note.textContent=f.weather.status==="Outdated" ? "Insufficient current weather data. Generation remains visible while assessment is paused." :
    messages[f.cause] || "Average power for the five minutes ending "+hm(o.end)+" in Madrid.";
  el("formula").textContent="Expected power uses "+num(f.rating)+" MW × radiation / 1,000 × "+num(f.factor)+
    ", capped at rated capacity. Times are interval ends in Madrid.";
  el("readings").replaceChildren();
  for (const r of [...f.trace].reverse()) {
    const row=add(el("readings"),"tr","");
    for (const v of [hm(r.end),num(r.mw),num(r.expected)]) add(row,"td",v);
  }
  el("count").textContent=String(f.warnings.length);
  el("warnings").replaceChildren();
  f.warnings.forEach(warning);
  if (!f.warnings.length) {
    const empty=add(el("warnings"),"div","","empty");
    add(empty,"span","No open warnings","badge good");
    add(empty,"h3",f.history.length?"Recovery confirmed":"Monitoring generation");
    add(empty,"p","A shortfall of at least 20% for three consecutive readings opens an investigation.");
  }
  el("revised").textContent=f.cause==="Late report"?"Revised at "+hm(f.at):"Effective time · Madrid";
  el("history").replaceChildren();
  for (const row of [...f.history].reverse()) {
    const entry=add(el("history"),"div","","entry");
    add(entry,"time",hm(row.at));
    add(entry,"b",label(row.type));
    add(entry,"span",phase[row.state],"badge "+row.state);
  }
  if (!f.history.length) add(el("history"),"p","No warnings in this period.","empty");
  const message = o.sites[0].status+" · Weather "+f.weather.status+" · "+
    (f.warnings.map(w=>label(w.type)+" "+phase[w.state]).join(", ") || "No open warnings");
  if (message!==lastAnnouncement) el("changes").textContent=lastAnnouncement=message;
}
function state(status,reply) {
  if (status==="current") {
    el("clock").textContent=hm(reply.evaluated_at);
    el("view").hidden=false;
    plot(shown.trace);
  }
  el("status").dataset.status=status;
  el("status").textContent={current:shown?.late?"Replay complete":paused?"Paused":frames?"Replay":"Local replay · 60×",
    historical:"Historical",waiting:"Checking…",blocked:"Access unavailable"}[status];
  el("notice").hidden=status==="current" || status==="waiting";
  el("notice").textContent=status==="blocked"?"Unable to verify this view. Data cleared.":
    "Historical view · Last verified at "+el("clock").textContent+". Reconnect to check for changes.";
  if (status==="waiting" || status==="blocked") el("view").hidden=true;
}
function clear() {
  shown=null;
  el("view").replaceWith(original.cloneNode(true));
  el("clock").textContent="—";
  el("changes").textContent=lastAnnouncement="";
}
async function request(known,signal) {
  const response=await fetch("/api/solar",{signal,cache:"no-store",redirect:"error",
    headers:known?{"X-Known-Version":known}:{}});
  if (!response.ok) throw Object.assign(new Error(),{status:response.status});
  return response.json();
}

// JS timers resolve milliseconds. Keep a microsecond expiry on the far side of the inclusive limit.
function millis(iso) {
  return Date.parse(iso)+(/\.\d{3}\d*[1-9]\d*(?:Z|[+-]\d\d:\d\d)$/.test(iso)?1:0);
}
const times=frames?.map(f=>millis(f.at));
const initial=frames?.findIndex(f=>hm(f.at)==="09:35") ?? 0;
let anchor=times?.[Math.max(0,initial)], since=performance.now();
const speed=()=>frames?Number(el("speed").value):60;
const cursor=()=>Math.min(times.at(-1),anchor+(paused?0:(performance.now()-since)*speed()));
function replay(known) {
  const t=cursor();
  const i=times.findLastIndex(time=>time<=t);
  const value=frames[i];
  const next=paused?t+15000:Math.min(t+15000,times[i+1]??Infinity);
  if (i===frames.length-1 && !paused) {
    paused=true; anchor=t; el("play").textContent="Restart";
  }
  return {version:value.version,evaluated_at:new Date(t).toISOString(),
    next_change:new Date(next).toISOString(),...(value.version===known?{unchanged:true}:{value})};
}
const client=poller({read:frames?replay:request,display,clear,state,rate:speed});
function resume() {
  if (document.hidden) client.hide();
  else if (disconnected || (!frames && !navigator.onLine)) client.disconnect();
  else client.resume();
}
function seek(t,freeze) {
  anchor=t; since=performance.now(); paused=freeze;
  el("play").textContent=!paused?"Pause":t>=times.at(-1)?"Restart":"Play";
  resume();
}
if (frames) {
  el("playback").hidden=false;
  el("play").onclick=()=>seek(cursor()>=times.at(-1)?times[initial]:cursor(),!paused);
  el("next").onclick=()=>seek(times.find(t=>t>cursor())??times.at(-1),true);
  el("jump").onchange=event=>{
    const i=frames.findIndex(f=>hm(f.at)===event.target.value.slice(0,5));
    if(i>=0) seek(times[i],true);
    event.target.value="";
  };
  let previousSpeed=speed();
  el("speed").onchange=()=>{
    seek(Math.min(times.at(-1),anchor+(paused?0:(performance.now()-since)*previousSpeed)),paused);
    previousSpeed=speed();
  };
}
el("network").onclick=()=>{
  disconnected=!disconnected;
  el("network").textContent=disconnected?"Reconnect":"Disconnect";
  for (const control of el("playback").querySelectorAll("button,select")) control.disabled=disconnected;
  resume();
};
document.addEventListener("visibilitychange",resume);
window.addEventListener("pagehide",client.hide);
window.addEventListener("pageshow",event=>{if(event.persisted)resume();});
window.addEventListener("resize",()=>{if(shown)plot(shown.trace);});
if (!frames) {
  window.addEventListener("offline",client.disconnect);
  window.addEventListener("online",resume);
}
resume();
