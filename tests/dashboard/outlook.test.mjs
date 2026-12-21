import test from "node:test";
import assert from "node:assert/strict";
import {group, hourLabel, mwh, delta} from "../../clients/dashboard/outlook.js";

test("outlook retains two distinct Madrid hours and handles missing estimates",()=>{
  const a=hourLabel("2026-10-25T02:00:00+02:00");
  const b=hourLabel("2026-10-25T02:00:00+01:00");
  assert.notEqual(a,b);
  assert.match(a,/02:00/);
  assert.equal(mwh(null),"—");
  assert.equal(mwh(0),"0.00");
  assert.equal(delta(0,null),"—");
});

test("input direction is independent of generation and group",()=>{
  const report={higher:12,by_technology:{solar:{higher:12},wind:{higher:0}},by_site:{W01:{higher:0}}};
  assert.equal(group(report,"all").higher,12);
  for(const name of ["W01","wind"])assert.equal(group(report,name).higher,0);
});
