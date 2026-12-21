import test from "node:test";
import assert from "node:assert/strict";
import { initialStart, refreshStart, madrid } from "../../clients/dashboard/windows.js";

test("wind selection follows service rank, retains a UTC start on refresh and handles elapsed starts",()=>{
  const report={windows:[{start:"b",rank:1,current:true},{start:"a",rank:2,current:true},{start:"c",status:"Failed"}]};
  assert.equal(initialStart(report),"b");
  assert.equal(refreshStart(report,"c"),"c");
  assert.equal(refreshStart(report,"gone"),"b");
  assert.equal(initialStart({windows:[{start:"u",status:"Unknown"}]}),"u");
});
test("Madrid labels distinguish both 02:00 readings at the autumn clock change",()=>{
  const a=madrid("2026-10-25T02:00:00+02:00"),b=madrid("2026-10-25T02:00:00+01:00");
  assert.notEqual(a,b);
  for (const t of [a,b]) assert.match(t,/02:00/);
});

test("forecast issue time converts the UTC offset together with the Madrid clock",()=>{
  assert.match(madrid("2026-12-19T09:00:00+00:00"),/10:00 \+01:00/);
});
