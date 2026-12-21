// Presentation only. Frozen evidence and error calculations come from scoped reads.
const format = new Intl.NumberFormat("en-GB",{minimumFractionDigits:2,maximumFractionDigits:2});
export const mwh = n => Number.isFinite(n) ? format.format(n) : "—";
const signed = n => (n>0 ? "+" : "")+mwh(n);
export const delta = (a,b) => [a,b].every(Number.isFinite) ? signed(a-b) : "—";
export const group = (row,key) => key==="all" ? row : row.by_site[key] ?? row.by_technology[key];
export const hourLabel = iso => iso.slice(11,16)+" "+iso.slice(19);
const dayName = (day,options={day:"numeric",month:"short"}) =>
  new Intl.DateTimeFormat("en-GB",{timeZone:"Europe/Madrid",...options}).format(new Date(day+"T12:00Z"));
const find = id => document.getElementById(id);
function el(tag,text,css) {
  const node=document.createElement(tag);
  if(text!==undefined) node.textContent=text;
  if(css) node.className=css;
  return node;
}
function table(id,headings,rows) {
  const scroller=el("div",undefined,"scroll");
  scroller.tabIndex=0;
  const grid=el("table"), head=grid.createTHead().insertRow(), body=grid.createTBody();
  for(const name of headings) head.append(el("th",name));
  for(const row of rows) {
    const tr=body.insertRow();
    for(const [i,text] of row.entries()) {
      const cell=el("td",text);
      cell.dataset.label=headings[i];
      tr.append(cell);
    }
  }
  scroller.append(grid);
  find(id).replaceChildren(scroller);
}
function metric(title,value,unit) {
  const cell=el("div"), n=el("strong",value);
  if(unit) n.append(el("span"," "+unit));
  cell.append(el("small",title),n);
  return cell;
}
function legend(label,css) {
  const span=el("span");
  span.append(el("i","",css),document.createTextNode(label));
  return span;
}

function plot(id,points,initial,inspect) {
  const area=find(id);
  const step=Math.max(...points.flatMap(p=>[p.value??0,p.reference??0]))/4;
  const interval=Math.max(1,Math.ceil(step/(step>100?25:1))*(step>100?25:1));
  const pct=n=>100*n/(4*interval)+"%";
  area.replaceChildren();
  for(let i=0;i<=4;i++) {
    const tick=el("span",i*interval,"scale");
    tick.style.bottom=i*25+"%";
    area.append(tick);
  }
  const buttons=[];
  function choose(i) {
    for(const [k,b] of buttons.entries()) {
      b.setAttribute("aria-current",String(k===i));
      b.tabIndex=k===i ? 0 : -1;
    }
    inspect(points[i],i);
  }
  for(const [i,p] of points.entries()) {
    const b=el("button");
    b.setAttribute("aria-label",p.description);
    for(const [series,value] of p.parts) {
      if(!value) continue;
      const column=el("b","",series);
      column.style.height=pct(value);
      b.append(column);
    }
    if(p.value===null) b.append(el("span","×"));
    if(p.reference!=null) {
      const dash=el("i","","mark");
      dash.style.bottom=pct(p.reference);
      b.append(dash);
    }
    if(p.label) b.append(el("span",p.label,"tick"));
    b.onmouseenter=b.onfocus=b.onclick=()=>choose(i);
    b.onkeydown=event=>{
      const dir=event.key==="ArrowLeft"?-1:event.key==="ArrowRight"?1:0;
      if(dir && buttons[i+dir]) buttons[i+dir].focus();
    };
    buttons.push(b);
    area.append(b);
  }
  choose(initial);
}

