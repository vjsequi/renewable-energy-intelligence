import test from "node:test";
import assert from "node:assert/strict";
import {trendAt, rotorRate, weatherText, markerTimes} from "../../clients/dashboard/layers.js";

test("trends compare against 15 minutes earlier and distinguish noise from a rise or fall",()=>{
  const rows = [0,5,4,0.2,4.2,4.05].map((mw,i)=>({
    at:new Date(i*300000).toISOString(),sites:{a:{mw}}
  }));
  assert.equal(trendAt(rows,2,"a",10),null);
  assert.equal(trendAt(rows,3,"a",10).sense,"up");
  assert.equal(trendAt(rows,4,"a",10).sense,"down");
  assert.equal(trendAt(rows,5,"a",10).sense,"steady");
  assert.equal(trendAt(rows,3,"a",24).sense,"steady");
  rows[0].sites.a.mw=null;
  assert.equal(trendAt(rows,3,"a",10),null);
  rows[1].at=rows[0].at;
  assert.equal(trendAt(rows,4,"a",10),null);
});

test("rotors use wind speed, respect operating limits and stop without evidence",()=>{
  for (const speed of [0,null,undefined,NaN,2.9,25,30]) assert.equal(rotorRate(speed),0);
  assert.ok(rotorRate(3)>0 && rotorRate(5)<rotorRate(10));
  assert.equal(rotorRate(12),rotorRate(18));
});

test("weather identifies the direction of travel and keeps zero cloud cover",()=>{
  assert.equal(weatherText({cloud_pct:0}),"Cloud cover 0%");
  assert.equal(weatherText({wind_ms:6.5,toward_deg:90}),"Wind 6.5 m/s toward E");
  assert.equal(weatherText({wind_ms:5,toward_deg:359}),"Wind 5.0 m/s toward N");
  assert.equal(weatherText(null),"Weather unavailable");
});

test("event markers expose only elapsed transitions and retain distinct recovery times",()=>{
  const events=[{index:121,state:"active"},{index:129,state:"resolved"},{index:145,state:"active"}];
  assert.deepEqual(markerTimes(events,120),[]);
  assert.deepEqual(markerTimes(events,121),events.slice(0,1));
  assert.deepEqual(markerTimes(events,129),events.slice(0,2));
});
