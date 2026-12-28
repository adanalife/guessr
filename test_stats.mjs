// Cover the stats dialog's helpers: what it escapes, how wide it draws a bar,
// how it rounds a histogram edge, and when it calls a streak over.
//
// Worth testing because each fails quietly. A bar drawn against the wrong
// maximum is still a tidy row of bars; an edge rounded up says "under 81 km"
// for a bucket that stops at 80.5; a streak the server counted through
// yesterday shows as alive to a player who has already missed a day.

import assert from 'node:assert/strict';
import { bars, esc, liveStreak, twoFigures } from './web/stats.js';

// The four characters that can end a text node or an attribute value, and
// nothing else: a state name with an apostrophe or an accent passes through.
assert.equal(esc('<b a="1">&'), '&#60;b a=&#34;1&#34;&#62;&#38;');
assert.equal(esc("Coeur d'Alène"), "Coeur d'Alène");
assert.equal(esc(3), '3', 'a round position is a number and still has to print');
console.log('ok: esc turns markup into text and leaves the rest alone');

// Width is each row's share of the given maximum, to a whole percent.
const html = bars([['a', 1, 'one'], ['b', 3, 'three'], ['c', 0, 'none'], ['d', 2, 'two']], 3);
assert.deepEqual([...html.matchAll(/width:(\d+)%/g)].map(m => m[1]), ['33', '100', '0', '67']);
assert.deepEqual([...html.matchAll(/<span>(.*?)<\/span>.*?<span class="n">(.*?)<\/span>/g)].map(m => [m[1], m[2]]),
  [['a', 'one'], ['b', 'three'], ['c', 'none'], ['d', 'two']], 'a label or a figure landed on the wrong bar');
// A player with no misses in any bucket has a maximum of zero, not a NaN width.
assert.match(bars([['a', 0, '0']], 0), /width:0%/);
assert.equal(bars([], 5), '');
console.log('ok: bars are a share of the maximum, and an empty record draws flat');

// Two figures, always cut down: the label is "under", so rounding up would
// claim guesses the bucket does not hold.
assert.equal(twoFigures(80.4672), 80);
assert.equal(twoFigures(160.9344), 160);
assert.equal(twoFigures(1609.344), 1600);
assert.equal(twoFigures(8.04672), 8);
assert.equal(twoFigures(99.9), 99);
assert.equal(twoFigures(100), 100);
console.log('ok: a kilometer edge is cut down to two figures');

// Alive if the server's last counted day is the player's yesterday or today.
const s = { streak: 4, streak_date: '2026-12-21' };
assert.equal(liveStreak(s, '2026-12-21'), 4, 'played yesterday, not yet today');
assert.equal(liveStreak({ ...s, streak_date: '2026-12-22' }, '2026-12-21'), 4, 'played today');
assert.equal(liveStreak(s, '2026-12-22'), 0, 'missed yesterday');
assert.equal(liveStreak({ ...s, streak_date: '2026-12-31' }, '2027-01-01'), 0, 'a year boundary still orders');
assert.equal(liveStreak({ streak: 0, streak_date: null }, '2026-12-21'), 0, 'never played');
console.log('ok: a streak is over once yesterday went unplayed');
