import test from "node:test";
import assert from "node:assert/strict";
import {groupLabel,mount,visible,projectSites,groupPins} from "../../clients/dashboard/overview.js";

test("the dashboard keeps a single entry per site and never adds new sites",()=>{
  assert.equal(groupLabel(1),"Underperformance");
  assert.equal(groupLabel(2),"Meter check");
  assert.equal(groupLabel(3),"Pending");
  assert.deepEqual([1,2,3].map(n=>visible("2",n)),[false,true,false]);
  assert.ok(visible("all",1));
  assert.equal(visible("unknown",3),false);
});

test("a map link restores a hidden card or opens coverage before fragment navigation", () => {
  const panel = {querySelectorAll: () => [all, meter]};
  const all = {value: "all", setAttribute(_, value) { this.pressed = value; }};
  const meter = {value: "2", setAttribute(_, value) { this.pressed = value; }};
  const status = {};
  const coverage = {open: false};
  const card = {dataset: {group: "1"}, closest: () => null};
  const row = {closest: () => coverage};
  const destinations = {"site-S01": card, "coverage-S02": row};
  const links = Object.keys(destinations).map(id => ({
    getAttribute: () => "#" + id,
    addEventListener(name, callback) { this[name] = callback; }
  }));
  mount({
    querySelector: key => ({"#choose": panel, "#shown": status})[key],
    querySelectorAll: key => key === "article" ? [card] : links,
    getElementById: id => destinations[id]
  });
  meter.onclick();
  assert.ok(card.hidden);
  links[1].click();
  assert.ok(coverage.open && card.hidden);
  links[0].click();
  assert.equal(card.hidden, false);
  assert.equal(all.pressed, "true");
  assert.equal(status.textContent, "1 of 1 sites shown");
});

test("the viewport follows new, removed and coincident sites at phone and desktop widths", () => {
  const local = [[42,-7],[42.2,-7.2],[42.4,-7.4]];
  for (const width of [292,375,720,1120]) {
    const fit = sites => projectSites(sites,width,280);
    const first = fit(local);
    const expanded = fit([...local,[37.39,-5.99],[41.39,2.17]]);
    assert.ok(expanded.dy < first.dy);
    for (const [x,y] of expanded.points) {
      assert.ok(x>=25 && x<=width-25 && y>=30 && y<=250);
    }
    assert.deepEqual(fit(local).points,first.points);
    assert.deepEqual(fit([local[0]]).points,[[width/2,140]]);
    assert.equal(groupPins(first.points).length,3);
    const same = fit([local[0],local[0],local[2]]);
    assert.deepEqual(groupPins(same.points).map(p=>p.members),[[0,1],[2]]);
    assert.deepEqual(groupPins(expanded.points).flatMap(p=>p.members).sort(),[0,1,2,3,4]);
  }
});

test("a growing portfolio retains every destination while tap targets stay separate", () => {
  const sites = Array.from({length:24}, (_,i) => [36.8+i*0.25,-8.7+(i*79%100)*0.097]);
  const groupsAt = width => groupPins(projectSites(sites,width,314).points);
  const mobile = groupsAt(292), desktop = groupsAt(1118);
  assert.ok(mobile.length < desktop.length);
  for (const groups of [mobile,desktop]) {
    const ids = groups.flatMap(g=>g.members).sort((a,b)=>a-b);
    assert.deepEqual(ids, [...sites.keys()]);
    for (const [i,group] of groups.entries()) {
      for (const other of groups.slice(i+1)) {
        assert.ok(Math.abs(group.x-other.x)>=44 || Math.abs(group.y-other.y)>=44);
      }
    }
  }
});

test("the two selectors share the same scoped banner, map and lower section", async () => {
  const {mountFilters} = await import("../../clients/dashboard/overview.js");
  const buttons = ["all","solar","wind","all","solar","wind"].map(value => ({
    value, setAttribute(key,v) {this[key]=v;}
  }));
  const blocks = ["all","solar","wind"].map(view=>({dataset:{view}}));
  const map = [];
  const root = {
    querySelectorAll: key => ({
      ".tech-filter button":buttons, ".tech-filter":[{},{}], "[data-view]":blocks
    })[key] || [],
  };
  mountFilters(root, tech=>map.push(tech));
  for (const index of [1,5,0]) {
    const tech=buttons[index].value;
    buttons[index].onclick();
    assert.equal(map.at(-1),tech);
    assert.deepEqual(blocks.filter(b=>!b.hidden).map(b=>b.dataset.view),[tech]);
    assert.deepEqual(buttons.filter(b=>b["aria-pressed"]==="true").map(b=>b.value),[tech,tech]);
  }
});