export function mountOutlook(data) {
  const scope=find("scope"), month=find("month");
  let kind="frozen", scenario="central", chosenHour=12;
  const names={all:"Assigned sites",solar:"Solar",wind:"Wind"};
  const labels={central:"Central",lower:"Lower input",higher:"Higher input"};
  const dates=data.series.all.history;
  const pretty=day=>dayName(day,{day:"numeric",month:"long",year:"numeric"});
  find("date").textContent=pretty(data.frozen.target)+" · Madrid time";
  for(const key of Object.keys(data.series)) {
    const name=names[key]??(data.sites[key].name+" · "+key);
    scope.add(new Option(name,key));
  }
  for(const prefix of new Set(dates.map(r=>r.day.slice(0,7)))) {
    month.add(new Option(dayName(prefix+"-01",{month:"long",year:"numeric"}),prefix));
  }
  function drawForecast() {
    const key=scope.value, report=data[kind], other=kind==="latest"?"frozen":"latest";
    const view=group(report,key), rows=report.hours;
    const ids=report.scope.filter(id=>key==="all"||key===id||data.sites[id].tech===key);
    const techs=[...new Set(ids.map(id=>data.sites[id].tech))];
    const energy=(record,tech)=>data.sites[key]?record.by_site[key][scenario]:record.by_technology[tech][scenario];
    const parts=record=>techs.map(t=>[t,energy(record,t)]);
    const when=report.evaluated;
    const comparison=group(data[other],key);
    find("stamp").textContent=dayName(when.slice(0,10))+" · "+when.slice(11,16)+" Madrid · "+view.status;
    const cards=[metric(labels[scenario]+" estimate",mwh(view[scenario]),"MWh")];
    if(techs.length===2) {
      cards.push(metric("Solar",mwh(energy(report,"solar")),"MWh"),
        metric("Wind",mwh(energy(report,"wind")),"MWh"));
    } else {
      cards.push(metric(other==="latest"?"Latest":"Frozen",mwh(comparison[scenario]),"MWh"),
        metric("Latest − frozen",delta(group(data.latest,key)[scenario],group(data.frozen,key)[scenario]),"MWh"));
    }
    cards.push(metric("Site-hours covered",view.eligible+" / "+view.expected));
    find("totals").replaceChildren(...cards);
    const warnings=report.missing.filter(r=>ids.includes(r.site)).map(r=>r.site+" "+hourLabel(r.start)+" · "+r.reason);
    if(view.warning) warnings.unshift("Historical · integrity warning");
    find("alert").hidden=!warnings.length;
    find("alert").textContent=warnings.join(" / ");
    find("sources").replaceChildren(...techs.map(t=>legend(names[t],t)),el("span","MWh"));
    find("reference").replaceChildren(legend((other==="latest"?"Latest":"Frozen")+" estimate","dash"));
    const points=rows.map((h,i)=>{
      const value=group(h,key)[scenario], ref=group(data[other].hours[i],key)[scenario];
      const time=hourLabel(h.start);
      return {value,reference:ref,parts:parts(h),time,
        label:i%3===0?h.start.slice(11,13):"",description:time+" · "+mwh(value)+" MWh · "+other+" "+mwh(ref)+" MWh"};
    });
    plot("chart",points,chosenHour,(p,i)=>{
      chosenHour=i;
      find("reading").replaceChildren(el("strong",p.time),...p.parts.map(([t,v])=>
        legend(names[t]+" "+mwh(v),t)),el("strong",mwh(p.value)+" MWh"),el("span","vs "+other+" "+mwh(p.reference)+" MWh"));
    });
    find("scenario").textContent={
      central:"Uses the forecast weather and planned outages known at the selected time.",
      lower:"Illustration with 20% less sunlight and 10% lower wind speed.",
      higher:"Illustration with 20% more sunlight and 10% higher wind speed. Turbines cut out at 25 m/s."
    }[scenario];
    table("hourly",["Madrid hour","MWh","Coverage",...ids],rows.map(h=>{
      const g=group(h,key);
      return [hourLabel(h.start),mwh(g[scenario]),g.eligible+"/"+g.expected,...ids.map(id=>mwh(h.by_site[id]?.[scenario]))];
    }));
    find("table-caption").textContent=(kind==="latest"?"Latest":"Frozen")+" · MWh per day across three input scenarios";
    table("sites",["Site","Central","Lower input","Higher input","Latest − frozen¹"],ids.map(id=>{
      const v=report.by_site[id];
      return [data.sites[id].name+" · "+id,mwh(v.central),mwh(v.lower),mwh(v.higher),
        delta(data.latest.by_site[id].central,data.frozen.by_site[id].central)];
    }));
    find("sites").append(el("p","¹ Change in the central estimate, in MWh."));
    const time=t=>t?dayName(t.slice(0,10))+" "+t.slice(11,16):"Unknown";
    table("runs",["Site","Source","Run","Issued","First received","Complete","Age at evaluation"],ids.map(id=>{
      const run=report.runs[id];
      return run?[id,run.provider,run.id,time(run.issued),time(run.first_seen),time(run.available),
        (run.inferred?"First seen · ":"")+run.age_minutes+" min"]:[id,"No eligible run"];
    }));
  }
  function history() {
    const rows=data.series[scope.value].history.filter(r=>r.day.startsWith(month.value)).reverse();
    const points=rows.map((r,i)=>({value:r.actual_mwh,reference:r.forecast_mwh,parts:[["actual",r.actual_mwh]],
      description:dayName(r.day)+" · "+mwh(r.actual_mwh)+" MWh · forecast "+mwh(r.forecast_mwh)+" MWh",
      label:i%5?"":r.day.slice(8)}));
    plot("history",points,points.length-1,(_,i)=>{
      const r=rows[i];
      find("day").replaceChildren(el("strong",dayName(r.day)),el("span","Actual "+mwh(r.actual_mwh)+" MWh"),
        el("span","Forecast "+mwh(r.forecast_mwh)+" MWh"),el("strong","Error "+signed(r.error)+" MWh"));
    });
    table("daily",["Day","Frozen MWh","Actual MWh","Error MWh","Exclusion"],rows.map(r=>
      [dayName(r.day),mwh(r.forecast_mwh),mwh(r.actual_mwh),signed(r.error),r.exclusion??"—"]));
  }
  function drawScores() {
    const s=data.series[scope.value];
    find("period").textContent=dayName(s.from)+" – "+pretty(s.through);
    find("scores").replaceChildren(metric("Mean absolute error",mwh(s.primary.mae),"MWh"),
      metric("Bias · forecast − actual",signed(s.primary.bias),"MWh"),
      metric("Eligible days",s.primary.count+" / 30"));
    find("comparison").textContent=s.common.count?
      "On "+s.common.count+" comparable days, mean absolute error was "+mwh(s.common.mae)+
      " MWh for the forecast and "+mwh(s.baseline.mae)+" MWh for repeating the last complete day available at cutoff. "+
      "Signed bias was "+signed(s.common.bias)+" MWh and "+signed(s.baseline.bias)+" MWh respectively.":
      "No comparable days";
    table("pairs",["Date","Error MWh","Baseline day","Baseline MWh","Excluded from score","Excluded from comparison"],
      s.history.slice(0,30).map(r=>[dayName(r.day),signed(r.error),r.baseline_day?dayName(r.baseline_day):"—",
        mwh(r.baseline_mwh),r.exclusion??"—",r.comparison_exclusion??"—"]));
  }
  function switches(ids,select) {
    for(const id of ids) find(id).onclick=()=>{
      for(const entry of ids) find(entry).setAttribute("aria-pressed",String(entry===id));
      select(id);
      drawForecast();
    };
  }
  switches(["frozen","latest"],id=>{kind=id;});
  switches(Object.keys(labels),id=>{scenario=id;});
  scope.onchange=()=>{drawForecast();drawScores();history();};
  month.onchange=history;
  scope.onchange();
}
