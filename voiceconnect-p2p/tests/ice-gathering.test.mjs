import test from "node:test";
import assert from "node:assert/strict";
import { waitForIceGathering } from "../ice-gathering.js";

class FakePeerConnection extends EventTarget {
  constructor() {
    super();
    this.iceGatheringState = "gathering";
    this.localDescription = { sdp: "" };
  }
  complete() {
    this.iceGatheringState = "complete";
    this.dispatchEvent(new Event("icegatheringstatechange"));
  }
  addCandidate() {
    this.localDescription.sdp += "a=candidate:1 1 UDP 1 192.0.2.1 5000 typ host\r\n";
    this.dispatchEvent(new Event("icecandidate"));
  }
}

test("returns immediately when gathering already completed", async () => {
  const pc = new FakePeerConnection();
  pc.addCandidate();
  pc.complete();
  assert.deepEqual(await waitForIceGathering(pc), { complete: true, timedOut: false, candidateCount: 1 });
});

test("waits for gathering completion and counts candidates", async () => {
  const pc = new FakePeerConnection();
  const result = waitForIceGathering(pc, { timeoutMs: 100 });
  pc.addCandidate();
  pc.complete();
  assert.deepEqual(await result, { complete: true, timedOut: false, candidateCount: 1 });
});

test("returns a usable partial description when STUN gathering stalls but host candidates exist", async () => {
  const pc = new FakePeerConnection();
  pc.addCandidate();
  const result = await waitForIceGathering(pc, { timeoutMs: 5 });
  assert.deepEqual(result, { complete: false, timedOut: true, candidateCount: 1 });
});

test("fails with actionable network guidance when no candidates can be gathered", async () => {
  const pc = new FakePeerConnection();
  await assert.rejects(waitForIceGathering(pc, { timeoutMs: 5 }), /could not gather any usable network candidates.*UDP\/firewall\/VPN/i);
});

test("rejects a completed gathering cycle with no usable candidates", async () => {
  const pc = new FakePeerConnection();
  pc.complete();
  await assert.rejects(waitForIceGathering(pc), /could not gather any usable network candidates/i);
});
