// The service owns selection, ranking, thresholds and revision differences.
// All interactions replay the two scoped, precomputed simulation results.
const dayFormat = new Intl.DateTimeFormat("en-GB", {
  timeZone:"Europe/Madrid",weekday:"short",day:"numeric",month:"short"
});
const hourFormat = new Intl.DateTimeFormat("en-GB", {
  timeZone:"Europe/Madrid",hour:"2-digit",minute:"2-digit",hourCycle:"h23"
});
const offsetFormat = new Intl.DateTimeFormat("en-GB", {
  timeZone:"Europe/Madrid",timeZoneName:"longOffset"
});
const offsetOf = time => offsetFormat.formatToParts(new Date(time))
  .find(part=>part.type==="timeZoneName").value.replace("GMT","");
const dayOf = time => dayFormat.format(new Date(time));
const hourOf = time => hourFormat.format(new Date(time));
export function madrid(time) {
  return dayOf(time)+" "+hourOf(time)+" "+offsetOf(time);
}
export function initialStart(report) {
  return (report.windows.find(w=>w.current) || report.windows[0]).start;
}
export function refreshStart(report,previous) {
  return report.windows.find(w=>w.start===previous)?.start || initialStart(report);
}
const byTime = (a,b) => Date.parse(a.start)-Date.parse(b.start);
const fields = {wind10:"Wind 10 m",gust:"Gust",rain:"Rain"};
const unitOf = key => key==="rain" ? "mm" : "m/s";
const statuses = ["Candidate","Failed","Unknown"];
const marks = {Candidate:"✓",Failed:"×",Unknown:"?"};
const gapLabels = {missing:"Missing",invalid:"Invalid",input_disputed:"Disputed",
  unsupported_precision:"Precision unsupported",unverified_forecast:"Unverified",
  incomplete_forecast:"Incomplete",expired_forecast:"Expired",no_forecast:"Unavailable"};

function element(tag,text,cls) {
  const node=document.createElement(tag);
  if (text!==undefined) node.textContent=text;
  if (cls) node.className=cls;
  return node;
}
function period(row) {
  const day=dayOf(row.start);
  const endDay=dayOf(row.end);
  if (offsetOf(row.start)!==offsetOf(row.end)) return madrid(row.start)+" – "+madrid(row.end);
  return day+" · "+hourOf(row.start)+" – "+(day===endDay?"":endDay+" ")+hourOf(row.end);
}

function evidenceTable(report,hours,previous=null,full=false) {
  const table=element("table");
  const heading=table.createTHead().insertRow();
  heading.append(element("th","Madrid"));
  for (const [field,label] of Object.entries(fields)) {
    const th=element("th",label);
    th.append(element("small","≤ "+report.limits[field]+" "+unitOf(field)));
    heading.append(th);
  }
  const body=table.createTBody();
  for (const time of hours) {
    const tr=body.insertRow();
    const hour=element("th",hourOf(time));
    hour.scope="row";
    hour.append(element("small",full ? dayOf(time) : offsetOf(time)));
    tr.append(hour);
    for (const field of Object.keys(fields)) {
      const [value,margin,gap,excess]=report.hours[time][field];
      const td=tr.insertCell();
      td.textContent=gap ? "—" : value;
      if (excess || gap) td.className=gap ? "gap":"excess";
      if (!full || gap || excess) {
        const label=gap ? gapLabels[gap] : excess ? margin.slice(1)+" over" :
          margin==="0" ? "At limit" : margin+" below";
        td.append(element("small",label));
      }
      const old=previous?.hours[time]?.[field];
      if (old && (old[0]!==value || old[2]!==gap)) {
        td.append(element("small","Was "+(old[0]??"—"),"previous"));
      }
    }
  }
  return table;
}

function describe(report,row,previous) {
  const box=element("div");
  const head=element("header");
  const rank=row.rank ? " · #"+row.rank : "";
  head.append(element("h3",period(row)),element("b",row.status+rank,"badge "+row.status));
  box.append(head);
  const gaps=[],breaches=[];
  for (const at of row.hours) {
    for (const key of Object.keys(fields)) {
      const [reading,,gap,excess]=report.hours[at][key];
      if (gap) gaps.push(hourOf(at)+" "+fields[key].toLowerCase()+" ("+gapLabels[gap].toLowerCase()+")");
      if (excess) breaches.push(hourOf(at)+" · "+fields[key]+" reached "+reading+" "+unitOf(key)+
        " against a limit of "+report.limits[key]+" "+unitOf(key)+".");
    }
  }
  if (row.elapsed || report.historical) box.append(element("p","Historical comparison · original ranking"));
  if (gaps.length) box.append(element("p","Incomplete evidence at "+gaps.join(", ")+". Margins are partial."));
  if (breaches.length) box.append(element("p","First breach at "+breaches[0]));
  if (row.rank) {
    const room=row.margins.gust==="0" ? "at the limit" : row.margins.gust+" m/s below the limit";
    box.append(element("p","All nine checks passed. Peak gust "+row.peak_gust+" m/s · "+room+"."));
  }
  if (row.changed_hours.length) {
    const old=previous?.windows.find(w=>w.start===row.start);
    const change=row.status_changed ? old.status+" → "+row.status+" · " : "";
    box.append(element("p",change+"Updated hours · "+row.changed_hours.map(hourOf).join(", "),"revision-delta"));
  }
  if (row.new_start) box.append(element("p","New start in this forecast."));
  box.append(evidenceTable(report,row.hours,previous));
  return box;
}

