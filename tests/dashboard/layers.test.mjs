import test from "node:test";
import assert from "node:assert/strict";
import {trendAt, rotorRate, weatherText, markerTimes, siteContext} from "../../clients/dashboard/layers.js";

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

test("site preview follows the selected interval and omits the trend arrow without a baseline",()=>{
  const frames = [1,2,3,4,0].map((mw,i)=>({
    at:new Date(i*300000).toISOString(),
    sites:{a:{mw,weather:{cloud_pct:10+i}},b:{mw:5,weather:{wind_ms:7.3,toward_deg:90}}}
  }));
  assert.equal(siteContext(frames,0,"a",10).sense,null);
  assert.deepEqual(siteContext(frames,3,"a",10),{
    weather:"Simulated cloud cover 13%", direction:null, sense:"up", trend:"Rising · +3.00 MW over 15 min"
  });
  assert.equal(siteContext(frames,4,"a",10).sense,"down");
  assert.deepEqual(siteContext(frames,3,"b",20),{
    weather:"Simulated wind 7.3 m/s toward E", direction:90, sense:"steady", trend:"Steady · 0.00 MW over 15 min"
  });
});
