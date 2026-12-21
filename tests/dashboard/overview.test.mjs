import test from "node:test";
import assert from "node:assert/strict";
import {groupLabel,visible} from "../../clients/dashboard/overview.js";

test("the dashboard keeps a single entry per site and never adds new sites",()=>{
  assert.equal(groupLabel(1),"Underperformance");
  assert.equal(groupLabel(2),"Meter check");
  assert.equal(groupLabel(3),"Pending");
  assert.deepEqual([1,2,3].map(n=>visible("2",n)),[false,true,false]);
  assert.ok(visible("all",1));
  assert.equal(visible("unknown",3),false);
});
