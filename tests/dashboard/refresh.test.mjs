import test from "node:test";
import assert from "node:assert/strict";
import { poller } from "../../clients/dashboard/refresh.js";

const instant = (ms) => new Date(1700000000000 + ms).toISOString();
function harness() {
  let now = 0, id = 0;
  const timers = new Map(), pending = [], states = [], views = [];
  const client = poller({
    now: () => now,
    random: () => 0.9,
    schedule: (callback, delay) => {
      timers.set(++id, {callback, at: now+delay});
      return id;
    },
    cancel: (key) => timers.delete(key),
    read: (known, signal) => new Promise((resolve,reject) => pending.push({known,signal,resolve,reject})),
    state: status => states.push(status),
    display: value => views.push(value),
    clear: () => views.push(null),
  });
  const flush = async () => {await Promise.resolve(); await Promise.resolve();};
  async function advance(to) {
    for (;;) {
      const pair = [...timers.entries()].sort((a,b)=>a[1].at-b[1].at)[0];
      if (!pair || pair[1].at>to) break;
      timers.delete(pair[0]);
      now = pair[1].at;
      pair[1].callback();
      await flush();
    }
    now = to;
  }
  async function respond(n,version,until,unchanged=false) {
    pending[n].resolve({version,evaluated_at: instant(now),next_change: instant(until),
      ...(unchanged ? {unchanged:true} : {value:version})});
    await flush();
  }
  return {client, pending, states, views, advance, respond, flush};
}

test("C22 foreground polling, shorter deadline, unchanged response and immediate resume", async () => {
  const {client,pending,views,advance,respond} = harness();
  client.resume();
  await respond(0,"one",3000);
  await advance(2999);
  assert.equal(pending.length,1);
  await advance(3000);
  assert.equal(pending[1].known,"one");
  await respond(1,"one",18000,true);
  assert.deepEqual(views,["one"]);
  await advance(18000);
  assert.equal(pending.length,3);
  client.hide();
  assert.ok(pending[2].signal.aborted);
  await advance(60000);
  assert.equal(pending.length,3);
  client.resume();
  assert.equal(pending[3].known,null);
  await respond(3,"two",75000);
  await respond(2,"late",70000);
  assert.equal(views.at(-1),"two");
  client.stop();
});

test("C80 offline historical label and no reuse before revalidation", async () => {
  const {client,pending,states,views,advance,respond} = harness();
  client.resume();
  await respond(0,"first",5000);
  client.disconnect();
  await advance(5000);
  assert.equal(states.at(-1),"historical");
  assert.equal(pending.length,1);
  client.resume();
  assert.equal(pending[1].known,null);
  await respond(1,"fresh",15000);
  assert.equal(states.at(-1),"current");
  assert.equal(views.at(-1),"fresh");
});

test("C83 access loss and a mismatched conditional body clear the display",async()=>{
  for (const invalid of ["denied","mismatch","expired"]) {
    const {client,pending,views,states,advance,respond,flush}=harness();
    client.resume();
    await respond(0,"ok",5000);
    await advance(5000);
    if(invalid==="denied") pending[1].reject(Object.assign(new Error(),{status:403}));
    if(invalid==="mismatch") await respond(1,"wrong",8000,true);
    if(invalid==="expired") await respond(1,"new",4900);
    await flush();
    assert.equal(views.at(-1),null);
    assert.equal(states.at(-1),"blocked");
  }
});

test("a slow reply cannot extend the server deadline or block later checks",async()=>{
  const {client,pending,states,advance,respond}=harness();
  client.resume();
  await respond(0,"ok",15000);
  await advance(15000);
  assert.equal(states.at(-1),"historical");
  await advance(30000);
  assert.ok(pending.length>=3);
  assert.ok(pending[1].signal.aborted);
});

test("a rendering error clears partially updated content", async () => {
  let state, cleared=false;
  const client = poller({
    read: () => ({version:"one",evaluated_at:instant(0),next_change:instant(15000),value:{}}),
    display: () => {throw new TypeError("invalid view");},
    clear: () => {cleared=true;},
    state: status => {state=status;},
  });
  client.resume();
  await Promise.resolve();
  client.stop();
  assert.equal(state,"blocked");
  assert.ok(cleared);
});
