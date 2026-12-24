// The stats dialog's arithmetic and markup, apart from the page so a test can
// import them. Drawing the dialog stays in index.html.

// State names and dates are the game's own data, escaped all the same: they
// are the only strings in the dialog that did not come out of the page.
export const esc = s => String(s).replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);

// Rows of [label, size, text], each bar a share of `max`.
export const bars = (rows, max) => rows.map(([label, size, text]) =>
  `<div class="bar"><span>${label}</span><i style="width:${max ? Math.round(100 * size / max) : 0}%"></i><span class="n">${text}</span></div>`).join('');

// A histogram edge is set in miles, so in kilometers it is cut to two figures
// for the label: "under 80 km" rather than "under 81 km".
export const twoFigures = v => { const m = 10 ** (Math.floor(Math.log10(v)) - 1); return Math.floor(v / m) * m; };

// The server counts a streak back from the last finished day; whether that
// run is still going depends on the player's own yesterday, which only the
// page knows. Dates are YYYY-MM-DD, so they compare as strings.
export const liveStreak = (s, yesterday) => s.streak_date >= yesterday ? s.streak : 0;
