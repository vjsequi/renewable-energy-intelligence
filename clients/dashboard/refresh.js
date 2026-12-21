// The transport owns authorization. This client only holds the last verified version.
export function poller({
  read, display, clear, state, rate = () => 1,
  now = () => performance.now(), random = Math.random,
  schedule = setTimeout, cancel = clearTimeout,
}) {
  let version = null, serial = 0, pending, check, expiry, active = false;
  function interrupt() {
    serial++;
    pending?.abort();
    pending = null;
    cancel(check);
  }
  function historical() {
    state(version ? "historical" : "waiting");
  }
  function block() {
    cancel(expiry);
    version = null;
    clear();
    state("blocked");
  }
  async function poll() {
    if (!active) return;
    interrupt();
    const ticket = serial, start = now(), speed = rate();
    const controller = pending = new AbortController();
    const gap = (12000 + random() * 2000) / speed;
    let received = false;
    // A stalled request never postpones the next check or the local expiry.
    check = schedule(poll, gap);
    try {
      const reply = await read(version, controller.signal);
      received = true;
      if (ticket !== serial) return;
      const ttl = Date.parse(reply.next_change) - Date.parse(reply.evaluated_at);
      if (!Number.isFinite(ttl) || ttl <= 0 ||
          typeof reply.version !== "string" || !reply.version ||
          (reply.unchanged ? reply.version !== version : reply.value == null)) {
        block();
        return;
      }
      const elapsed = now() - start;
      const remaining = Math.min(ttl, 15000) / speed - elapsed;
      if (remaining <= 0) {
        historical();
        cancel(check);
        check = schedule(poll, 1);
        return;
      }
      if (!reply.unchanged) display(reply.value);
      version = reply.version;
      state("current",reply);
      cancel(expiry);
      cancel(check);
      expiry = schedule(historical, remaining);
      check = schedule(poll, Math.max(1, Math.min(gap - elapsed, remaining)));
    } catch (error) {
      if (ticket !== serial) return;
      if (received || error?.status || !(error instanceof TypeError)) block();
      else historical();
    }
  }
  return {
    resume() {
      active = true;
      version = null;
      state("waiting");
      poll();
    },
    hide() {
      active = false;
      interrupt();
    },
    disconnect() {
      active = false;
      interrupt();
      historical();
    },
    stop() {
      active = false;
      interrupt();
      cancel(expiry);
      version = null;
    }
  };
}
