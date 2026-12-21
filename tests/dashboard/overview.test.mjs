import test from "node:test";
import assert from "node:assert/strict";
import {groupLabel,mount,visible} from "../../clients/dashboard/overview.js";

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