export function mountWindows(root) {
  const get=id=>root.getElementById("wind-"+id);
  const reports=JSON.parse(get("data").textContent);
  const sites=get("site"),refresh=get("refresh"),rank=get("rank"),track=get("track");
  const state=new Map(Object.keys(reports).map(id=>[id,{index:0,start:initialStart(reports[id][0])}]));
  const current=()=>state.get(sites.value);
  const report=()=>reports[sites.value][current().index];
  const previous=()=>current().index ? reports[sites.value][0] : null;
  function select(start) {
    const data=report();
    current().start=start;
    rank.value=start;
    for (const button of track.querySelectorAll("button")) {
      button.setAttribute("aria-pressed",String(button.value===start));
    }
    get("detail").replaceChildren(describe(data,data.windows.find(w=>w.start===start),previous()));
  }
  function inspect(start,event) {
    select(start);
    const target=get("decision");
    if (event.detail && target.getBoundingClientRect().bottom>window.innerHeight) {
      target.scrollIntoView({block:"nearest"});
    }
  }
  function draw() {
    const data=report(),run=data.run;
    for (const link of root.querySelectorAll(".site-summary")) {
      if (link.hash==="#site-"+sites.value) {
        link.querySelector("span").textContent=data.totals.Candidate+" candidate starts"+
          (run ? " · Forecast "+run.id : "");
      }
    }
    get("version").textContent=run ? "Forecast "+run.id+(data.historical ? " · Historical" : " · Latest") : "No usable forecast";
    get("issued").textContent=run ? run.provider+" · "+(run.inferred ? "First seen " : "Issued ")+
        madrid(run.issued || run.first_seen)+" · Retrieved "+hourOf(run.first_seen)+
        " · "+(run.inferred ? "Inferred age " : "Age ")+Math.floor(data.age_seconds/60)+" min" :
        gapLabels[data.reason];
    refresh.textContent=previous() ? "View original" : "Refresh forecast";
    const changes=data.windows.filter(w=>w.status_changed).length;
    const message = data.integrity_warning ? "Integrity warning · original results suspended." :
      data.expired ? "This forecast has expired." :
      data.newer_version ? "Forecast "+data.newer_version+" is available. Refresh to compare with this original." :
      changes+" starts changed status. Blue dots mark these changes.";
    get("update").textContent=message+(data.totals.Candidate ? "" : " No candidate windows.");
    const key=get("key");
    key.replaceChildren();
    for (const status of statuses) {
      const button=element("button",marks[status]+" "+status+" · "+data.totals[status],status);
      button.type="button";
      button.disabled=!data.totals[status];
      button.title="Inspect first "+status.toLowerCase()+" window";
      button.onclick=event=>inspect(data.windows.find(w=>w.status===status).start,event);
      key.append(button);
    }
    rank.replaceChildren(...data.windows.map(w=>new Option(
      (w.rank ? "#"+w.rank : w.status)+" · "+period(w),w.start)));
    track.replaceChildren();
    let day,grid;
    for (const row of [...data.windows].sort(byTime)) {
      const next=dayOf(row.start);
      if (day!==next) {
        day=next;
        grid=element("div",undefined,"wind-grid");
        track.append(element("b",day),grid);
      }
      const button=element("button",hourOf(row.start).slice(0,2),row.status);
      button.append(element("span",marks[row.status]));
      button.type="button";
      button.value=row.start;
      const label=madrid(row.start)+" to "+madrid(row.end)+" · "+row.status;
      button.title=label;
      button.setAttribute("aria-label",label);
      button.onclick=event=>inspect(row.start,event);
      if (row.status_changed) button.classList.add("revised");
      grid.append(button);
    }
    select(current().start);
    get("forecast").querySelector("div").replaceChildren(
      evidenceTable(data,Object.keys(data.hours).sort((a,b)=>Date.parse(a)-Date.parse(b)),previous(),true));
  }
  refresh.onclick=()=>{
    const s=current();
    s.index=1-s.index;
    s.start=refreshStart(report(),s.start);
    draw();
  };
  rank.onchange=()=>select(rank.value);
  sites.onchange=draw;
  function follow(hash) {
    if (!hash.startsWith("#site-")) return;
    const site=hash.slice(6);
    if (!state.has(site)) return;
    sites.value=site;
    draw();
  }
  for (const pin of root.querySelectorAll(".marker, .site-summary")) {
    pin.addEventListener("click",()=>follow(pin.hash));
  }
  window.addEventListener("hashchange",()=>follow(location.hash));
  draw();
  follow(location.hash);
}
