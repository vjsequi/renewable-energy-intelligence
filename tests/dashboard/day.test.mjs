import test from "node:test";
import assert from "node:assert/strict";
import {totals, transitions} from "../../clients/dashboard/day.js";

test("the selected view counts zero output and only its own warnings and energy",()=>{
  const sites = {a:{mw:0,energy:1,warnings:[{type:"frozen",state:"active"},{type:"shortfall",state:"active"}]},
    b:{mw:5,energy:3}};
  assert.deepEqual(totals(sites,["a","b"]),{mw:5,energy:4,review:1});
  assert.deepEqual(totals(sites,["b"]),{mw:5,energy:3,review:0});
  assert.deepEqual(totals(sites,["a"]),{mw:0,energy:1,review:1});
});

test("replay and rewind expose only changes through the selected time",()=>{
  const frames = [null,"active","active","pending",null].map((state,i)=>({
    at:i,sites:{a:{warnings:state?[{type:"shortfall",state}]:[]},b:{}}
  }));
  assert.deepEqual(transitions(frames,4,["a"]).map(x=>[x.index,x.state]),
    [[1,"active"],[3,"pending"],[4,"resolved"]]);
  assert.equal(transitions(frames,2,["a"]).length,1);
  assert.deepEqual(transitions(frames,4,["b"]),[]);
});

test("energy shows partial coverage, including all sites and the closing midnight",async()=>{
  const {coverage} = await import("../../clients/dashboard/day.js");
  assert.equal(coverage(121,6),"Partial · 732 / 1,728 readings (42.4%)");
  assert.equal(coverage(287,3),"Complete · 864 / 864 readings (100%)");
});

test("reassessment preserves the last shortfall and uses the configured recovery rule",async()=>{
  const {explain} = await import("../../clients/dashboard/day.js");
  const note = explain({reason:"outdated",warnings:[{
    type:"shortfall",state:"pending",below:.08, required:3,progress:0,
    last_shortfall_fraction:.49,last_valid_assessment_at:"2026-06-18T15:40:00+02:00",
    pending_since:"2026-06-18T15:45:00+02:00",next_action:"Wait for current radiation"
  }]},{outdated:"Insufficient current weather data"});
  for (const word of ["15:45","15:40","49.0%","8%","0/3","Wait for current radiation"]) {
    assert.ok(note.includes(word),word);
  }
});
