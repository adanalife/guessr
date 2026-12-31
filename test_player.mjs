// Cover what the page sends with a guess, and what it makes of the answer.
//
// Worth testing because the body of this one request decides whether a play is
// recorded at all: a daily guess without `date` and `player_id` is scored as
// practice, and practice refuses today's rounds. The browser where that goes
// wrong is the one that refuses storage -- a private window, which nobody
// develops in and CI never opens -- so a store whose every method throws is
// staged here.

import assert from 'node:assert/strict';
import { PLAYER_KEY, alias, playerId, scoreGuess } from './web/player.js';
import { isAlias } from './web/alias.js';

const fakeStore = () => {
  const held = new Map();
  return {
    held,
    getItem: k => (held.has(k) ? held.get(k) : null),
    setItem: (k, v) => { held.set(k, String(v)); },
  };
};
const refusing = {
  getItem() { throw new Error('SecurityError'); },
  setItem() { throw new Error('SecurityError'); },
};

// One answer per call, and a record of what was asked.
let sent = [];
const answer = (status, body) => {
  globalThis.fetch = async (url, opts) => {
    sent.push({ url, opts, body: JSON.parse(opts.body) });
    return new Response(body, { status });
  };
};
const AT = { lat: 41.5, lng: -87.5 };
const guess = date => scoreGuess('clips/a.mp4', AT, date, 1234);

// A daily guess from a browser that refuses storage still goes out as a daily
// guess: dated, under an id that lasts the page's life, and unnamed.
globalThis.localStorage = refusing;
answer(200, '{"points": 4000}');
assert.deepEqual(await guess('2026-08-05'), { points: 4000 });
assert.deepEqual(await guess('2026-08-05'), { points: 4000 });
const [first, second] = sent.map(s => s.body);
assert.equal(first.date, '2026-08-05');
assert.equal(first.handle, null, 'a name that cannot survive a reload is no name');
assert.ok(first.player_id, 'a dated guess with no id is refused by the server');
assert.equal(second.player_id, first.player_id, 'the page id is minted once, not per guess');
assert.equal(playerId(), null);
assert.equal(sent[0].url, 'api/score');
assert.equal(sent[0].opts.method, 'POST');

// With storage, the id and the name are minted on first use and kept.
sent = [];
const store = fakeStore();
globalThis.localStorage = store;
await guess('2026-08-05');
await guess('2026-08-05');
const kept = store.held.get(PLAYER_KEY);
assert.ok(kept && kept !== first.player_id);
assert.deepEqual(sent.map(s => s.body.player_id), [kept, kept]);
assert.equal(playerId(), kept);
assert.ok(isAlias(sent[0].body.handle));
assert.equal(sent[1].body.handle, sent[0].body.handle);
assert.deepEqual(sent[0].body, {
  image: 'clips/a.mp4', lat: 41.5, lng: -87.5,
  date: '2026-08-05', player_id: kept, handle: sent[0].body.handle, elapsed_ms: 1234,
});

// A reroll rides with the next guess.
assert.equal(alias('Quiet Otter'), 'Quiet Otter');
await guess('2026-08-05');
assert.equal(sent[2].body.handle, 'Quiet Otter');

// Practice names nobody and mints nothing: an undated guess is never stored,
// so an id sent with it would only be an identity the round had no use for.
sent = [];
const fresh = fakeStore();
globalThis.localStorage = fresh;
await guess(null);
assert.deepEqual(sent[0].body, { image: 'clips/a.mp4', lat: 41.5, lng: -87.5 });
assert.equal(fresh.held.size, 0);

// A refusal carries the server's wording and says whether trying again can
// help: a 4xx cannot, a 5xx or an error page might.
for (const [status, body, message, final] of [
  [400, '{"error": "that round is not open"}', 'that round is not open', true],
  [404, '{}', 'scoring failed: 404', true],
  [500, '<html>bad gateway</html>', 'scoring failed: 500', false],
  [503, '{"error": "try later"}', 'try later', false],
]) {
  answer(status, body);
  await assert.rejects(guess('2026-08-05'), err => {
    assert.equal(err.message, message);
    assert.equal(err.final, final, `${status} final`);
    return true;
  });
}

console.log('ok: a guess goes out dated and identified with or without storage, and a refusal says whether to retry');
