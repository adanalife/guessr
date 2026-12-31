# Changelog

What changed in the game, release by release. Newest first.

<!-- towncrier release notes start -->

## v1.59.3 — 2026-12-31

### Fixed

- A board row asked for with an absurdly long rank is refused, not an error. ([#650](https://github.com/adanalife/guessr/pull/650))
- A request carrying text no database can store is refused, not an error. ([#650](https://github.com/adanalife/guessr/pull/650))
- Rejecting a round no longer swaps it out from under a player whose first guess landed while the reject was being decided. ([#652](https://github.com/adanalife/guessr/pull/652))

### Behind the scenes

- Tests hold the order of a replayed day's rounds and the range of dates the game accepts. ([#651](https://github.com/adanalife/guessr/pull/651))
- The page's player identity and its scoring request moved into a module with tests of their own, covering a browser that refuses storage. ([#653](https://github.com/adanalife/guessr/pull/653))
- The admin name search and the top-ten achievement gained tests for six cases nothing checked: the row limits, dealt order, the unnamed player, and the smoke run as a rival. ([#654](https://github.com/adanalife/guessr/pull/654))

## v1.59.2 — 2026-12-31

### Fixed

- The chatter card no longer shows an Open on Twitch link on Apple TV, where it had nothing to open. ([#647](https://github.com/adanalife/guessr/pull/647))

## v1.59.1 — 2026-12-28

### Changed

- A game that can't load says "Could not fetch today's game" instead of talking about rounds, in all five languages. ([#645](https://github.com/adanalife/guessr/pull/645))

## v1.59.0 — 2026-12-28

### New

- When the game is down, the page says so and asks you to check back, instead of leaving you with an empty round. ([#643](https://github.com/adanalife/guessr/pull/643))

### Behind the scenes

- The best-days board looks through every game ever played once an hour instead of on every visit. ([#642](https://github.com/adanalife/guessr/pull/642))

## v1.58.0 — 2026-12-26

### New

- The admin stats read takes `?days=N` (1 to 366) in place of a fixed thirty closed dates. ([#638](https://github.com/adanalife/guessr/pull/638))

## v1.57.0 — 2026-12-24

### Fixed

- A guess or think time sent as a number too large for a float is handled like any other out-of-range value instead of failing the request. ([#630](https://github.com/adanalife/guessr/pull/630))
- A request body nested too deeply to parse is answered 400 like any other unparseable body, instead of a 500 and an error report. ([#635](https://github.com/adanalife/guessr/pull/635))
- The owner's map of guesses reads the newest 50,000 pins rather than every one ever dropped. ([#636](https://github.com/adanalife/guessr/pull/636))
- The owner's player search gives each matched player their own row limit, so one long history no longer cuts the next player's games short. ([#636](https://github.com/adanalife/guessr/pull/636))

### Behind the scenes

- The top-up's three replay queries (burned clips, aired images, places already dealt) are tested against the schema. ([#625](https://github.com/adanalife/guessr/pull/625))
- The stats dialog's helpers (escaping, bar widths, kilometer edges, whether a streak is still going) moved to `web/stats.js` and are tested. ([#626](https://github.com/adanalife/guessr/pull/626))
- `/admin/board-marks` answers for `board=best`, so a surface showing the best-days board can put the owner's private names and stars on it. ([#631](https://github.com/adanalife/guessr/pull/631))
- `/api/guesses` and `/admin/board-note` take `board=best`: a best-days rank names one player's one day, so the drilldown returns that day's guesses beside the answers and the note opens for that player. ([#632](https://github.com/adanalife/guessr/pull/632))
- Error reports leave the request's query string out, so a searched player name never reaches Sentry. ([#633](https://github.com/adanalife/guessr/pull/633))
- A Game Center sync stops ranking past months at the first one the player placed in, instead of ranking every month they ever played. ([#634](https://github.com/adanalife/guessr/pull/634))

## v1.56.0 — 2026-12-24

### New

- The guess map shows state lines while it is zoomed out to the whole country, where the basemap draws none. ([#627](https://github.com/adanalife/guessr/pull/627))
- `GET /admin/stats` serves the last thirty closed dates in counts: how many played, how many had played before, and how many reached each round. ([#628](https://github.com/adanalife/guessr/pull/628))

### Behind the scenes

- A PR opened with labels no longer risks a canceled `gates / gates` run blocking its merge: label events run in their own concurrency group. ([#619](https://github.com/adanalife/guessr/pull/619))
- The web palette is written once as `light-dark()` pairs, and a page whose theme script has not run follows the system's light or dark setting. ([#624](https://github.com/adanalife/guessr/pull/624))

## v1.55.0 — 2026-12-23

### Changed

- Linking a device now says how many rounds both devices have played, where only one score can be kept, before you confirm. ([#622](https://github.com/adanalife/guessr/pull/622))

### Behind the scenes

- The owner can look a player up by name and see every game they have played. ([#620](https://github.com/adanalife/guessr/pull/620))
- The game counts how often the About panel is opened and how often each stream link is clicked. It keeps one number per day and nothing about who. ([#621](https://github.com/adanalife/guessr/pull/621))

## v1.54.0 — 2026-12-22

### Changed

- A chatter's card puts the link to their Twitch channel at the bottom, under what they have said. ([#617](https://github.com/adanalife/guessr/pull/617))

### Fixed

- A day that was still loading when the date or the player changed can no longer show up over the new one. ([#618](https://github.com/adanalife/guessr/pull/618))

### Behind the scenes

- Round answers can come from the GPS fix the dashcam recorded beside the picture, not only from the coordinate printed on the frame. ([#613](https://github.com/adanalife/guessr/pull/613))
- `GET /admin/guesses` serves every person's guess as a bare coordinate pair, for a map of where people guess. ([#616](https://github.com/adanalife/guessr/pull/616))

## v1.53.0 — 2026-12-17

### Changed

- `TwitchAuth` takes a `minInterval` (one second unless set), so a test against a stub no longer waits a second per poll. ([#608](https://github.com/adanalife/guessr/pull/608))

### Fixed

- The owner's view of a day in play no longer lists the daily health check as a player, so a note or star lands on the player it was meant for. ([#611](https://github.com/adanalife/guessr/pull/611))

## v1.52.2 — 2026-12-14

### Behind the scenes

- The release's dSYM upload pins Sentry CLI to v3, so it runs again after v4 renamed the command. ([#603](https://github.com/adanalife/guessr/pull/603))

## v1.52.1 — 2026-12-12

### Fixed

- The leaderboards, the stream overlay's board, Game Center's top-ten rank and the nearby-rounds averages no longer count the daily automated test game. ([#596](https://github.com/adanalife/guessr/pull/596))
- A first visit no longer leaves a dead page when the browser refuses to open the welcome dialog as a modal; the dialog opens without its backdrop instead. ([#597](https://github.com/adanalife/guessr/pull/597))
- The stats dialog no longer shows a running streak as 0 during the last hour of the day clocks fall back. ([#598](https://github.com/adanalife/guessr/pull/598))
- In the app's chat, a Spanish greeting like ¡Hola a todos! shows as a normal chat line instead of folding into a command caption. ([#600](https://github.com/adanalife/guessr/pull/600))

## v1.52.0 — 2026-12-11

### New

- GuessrKit's `emoteURL` draws a third-party emote (BetterTTV, 7TV, FrankerFaceZ) from the whole image URL the console's emote table gives for it, so a chat client fed that table can draw those emotes. ([#594](https://github.com/adanalife/guessr/pull/594))

### Behind the scenes

- The button styles pass the weekly CSS lint again. ([#588](https://github.com/adanalife/guessr/pull/588))
- Tests now pin the boards at a month's last days, on tied scores and at the minute a date closes, plus a closed day refusing its own round, weekly Game Center totals across years, swapped-out rounds in progress, dealt order in guesses, and expired link-code previews. ([#593](https://github.com/adanalife/guessr/pull/593))

## v1.51.1 — 2026-11-27

### Fixed

- An opened bot command in the chat reads at the chat's own font size, so the asker's name matches the bot's answer under it. ([#585](https://github.com/adanalife/guessr/pull/585))

### Behind the scenes

- The smoke test reads the best-days board again, now that a release carries it. ([#586](https://github.com/adanalife/guessr/pull/586))

## v1.51.0 — 2026-11-25

### Fixed

- A chat command typed as `! state` or `¡state` folds with the bot's answer like any other command. ([#582](https://github.com/adanalife/guessr/pull/582))

### Behind the scenes

- The game now keeps a record of the best single days anyone has played, ready for the stream to show off. ([#580](https://github.com/adanalife/guessr/pull/580))
- More tests hold the stats page, the nearby-rounds list and a linked device's saved day to the edge cases: a replayed clip, a guess exactly on a distance bucket's edge, a nameless player, and a round saved without its guess. ([#584](https://github.com/adanalife/guessr/pull/584))

## v1.50.0 — 2026-11-19

### New

- The About panel has a Units setting, so the distance on each round's reveal can read in kilometers; it starts from the browser's locale. ([#565](https://github.com/adanalife/guessr/pull/565))
- `/api/near` lists the finished rounds shot closest to a point, nearest first, with the date each was dealt and how far off the field was on average. ([#577](https://github.com/adanalife/guessr/pull/577))
- A stats dialog in the About panel ("Your stats"): games, streaks, averages, your best and worst, a histogram of how far off you land, and your points by round, by state and by month, read from the new `POST /api/stats`. ([#578](https://github.com/adanalife/guessr/pull/578))

### Changed

- The web game honors the Reduce Motion setting: the map jumps to each answer instead of gliding there, and zooming and flinging the map snap rather than animate. ([#564](https://github.com/adanalife/guessr/pull/564))
- Every button gives a little press when you tap or click it. ([#572](https://github.com/adanalife/guessr/pull/572))
- The guess pin on the map can be dragged to adjust it, until the guess is submitted. ([#573](https://github.com/adanalife/guessr/pull/573))
- Web: Share opens the system share sheet where the browser has one, and copies to the clipboard where it does not. ([#579](https://github.com/adanalife/guessr/pull/579))

### Fixed

- Rounds replayed on a past date come back in the order they were played. ([#561](https://github.com/adanalife/guessr/pull/561))
- The day's result is counted, and the App Clip's install offer shown, once per day rather than every time you return to the Play tab. ([#562](https://github.com/adanalife/guessr/pull/562))
- The app opens a day you started on another device at the round you reached, instead of briefly showing round 1, and no longer shows a connection error when a load is interrupted. ([#566](https://github.com/adanalife/guessr/pull/566))
- After linking a device, the page shows and shares the linked player's rounds for today instead of the ones this browser played. ([#568](https://github.com/adanalife/guessr/pull/568))
- On a tablet or touch-screen laptop the map is a full pane beside the footage instead of a small corner map that grows only under a mouse. ([#575](https://github.com/adanalife/guessr/pull/575))
- The answer pin and the line to it take the color of the round's score, the same color the round has on the end-of-game map, instead of always showing green. ([#576](https://github.com/adanalife/guessr/pull/576))

### Behind the scenes

- Every update now records how much of the game's server code its tests exercise. ([#559](https://github.com/adanalife/guessr/pull/559))
- The TestFlight setup check treats empty beta review notes as already in place, so it reads clean instead of proposing the same change every run. ([#560](https://github.com/adanalife/guessr/pull/560))
- Opening the in-app stream leaves music or podcasts already playing on your phone running while the player is muted. ([#563](https://github.com/adanalife/guessr/pull/563))
- Guess timing in the app's analytics now matches the thinking time the game records, without the network wait. ([#567](https://github.com/adanalife/guessr/pull/567))
- The monthly and daily leaderboards reuse the previous board's ranking for up to a minute instead of re-reading it on every request. ([#569](https://github.com/adanalife/guessr/pull/569))
- The app lets go of the App Clip's copy of your player once it has taken that player as its own, so a later device link doesn't try to merge the clip's plays a second time. ([#570](https://github.com/adanalife/guessr/pull/570))
- The owner can star and label a player on the day still being played, not only once it has closed. ([#574](https://github.com/adanalife/guessr/pull/574))

## v1.49.0 — 2026-11-18

### Behind the scenes

- The app sets Sentry breadcrumb data key by key, ahead of the SDK making the whole-dictionary setter read-only. ([#547](https://github.com/adanalife/guessr/pull/547))
- The live game is now checked once a day, so a day with no playable game gets noticed without waiting for a player to report it. ([#555](https://github.com/adanalife/guessr/pull/555))
- The daily check of the live game now plays under a name, so it reads as a player on the boards rather than as anonymous. ([#556](https://github.com/adanalife/guessr/pull/556))
- The chat's long-press menu can open a chatter's profile, for apps built on the shared chat code that show one. ([#557](https://github.com/adanalife/guessr/pull/557))

## v1.48.1 — 2026-11-15

### Behind the scenes

- The app clears its round and clip Sentry tags on a step with no round, so an error after the day turns over is not filed under yesterday's clip. ([#549](https://github.com/adanalife/guessr/pull/549))

## v1.48.0 — 2026-11-06

### Changed

- Chat emotes come from one shared image cache, so an emote you've already seen draws straight away when its line scrolls back or you open the emote picker, and VoiceOver reads it as its name. ([#545](https://github.com/adanalife/guessr/pull/545))

## v1.47.0 — 2026-11-04

### Changed

- The finished day's total and share text sit at the top of the page under a compact title, with the map of the rounds below them. ([#536](https://github.com/adanalife/guessr/pull/536))

### Fixed

- Throwing out a round can no longer take the next day's rounds while someone is already playing that day. ([#538](https://github.com/adanalife/guessr/pull/538))
- Signing out of Twitch in the app sticks, even if the app was renewing the login at that moment. ([#539](https://github.com/adanalife/guessr/pull/539))
- A guess sent just before midnight no longer counts as a round of the next day in the app. ([#541](https://github.com/adanalife/guessr/pull/541))
- The app's privacy manifest now declares the storage it shares with the App Clip. ([#542](https://github.com/adanalife/guessr/pull/542))
- A date at the far ends of the calendar gets a clear error instead of a server failure. ([#543](https://github.com/adanalife/guessr/pull/543))

### Behind the scenes

- A test keeps the Game Center leaderboard and achievement IDs the same in the server, the App Store Connect setup script and the achievement-image renderer. ([#527](https://github.com/adanalife/guessr/pull/527))
- CI: the weekly spelling sweep passes again — a chat test no longer uses `ans` as a line ID, which codespell 2.4 reads as a misspelling. ([#528](https://github.com/adanalife/guessr/pull/528))
- The App Store listing submits 1.46.0. ([#532](https://github.com/adanalife/guessr/pull/532))
- The App Store screenshots wait for the app to draw each screen, and Settings shows the release's version. ([#533](https://github.com/adanalife/guessr/pull/533))
- The CI steps that mint the automation app's token identify the app by its client ID, the input the token action recommends. ([#537](https://github.com/adanalife/guessr/pull/537))
- The app no longer reads the hidden-chatter list early test builds saved. ([#540](https://github.com/adanalife/guessr/pull/540))

## v1.46.0 — 2026-11-03

### Behind the scenes

- A replayed day is only ever one whose every round has its answer, so a replay can always be scored. ([#521](https://github.com/adanalife/guessr/pull/521))
- The App Store screenshots include an unfolded iPhone Duo, so the product page shows the optimized-for-iPhone-Duo badge. ([#523](https://github.com/adanalife/guessr/pull/523))
- The App Store listing submits 1.45.0. ([#523](https://github.com/adanalife/guessr/pull/523))
- The screenshot run opens DeviceHub, Xcode 27.1's simulator app, and waits for the iPhone Duo to be unfolded there. ([#524](https://github.com/adanalife/guessr/pull/524))
- The admin month view names each closed date's winner with the owner's private name for them, beside the drawn one. ([#529](https://github.com/adanalife/guessr/pull/529))
- A board-row note, star or private name sent with expect_name is refused 409 when that rank no longer names that player. ([#530](https://github.com/adanalife/guessr/pull/530))

## v1.45.0 — 2026-10-28

### New

- If the schedule ever runs dry, the daily game replays a whole finished day (a year-old one when there is one) instead of showing no game. ([#520](https://github.com/adanalife/guessr/pull/520))

### Changed

- An upcoming day stays reviewable and editable until someone plays it, instead of freezing the moment it opens. Today's rounds are no longer cached by the browser, so a swap reaches a player who loaded them earlier. ([#515](https://github.com/adanalife/guessr/pull/515))
- On an iPad or an unfolded iPhone Duo, the whole clip shows, letterboxed rather than cropped, and the map waits small in the corner until tapped, as on a sideways iPhone. ([#517](https://github.com/adanalife/guessr/pull/517))
- On an iPhone held on its side, the clip fills the screen and the map waits small in the corner; tapping it opens a panel down the side with the guess button under it. ([#517](https://github.com/adanalife/guessr/pull/517))

### Fixed

- Switching between practice and today's game quickly, or after a practice load fails, no longer leaves the wrong game on the board or refuses every guess. ([#483](https://github.com/adanalife/guessr/pull/483))
- The nightly staging mirror leaves dates that are already open alone, so a short open date no longer makes it replace the rest of staging's schedule and then fail. ([#489](https://github.com/adanalife/guessr/pull/489))
- The weekly production top-up no longer refuses to run over a short date that is already open, which nothing can fill, so the schedule keeps its depth. ([#491](https://github.com/adanalife/guessr/pull/491))
- A top-up never redraws the exact moment a past day already aired, so a replayed clip can't ship a short day or move a played round's answer. ([#493](https://github.com/adanalife/guessr/pull/493))

### Behind the scenes

- GuessrKit builds for watchOS, so tempomat's Watch app can share its chat and Twitch types ([#518](https://github.com/adanalife/guessr/pull/518))
- CI: the GuessrKit Linux tests run on Ubuntu 24.04 again (there's no Swift toolchain for 26.04 yet), and only the gates job may post commit statuses. ([#519](https://github.com/adanalife/guessr/pull/519))

## v1.44.0 — 2026-10-24

### Behind the scenes

- The stream's leaderboards know where each player stood the day before, so they can show who climbed and who slipped. ([#513](https://github.com/adanalife/guessr/pull/513))

## v1.43.0 — 2026-10-24

### New

- Chat folds a viewer's command and the bot's answer into one small line; tap it to read the answer in full. ([#509](https://github.com/adanalife/guessr/pull/509))
- Settings shows which version of the app you have, at the bottom. ([#511](https://github.com/adanalife/guessr/pull/511))

### Fixed

- When linking a second device, the confirmation says your plays will be merged with the other player, the same words the comparison screen uses. ([#510](https://github.com/adanalife/guessr/pull/510))
- The app's first loading screen fills the page behind the spinning mark, instead of showing it in a band of a different shade. ([#512](https://github.com/adanalife/guessr/pull/512))

### Behind the scenes

- The App Store listing submits 1.41.0, with its release notes and a review note on launching the App Clip. ([#505](https://github.com/adanalife/guessr/pull/505))
- The App Store listing submits 1.42.0. ([#506](https://github.com/adanalife/guessr/pull/506))
- Planning the App Store listing right after uploading the App Clip header image no longer offers to replace the same image while Apple is still processing it. ([#507](https://github.com/adanalife/guessr/pull/507))

## v1.42.0 — 2026-10-23

### Fixed

- Scanning the website's Link a device QR code with the camera opens the side-by-side comparison in the app, rather than only opening the app. ([#500](https://github.com/adanalife/guessr/pull/500))

### Behind the scenes

- The App Clip's store card (its subtitle, Play button and header image) is set up from the repo along with the rest of the App Store listing. ([#501](https://github.com/adanalife/guessr/pull/501))
- Every TestFlight build of the app gets its App Clip launch entries as part of the release. ([#503](https://github.com/adanalife/guessr/pull/503))
- GuessrKit's chatter card takes a details slot, label/value rows an app fills with what it knows of the chatter beyond Twitch. ([#504](https://github.com/adanalife/guessr/pull/504))

## v1.41.0 — 2026-10-23

### Changed

- GuessrKit exposes its chat bot list, mention rule and badge chips over plain values, so tempomat drops its copies. ([#498](https://github.com/adanalife/guessr/pull/498))

## v1.40.0 — 2026-10-23

### Changed

- GuessrKit's reply threading works over any line type that names its message and parent keys, so tempomat can share it. ([#495](https://github.com/adanalife/guessr/pull/495))
- The chat's jump-to-bottom button shows whenever you've scrolled up, reading "latest" when nothing new has arrived. ([#496](https://github.com/adanalife/guessr/pull/496))

## v1.39.0 — 2026-10-23

### Changed

- In the app's chat, a reply (and the bot's answer to a command) now sits under the message it answers instead of as a new line quoting it. ([#494](https://github.com/adanalife/guessr/pull/494))

### Fixed

- The live view on YouTube falls back to its watch link when the stream lookup stalls, instead of staying black. ([#482](https://github.com/adanalife/guessr/pull/482))
- The Link a device panel still shows the typed link code when the QR library fails to load, and hides the empty QR box. ([#485](https://github.com/adanalife/guessr/pull/485))
- The app names Washington, DC under a pin there, and Siri can guess it ([#487](https://github.com/adanalife/guessr/pull/487))

### Behind the scenes

- The check that guards a new round set before it ships now holds even when Python runs with optimizations switched on, instead of quietly passing everything. ([#484](https://github.com/adanalife/guessr/pull/484))
- The local development server answers a backwards byte range with the whole clip instead of an empty partial response. ([#486](https://github.com/adanalife/guessr/pull/486))
- Generating new rounds refuses to schedule onto a date players may already be able to open, rather than quietly filling gaps in a live day. ([#488](https://github.com/adanalife/guessr/pull/488))

## v1.38.0 — 2026-10-21

### New

- Linking a browser to another device shows both players side by side (name, points, days played, last played) before anything merges, on a typed code or a scanned link alike. ([#479](https://github.com/adanalife/guessr/pull/479))
- The app has an external TestFlight group with a public link, and every release build is submitted to it for Beta App Review, so a tester no longer needs an App Store Connect account. ([#481](https://github.com/adanalife/guessr/pull/481))

## v1.37.0 — 2026-10-21

### Changed

- Linking a device in the app, by QR code or typed code, opens a screen that sets this device and the other player side by side, with one button to play as that player and one to keep playing as this device. ([#468](https://github.com/adanalife/guessr/pull/468))

### Fixed

- The daily game plays in a browser that blocks site storage, and on a phone that opens the game over a local network address. Before, the first round stopped with an error. ([#471](https://github.com/adanalife/guessr/pull/471))
- Linking two devices keeps the name a player is known by on the leaderboard. ([#476](https://github.com/adanalife/guessr/pull/476))
- In the app, linking to your other device mid-day shows that player's scores for today, not this device's old ones. Entering a code works after you've started the day too. ([#477](https://github.com/adanalife/guessr/pull/477))
- A Twitch outage, or a connection dropped partway through renewing the login, keeps you signed in. ([#478](https://github.com/adanalife/guessr/pull/478))

### Behind the scenes

- A copy of upcoming answers that a staging sync writes can no longer be committed by accident. ([#469](https://github.com/adanalife/guessr/pull/469))
- Previewing a new batch of rounds can no longer publish an older batch by mistake. ([#470](https://github.com/adanalife/guessr/pull/470))
- The monthly leaderboard reads only the month it shows, rather than every game ever played. ([#472](https://github.com/adanalife/guessr/pull/472))
- Signing in to Twitch fails plainly, rather than half-working, when Twitch doesn't say whose account it is. ([#473](https://github.com/adanalife/guessr/pull/473))
- Using the Siri guess no longer signs the app out of Twitch. ([#473](https://github.com/adanalife/guessr/pull/473))
- Busy chat takes less work to keep up with. ([#474](https://github.com/adanalife/guessr/pull/474))

## v1.36.0 — 2026-10-20

### New

- Before linking two devices, the preview can report each player's days played, last play date, and how many duplicate rounds the merge would drop, including for links opened from a QR code. ([#464](https://github.com/adanalife/guessr/pull/464))
- The App Clip offers the full app in an App Store banner once the day's rounds are finished. ([#465](https://github.com/adanalife/guessr/pull/465))
- Scanning the website's link-a-device QR code in the app compares both players' points, days played and last play before joining, and says so when the code is this device's own player. ([#466](https://github.com/adanalife/guessr/pull/466))

### Fixed

- Reinstalling the app after playing in the App Clip keeps the plays made in the clip, moving them onto the player the app already had. ([#466](https://github.com/adanalife/guessr/pull/466))

## v1.35.1 — 2026-10-20

### New

- `task asc:listing` prints What's New in full before writing it, and warns when a version after the first has none. ([#459](https://github.com/adanalife/guessr/pull/459))

### Changed

- The App Store build leaves out the Watch tab, which stays in Debug builds until it goes through review on its own. ([#460](https://github.com/adanalife/guessr/pull/460))

### Fixed

- `task asc:listing` creates the next App Store version after a release instead of stopping at the locked app info, and refuses a version that is already on the store. ([#459](https://github.com/adanalife/guessr/pull/459))
- The app's privacy manifest declares the gameplay steps it reports to Sentry as Product Interaction, not linked to the player. ([#461](https://github.com/adanalife/guessr/pull/461))
- `task ios:dsyms` retries the Sentry upload a few times, two minutes apart, when Sentry's API is unavailable. ([#462](https://github.com/adanalife/guessr/pull/462))

## v1.35.0 — 2026-10-20

### Behind the scenes

- Game Center scores and achievements go to the live boards now that the app is on the App Store. ([#364](https://github.com/adanalife/guessr/pull/364))
- Run the changelog fragment-numbering self-test on every PR, so a break shows up in review rather than on the next release PR. ([#453](https://github.com/adanalife/guessr/pull/453))
- The app reports iOS's own hang and crash diagnostics (MetricKit) to Sentry, plus a daily count of how its runs ended. ([#456](https://github.com/adanalife/guessr/pull/456))
- Every app error now says which date, round and clip the player was on, and each step of a day's play (loaded, round shown, guessed, result, shared) is logged, so drop-off between them can be counted. ([#458](https://github.com/adanalife/guessr/pull/458))

## v1.34.0 — 2026-10-16

### New

- The owner-only board-row admin route also reads and writes a private name and a star for a player, and `/admin/board-marks` returns them for every row of a board, so the console can show its own label for a player without publishing it. ([#451](https://github.com/adanalife/guessr/pull/451))

### Behind the scenes

- `task changelog:add` takes the entry as a required `MSG="…"` and writes the fragment whole, rather than opening an editor or leaving towncrier's placeholder to fill in. ([#448](https://github.com/adanalife/guessr/pull/448))

## v1.33.0 — 2026-10-15

### Changed

- Rounds draw only from clips someone has reviewed: a season-2 clip that finished the pipeline unreviewed stays out of the game until it is ruled on. ([#449](https://github.com/adanalife/guessr/pull/449))

## v1.32.0 — 2026-10-15

### Changed

- The owner-only board-note read also carries the handle the player drew, so a note editor can show who sits behind an alias. ([#445](https://github.com/adanalife/guessr/pull/445))

## v1.31.0 — 2026-10-14

### New

- Add your info here ([#443](https://github.com/adanalife/guessr/pull/443))

### Behind the scenes

- The guess button reads the pinned state from MapKit instead of the `CLGeocoder` API that iOS 26 deprecates. ([#439](https://github.com/adanalife/guessr/pull/439))

## v1.30.0 — 2026-10-12

### New

- **A daily guess records how long the player took over the round.** The page and the app send `elapsed_ms` with each daily play, stored in a new `plays.elapsed_ms` column for statistics (`stats.sql` reads it) and never returned by any route. ([#431](https://github.com/adanalife/guessr/pull/431))
- The app's loading mark opens by spinning in place — once, then twice — before it rolls off and into its lanes, so a short wait shows the whole gesture instead of a wheel already mid-roll. ([#432](https://github.com/adanalife/guessr/pull/432))
- The app's Watch tab shows the channel's Twitch chat without signing in, read-only, with a button to sign in and join the conversation. ([#437](https://github.com/adanalife/guessr/pull/437))

### Changed

- **Round generation draws from one trip's corpus and says what it drops.** `make_rounds.py --corpus s1|s2|s2fast` (default `s1`) filters the scored pool on `videos.corpus`, so a season-2 row can't eat a `--pool` draw while its clip is parked elsewhere, and a scored clip missing from the corpus directory is reported instead of silently shrinking the set. ([#428](https://github.com/adanalife/guessr/pull/428))
- The app's Chat tab is now part of the Watch tab, under the stream, and the stream can be hidden to give the chat the whole screen. ([#437](https://github.com/adanalife/guessr/pull/437))

### Fixed

- The app no longer reports a clip or request that failed because the device has no connection (airplane mode, Wi-Fi off, cellular data off) to Sentry, so being offline stops filing errors that aren't bugs. ([#433](https://github.com/adanalife/guessr/pull/433))
- The weekly round batch now logs Postgres's error when its scoring query fails, instead of a traceback with no cause. ([#436](https://github.com/adanalife/guessr/pull/436))
- The YouTube stream on the watch page starts playing on its own, muted, instead of waiting on a tap. ([#437](https://github.com/adanalife/guessr/pull/437))

## v1.29.0 — 2026-10-07

### New

- The app's finished-day screen counts a streak of consecutive days played to the end, from two days on, kept on the server so it follows the player across a reinstall. ([#409](https://github.com/adanalife/guessr/pull/409))
- The iOS app rolls the A Dana Life mark across the clip while it loads, and across the screen while the day's rounds load, in place of a blank grey slot. ([#413](https://github.com/adanalife/guessr/pull/413))
- The iOS app gets a Watch tab: the stream live on Twitch or YouTube, with the channel's chat under it for a signed-in login. Served by a new `watch.html` on the site, which is also where any page that wants the live stream can embed it from. ([#422](https://github.com/adanalife/guessr/pull/422))
- The website's Link a device QR code opens the iOS app when it is installed, and links the two devices from there, rather than opening Safari. ([#424](https://github.com/adanalife/guessr/pull/424))
- A link to guessr.dana.lol, or the site's QR code, plays today's rounds as an App Clip on an iPhone with no app installed; installing the app afterwards keeps the clip's player and plays. ([#425](https://github.com/adanalife/guessr/pull/425))

### Changed

- The loading mark rolls along a new lane each time it crosses, passing under the "Loading…" text rather than following the same line every time. ([#418](https://github.com/adanalife/guessr/pull/418))

### Fixed

- The guess button keeps naming the last state while the pin moves, rather than flashing a plain "Guess" before it names the new one. ([#402](https://github.com/adanalife/guessr/pull/402))
- A clip that fails to load in the app, or a round or a guess that never reaches the server, is reported to Sentry, so an outage players see shows up as an issue. ([#405](https://github.com/adanalife/guessr/pull/405))
- The app reports a failed request to Sentry as its own issue per status and endpoint, so one endpoint's 500s don't hide another's. ([#406](https://github.com/adanalife/guessr/pull/406))
- The API forwarder retries a broken Worker isolate for the iOS app too: Cloudflare answers a JSON request's 1101 as a JSON problem object, which the retry recognizes alongside the text page. ([#408](https://github.com/adanalife/guessr/pull/408))
- The app's Chat tab keeps saving its last lines once a busy chat fills it, so a message a mod deleted no longer comes back after a relaunch, and signing out mid-connect no longer leaves a chat socket open. ([#411](https://github.com/adanalife/guessr/pull/411))
- The loading mark leaves the clip once it starts playing, rather than rolling over it for the rest of the round, and a clip that fails to load is retried again as intended. ([#414](https://github.com/adanalife/guessr/pull/414))
- The iPhone app moves on to the new day when it comes back the next day: the Play tab shows the new rounds rather than the day before's score until it is force quit, the boards and Settings read today's state again, and the icon badge returns at midnight while the app is open. ([#417](https://github.com/adanalife/guessr/pull/417))

### Behind the scenes

- The App Store review notes answer App Review's request for the app's purpose, setup, external services and regional behavior. ([#404](https://github.com/adanalife/guessr/pull/404))
- GuessrKit's in-memory login and player stores are guarded by a compiler-checked Mutex, and its API calls build their JSON POSTs in one place. ([#412](https://github.com/adanalife/guessr/pull/412))
- The clip player, the loading mark and the page colors live in GuessrKit, so tempomat's round previews draw clips the same way the app does. ([#413](https://github.com/adanalife/guessr/pull/413))
- The accent color, the serif navigation titles and the ink play button live in GuessrKit beside the page colors, so tempomat can draw in the same style as the app. ([#415](https://github.com/adanalife/guessr/pull/415))
- Releasing the app now sends its debug symbols to Sentry, so a crash report names the app's own code instead of raw addresses. ([#419](https://github.com/adanalife/guessr/pull/419))
- The Watch tab is behind a `WATCH` compilation condition, on in every build for now, so a store submission can leave it out with one line in `app/Guessr.xcconfig`. ([#423](https://github.com/adanalife/guessr/pull/423))

## v1.28.0 — 2026-10-03

### Behind the scenes

- An exception the server does not catch now reaches Sentry, so a 500 a player hits shows up with its stack trace. ([#400](https://github.com/adanalife/guessr/pull/400))

## v1.27.1 — 2026-10-03

### Fixed

- Clips stream from R2 through Pages again rather than through the Python Worker, so a broken Python isolate can no longer leave a round's video blank. ([#399](https://github.com/adanalife/guessr/pull/399))

### Behind the scenes

- The App Store listing submits 1.27.0. ([#396](https://github.com/adanalife/guessr/pull/396))
- The App Store listing carries its copyright line, which App Store Connect requires before review. ([#398](https://github.com/adanalife/guessr/pull/398))

## v1.27.0 — 2026-10-02

### Changed

- The Pages Functions are gone: the Python Worker is the only backend, `task dev` serves the game under uvicorn from a sqlite file, and `task test:integration` runs the HTTP contract against that stack. The Worker's `workers.dev` hostname is switched off. ([#341](https://github.com/adanalife/guessr/pull/341))
- Settings no longer has a Game Center section. Scores and achievements still reach Game Center as you play, and the achievement toast still shows up. ([#395](https://github.com/adanalife/guessr/pull/395))

### Fixed

- A round whose clip fails to load tries it again rather than staying a black panel. ([#392](https://github.com/adanalife/guessr/pull/392))
- A round, score or leaderboard that hits a server instance that started up broken is tried again instead of failing. ([#393](https://github.com/adanalife/guessr/pull/393))

### Behind the scenes

- The App Store listing has Travel as its secondary category. ([#391](https://github.com/adanalife/guessr/pull/391))

## v1.26.0 — 2026-10-02

### Changed

- Settings › Twitch lists the chatters you hid by name, so you can show one again without showing them all. ([#381](https://github.com/adanalife/guessr/pull/381))
- The app's Settings no longer has a Language row that sent you out to iOS Settings; the app follows the device language, or the one picked under iOS Settings › Guessr. ([#385](https://github.com/adanalife/guessr/pull/385))
- In the app's Settings, the imperial/metric choice sits under Appearance. ([#386](https://github.com/adanalife/guessr/pull/386))
- The chat tab's "Connecting…" line sits centered and a little higher, clear of the message box. ([#387](https://github.com/adanalife/guessr/pull/387))
- The Bullseye achievement asks for a pin within 5 miles of the van, and says so in miles. ([#389](https://github.com/adanalife/guessr/pull/389))
- A green round lands with a bigger buzz that swells as the points count up, and a trophy round with a wild one. ([#390](https://github.com/adanalife/guessr/pull/390))

### Fixed

- `task asc:listing` sends an age-rating question answered no instead of leaving it unanswered. ([#374](https://github.com/adanalife/guessr/pull/374))
- The app spells Alaska, Michigan and Emotes the Czech and Spanish way, and every French, Spanish and Czech string in its catalog is marked translated. ([#380](https://github.com/adanalife/guessr/pull/380))
- Asking Siri to guess while signed out of Twitch offers to open Guessr on Settings instead of failing. ([#383](https://github.com/adanalife/guessr/pull/383))
- A chat connect that fails partway closes its socket before retrying, instead of leaving it open and subscribed until Twitch refuses every reconnect after it. ([#388](https://github.com/adanalife/guessr/pull/388))

### Behind the scenes

- The App Store subtitle reads "Where was this clip filmed?". ([#376](https://github.com/adanalife/guessr/pull/376))
- The age rating answers the contests question as a frequency, the type App Store Connect expects. ([#377](https://github.com/adanalife/guessr/pull/377))
- The age rating answers age assurance and age-restricted social media, which App Store Connect now requires. ([#378](https://github.com/adanalife/guessr/pull/378))
- The first App Store version goes out without release notes, which App Store Connect refuses on a first version. ([#379](https://github.com/adanalife/guessr/pull/379))
- The App Store screenshots leave out the leaderboard, which a player without a login never sees. ([#382](https://github.com/adanalife/guessr/pull/382))
- The app's chat socket loop — moving on a reconnect, resubscribing after a dead socket, the keepalive watchdog and the backoff — is covered by tests over a scripted socket. ([#384](https://github.com/adanalife/guessr/pull/384))

## v1.25.1 — 2026-10-02

### Changed

- The App Store build leaves out the Twitch sign-in, the Chat tab and the Siri guess; Debug builds keep them, and they return in a later release. ([#373](https://github.com/adanalife/guessr/pull/373))

### Behind the scenes

- The App Store screenshot script waits long enough for the iPad reveal. ([#368](https://github.com/adanalife/guessr/pull/368))
- The App Review demo account is a plain Twitch viewer, not a channel moderator. ([#369](https://github.com/adanalife/guessr/pull/369))
- The App Review notes explain Twitch's emailed sign-in code and that any Twitch account works. ([#371](https://github.com/adanalife/guessr/pull/371))
- The App Store name is "A Dana Life: Guessr"; the icon still reads Guessr. ([#372](https://github.com/adanalife/guessr/pull/372))

## v1.25.0 — 2026-10-01

### New

- A Privacy Policy link in Settings, and the privacy manifest the App Store asks every app for. ([#361](https://github.com/adanalife/guessr/pull/361))
- In the app, hold a chat line to hide that chatter on your device or report them on Twitch; Settings brings hidden chatters back. ([#362](https://github.com/adanalife/guessr/pull/362))

### Changed

- The app's reveal card gives the distance alone; when a clip was filmed stays on the finished day's replay sheet. ([#365](https://github.com/adanalife/guessr/pull/365))
- The app's opening question, shown before the day's first score, is centered and set a size smaller. ([#366](https://github.com/adanalife/guessr/pull/366))

### Behind the scenes

- The App Store listing is written from a file in the repo, and the store screenshots come off the simulator by script. ([#367](https://github.com/adanalife/guessr/pull/367))

## v1.24.0 — 2026-10-01

### New

- Game Center on the iOS app: lifetime and monthly leaderboards and five achievements, submitted by the server from the plays it recorded rather than by the app, so a modified client cannot claim a score the game never gave it. ([#348](https://github.com/adanalife/guessr/pull/348))
- The app's Daily reminders settings switch the unplayed-today badge and the reminder notification on separately, so a player can have the badge without the notification. ([#353](https://github.com/adanalife/guessr/pull/353))
- The app shows an "Achievement unlocked" toast naming each Game Center achievement a play just completed, since achievements the server submits never raise Apple's own banner. ([#354](https://github.com/adanalife/guessr/pull/354))
- A language picker on the web (in About) and in the app (in Settings), so a player can choose a language other than the one their browser or phone asks for. ([#355](https://github.com/adanalife/guessr/pull/355))

### Changed

- The app's leaderboard page is titled Leaderboard. ([#350](https://github.com/adanalife/guessr/pull/350))
- The app's maps draw each guess-to-answer line thin and solid instead of dashed. ([#351](https://github.com/adanalife/guessr/pull/351))
- The app's Settings choose units as Imperial or Metric, and label the follow-the-system appearance Auto. ([#352](https://github.com/adanalife/guessr/pull/352))
- The app's device linking explains itself: the row reads "Playing on another device?" and says what linking does before it shows a code, a help button brings the explanation back, the code copies on a tap, and entering another device's code no longer waits for a code of this device's own. ([#357](https://github.com/adanalife/guessr/pull/357))
- The app's finished-day screen shows the A Dana Life mark beside its serif "Guessr" title. ([#359](https://github.com/adanalife/guessr/pull/359))
- The app moves the way iOS does: a clip pinched or panned past its limits stretches and springs back, full screen grows out of the clip, the map flies to the answer on a reveal, and a chat line highlights as it is pressed. ([#360](https://github.com/adanalife/guessr/pull/360))

### Fixed

- GuessrKit builds on Linux again. corelibs-Foundation has no localized-string initializer for the translations to use, so on Linux the English text stands in. ([#346](https://github.com/adanalife/guessr/pull/346))
- The app lets go of a clip's video player once the clip leaves the screen, so a long session no longer runs out of players and draws the score screen's replays as black rectangles. ([#349](https://github.com/adanalife/guessr/pull/349))
- An abandoned Twitch sign-in in the app no longer leaves a raw cancellation error under the button. ([#356](https://github.com/adanalife/guessr/pull/356))
- The app's chat refreshes its Twitch login before each reconnect, so a chat left open past the token's four-hour life reconnects instead of failing to subscribe. ([#358](https://github.com/adanalife/guessr/pull/358))

## v1.23.0 — 2026-10-01

### New

- Linking a device by code now says who you are about to become first: the player the code belongs to and their total, and the player this device plays as today, before anything moves. On the web and in the app. ([#327](https://github.com/adanalife/guessr/pull/327))
- A day you started on one device carries on from the same round on another: link the two, or just open the app where you left off, and the rounds you have already played are there with their scores. ([#328](https://github.com/adanalife/guessr/pull/328))
- Chat opens on the last lines from your previous visit, dimmed under a rule, instead of a blank page while the live ones arrive. ([#329](https://github.com/adanalife/guessr/pull/329))
- Double tap the clip in the iOS app to watch it full screen; double tap again or tap the close button to return. ([#333](https://github.com/adanalife/guessr/pull/333))
- Mods can give a reason when timing someone out or banning them: the Time out menu has a "With a reason…" item, and the ban confirmation takes one too. Twitch shows it to the other mods and to the person it was about. ([#339](https://github.com/adanalife/guessr/pull/339))
- The app and the web game speak French, Spanish, Russian and Czech, following the device or browser language. ([#344](https://github.com/adanalife/guessr/pull/344))

### Changed

- The iOS app's Settings gives Appearance its own section, orders it Light, Dark, System, and shows the kilometers choice as a switch. ([#332](https://github.com/adanalife/guessr/pull/332))
- The iOS app's Link a device shows a tappable guessr.dana.lol link and a Temporary code, and offers Enter your code only once a code is showing. ([#334](https://github.com/adanalife/guessr/pull/334))
- The leaderboards never come up empty: until someone plays this month, the board shows last month's standings, and the daily board shows the last day anyone played. The heading names the month or day you are looking at. ([#337](https://github.com/adanalife/guessr/pull/337))

### Fixed

- Signing in with Twitch opens the Chat tab on iPad too, as it does on iPhone. ([#330](https://github.com/adanalife/guessr/pull/330))
- A chatter's card shows their recent messages only to the channel's mods and owner. ([#331](https://github.com/adanalife/guessr/pull/331))
- On iPad, the score card after a guess lines up with the map above it, and the whole reveal fits on screen in landscape. ([#335](https://github.com/adanalife/guessr/pull/335))
- On iPad, the Boards and Settings titles line up with the column below them instead of sitting at the screen's edge. ([#336](https://github.com/adanalife/guessr/pull/336))
- A production release now proves the Worker's cold isolates start before the site deploys, redeploying the Worker once when a version comes up with a bad memory snapshot — the failure that answered 500 to a phone's scores and to tripbot's board read on the evening of the cutover. Staging has had the same guard since 1.21.0; both tiers now share one action. ([#343](https://github.com/adanalife/guessr/pull/343))

### Behind the scenes

- Each play now remembers whether it came from the website or the app (and which kind of device), so we can tell whether app players score differently. Nothing finer than that is kept, and it never shows up on a board. ([#338](https://github.com/adanalife/guessr/pull/338))
- When new rounds are published, a short note lands in the team's Discord saying how far ahead the game is scheduled. ([#340](https://github.com/adanalife/guessr/pull/340))

## v1.22.0 — 2026-09-30

### New

- Mods rule on the AutoMod queue from the app: a held message shows above the composer with why AutoMod held it and Allow / Deny. The line menu grows Warn (with a reason), and the composer a menu that switches slow, followers-only, subscribers-only, emote-only and unique-message modes. Three new scopes come with it, so every mod is asked to log in again to moderate. ([#320](https://github.com/adanalife/guessr/pull/320))
- The iOS app's Settings adds a kilometers toggle and a System / Light / Dark appearance picker (dark by default), and links other devices from the name section. ([#322](https://github.com/adanalife/guessr/pull/322))
- The iOS app asks "Where was this dashcam clip taken?" until the first round scores, and the guess button names the state under the pin ("Guess Oklahoma"). ([#323](https://github.com/adanalife/guessr/pull/323))
- The iPhone app's play map has zoom buttons, the reveal frames both pins without a label on the answer, and a tap on the clip names its zoom gestures. ([#324](https://github.com/adanalife/guessr/pull/324))

### Changed

- Chat's connection status leaves out the channel name, the user card's message list is titled "Recent messages", and player-facing copy in the app and on the web uses no em-dashes. ([#321](https://github.com/adanalife/guessr/pull/321))
- The iPhone day result counts down to the next daily ("Play again in 6 h, 10 min"), drops the rounds table for the map pins, fits the replay sheet to its clip, lets "Copied" reset, and shows distances in kilometers when Settings asks. ([#325](https://github.com/adanalife/guessr/pull/325))

### Behind the scenes

- The staging deploy proves the Python Worker's cold isolates start, and redeploys once when they don't. ([#318](https://github.com/adanalife/guessr/pull/318))
- The Python Worker toolchain is current: workers-py 1.17.5 and workers-runtime-sdk 1.9.2. ([#319](https://github.com/adanalife/guessr/pull/319))

## v1.21.0 — 2026-09-30

### Changed

- The reveal in the iOS app is a card: the points as the headline, the place under them, in the round's share-square colour; five squares above the clip fill in as the day is played, with the running total beside them. ([#308](https://github.com/adanalife/guessr/pull/308))
- The finished day leads with your total and its five squares, every round fits on one line, and the map marks where each guess landed. ([#310](https://github.com/adanalife/guessr/pull/310))
- The reveal counts your points up as it lands, and a card is colored only for a round that scored orange or better. ([#311](https://github.com/adanalife/guessr/pull/311))
- Screen titles are set in the same serif as the web game. ([#312](https://github.com/adanalife/guessr/pull/312))
- In the iOS app, the map drops points of interest and terrain relief and mutes its colors so the clip stays the thing to look at, and a clip loads over the page color instead of a black box. ([#317](https://github.com/adanalife/guessr/pull/317))

### Fixed

- When the server fails, the iOS app says it is having trouble instead of showing the raw error page, and the Play tab offers a Retry button. ([#304](https://github.com/adanalife/guessr/pull/304))
- The owner's "Viewing as" banner in the iOS app sits below each screen's navigation bar, clear of the tab bar on iPhone and iPad, as a solid yellow band that reads in dark mode. ([#305](https://github.com/adanalife/guessr/pull/305))
- In dark mode, the app's Guess, Next round and Go to Twitch buttons are easy to read and no longer look disabled. ([#306](https://github.com/adanalife/guessr/pull/306))
- The Chat tab says whether it is still connecting or connected to a quiet channel, and its message box reads clearly in dark mode. ([#309](https://github.com/adanalife/guessr/pull/309))
- On iPad, the controls before a guess sit lightly on the clip instead of a grey panel, the revealed map no longer covers most of the clip, and the status bar stays readable over a bright sky. ([#314](https://github.com/adanalife/guessr/pull/314))
- The greyed-out play button is legible again while it waits for a pin. ([#315](https://github.com/adanalife/guessr/pull/315))
- On iPad, the boards, settings and the day's result sit in a readable column instead of stretching across the whole screen. ([#316](https://github.com/adanalife/guessr/pull/316))

## v1.20.0 — 2026-09-30

### New

- Tap a chat line to see who said it: their avatar, how long they have been on Twitch, and what else they have said in this chat. ([#303](https://github.com/adanalife/guessr/pull/303))

### Changed

- The app's Settings tab puts linking a device right under the leaderboard name, calls the reminder section Notifications, and shows the name in a serif face. ([#297](https://github.com/adanalife/guessr/pull/297))
- The app hides its Chat tab until the player signs in to Twitch, which they do from Settings. ([#300](https://github.com/adanalife/guessr/pull/300))
- The app's daily reminder now reads "Today's five rounds are ready to play!" ([#301](https://github.com/adanalife/guessr/pull/301))

### Fixed

- In the app, a round's clip fills its frame edge to edge, with no black bars above and below it. ([#296](https://github.com/adanalife/guessr/pull/296))
- In the app, a round's clip keeps playing after a visit to another tab. ([#298](https://github.com/adanalife/guessr/pull/298))
- The app's play screen drops the line over the guess button, which says what to do on its own. ([#299](https://github.com/adanalife/guessr/pull/299))

### Behind the scenes

- A release deploys the Python Worker to production alongside the site; the site keeps answering from its JS Functions until the project is bound to the Worker. ([#293](https://github.com/adanalife/guessr/pull/293))
- The game's server now keeps a log of every request and groups its errors, so when a guess fails to score there is a record of why. ([#294](https://github.com/adanalife/guessr/pull/294))
- The app's chat is tested to turn an EventSub revocation into the error it shows. ([#302](https://github.com/adanalife/guessr/pull/302))
- The coverage database is ignored rather than tracked. ([#302](https://github.com/adanalife/guessr/pull/302))
- The Python Worker's outbound fetch is tested to edge-cache the YouTube feed and nothing else, and its clip source to stream R2 bodies as bytes. ([#302](https://github.com/adanalife/guessr/pull/302))
- GuessrKit reads a chatter's Twitch profile — avatar and account age — by user id, once per user. ([#303](https://github.com/adanalife/guessr/pull/303))

## v1.19.0 — 2026-09-29

### New

- App chat shows the channel's chat modes above the composer (slow, followers-only, subscribers-only, emote-only, unique messages), with a slow-mode countdown that holds the send button until Twitch would take the next message. GuessrKit: `TwitchChat.mode`, read from Helix `chat/settings` on connect and kept by the `channel.chat_settings.update` EventSub. ([#290](https://github.com/adanalife/guessr/pull/290))

### Changed

- GuessrKit: the Helix calls (send, delete, ban, unban, moderates, emotes, badge art) live on a `Helix` client a host can build without opening chat; `TwitchChat` holds one as `helix`. ([#288](https://github.com/adanalife/guessr/pull/288))
- The admin tier accepts more than one owner Twitch user id, so the staging tier answers to the staging account as well as the main one. ([#292](https://github.com/adanalife/guessr/pull/292))

## v1.18.0 — 2026-09-29

### New

- The app taps when a pin drops, and a reveal lands with a haptic as strong as the round scored. ([#272](https://github.com/adanalife/guessr/pull/272))
- The app's Settings shows the player's leaderboard name with Generate new name and a one-step Undo, and can show a link code so the web joins the phone, not only the other way round. ([#273](https://github.com/adanalife/guessr/pull/273))
- Add your info here ([#279](https://github.com/adanalife/guessr/pull/279))
- In the app, a pinch zooms into the playing clip and a drag moves around it; a tap pauses the clip and a double tap zooms back out. ([#280](https://github.com/adanalife/guessr/pull/280))
- The app's chat picks out lines that mention you, a chatter's first message in the channel, and messages highlighted with channel points. ([#282](https://github.com/adanalife/guessr/pull/282))
- The app plays on an iPhone held sideways, with the clip beside the map. ([#283](https://github.com/adanalife/guessr/pull/283))
- The app's chat shows which message a reply answers, and a long press on a message replies to it in a thread. ([#285](https://github.com/adanalife/guessr/pull/285))

### Changed

- The app's score screen reads plainer ("Show score screen", "You have completed today's game", Copy share text instead of the share sheet, no Leaderboards link), counts down to the next daily, marks each round with its share square, and plays a round's clip again when its row or pin is tapped. ([#269](https://github.com/adanalife/guessr/pull/269))
- The app's Boards tab opens on this month, drops the Today section, and picks out the player's own row. ([#270](https://github.com/adanalife/guessr/pull/270))
- The app's Twitch sign-in has a Go to Twitch button, a dropped chat says "Connecting to chat…" rather than a socket error, and a mod's second login lives in Settings beside the first instead of popping up over Chat. ([#271](https://github.com/adanalife/guessr/pull/271))
- Signing in with Twitch in the app opens Twitch straight away; coming back shows the code with a copy button and a button back to Twitch. ([#281](https://github.com/adanalife/guessr/pull/281))
- A moderator in the app's chat sees a removed message struck through rather than gone; everyone else's chat still drops it. ([#284](https://github.com/adanalife/guessr/pull/284))

### Fixed

- Staging's daily schedule mirror tops up two days before staging runs out, rather than the morning a date opens with nothing on it, and no longer leaves a day a round short when production books a clip staging already played. ([#275](https://github.com/adanalife/guessr/pull/275))
- The app no longer signs you out of Twitch when it opens on the Chat tab with an expired token. ([#278](https://github.com/adanalife/guessr/pull/278))

### Behind the scenes

- A TestFlight release checks the signed build the way the App Store would before uploading it, so a build Apple would refuse fails locally first. ([#286](https://github.com/adanalife/guessr/pull/286))

## v1.17.0 — 2026-09-28

### New

- "Hey Siri, guess Texas in Guessr" sends `!guess Texas` to the stream's Twitch chat as you, with the app closed. Also "guess that this is …" and "guess we're in …". Needs a Twitch sign-in in Guessr first. ([#262](https://github.com/adanalife/guessr/pull/262))
- The channel owner can view the iPhone app as a mod or a viewer from the bottom of **Settings**, to check what each one sees. ([#265](https://github.com/adanalife/guessr/pull/265))

### Changed

- On an iPad the day's clip fills the whole screen, with the map tucked in the corner until you guess — then it opens up to show how close you were. ([#264](https://github.com/adanalife/guessr/pull/264))
- The iPhone and iPad app wears the website's colors: the same warm paper page, ink text and blue links, in light mode and dark. ([#264](https://github.com/adanalife/guessr/pull/264))
- The iPhone app's **Boards** tab is only shown to the channel's moderators and its owner. ([#265](https://github.com/adanalife/guessr/pull/265))
- The iPhone app's **Already playing on the web? Enter your code** link moved from the game screen to **Settings**. ([#265](https://github.com/adanalife/guessr/pull/265))

### Behind the scenes

- `task api:serve` runs the whole site off Cloudflare in one uvicorn process, from a sqlite file and a clip directory named in the environment. ([#259](https://github.com/adanalife/guessr/pull/259))
- GuessrKit carries the chat log's SwiftUI leaves — badge art and chips, emote art, the line colors and the translate/moderate menu — so another app drawing Twitch chat can use the same ones. ([#261](https://github.com/adanalife/guessr/pull/261))
- Xcode builds share one copy of the resolved packages per machine (`~/Library/Caches/adanalife/SourcePackages/guessr`) instead of extracting the 2.9 GB sentry-cocoa xcframework into every worktree, and a fresh worktree builds without network. ([#263](https://github.com/adanalife/guessr/pull/263))
- Changelog fragments are numbered at release instead of on the PR, so a PR no longer runs its checks twice — once for the push and again for CI's rename commit — and merging early can't strand an unnumbered entry. `task changelog:add` suffixes every placeholder so two open PRs can't pick the same name. ([#266](https://github.com/adanalife/guessr/pull/266))

## v1.16.0 — 2026-09-25

### New

- The app's Chat tab now shows subs, resubs, gifted subs, raids and announcements as they happen, each with Twitch's own line about it and whatever the chatter added. ([#245](https://github.com/adanalife/guessr/pull/245))
- A crash or error reported from the iOS app now carries a Session Replay of the moments before it, with all text and images masked. Sessions that never error send nothing. ([#251](https://github.com/adanalife/guessr/pull/251))
- A browser error reported from the web game now carries a Session Replay of the minute leading up to it, with every piece of text masked and every image blocked, so a bug report shows what the player did to reach it. Sessions that never error send nothing. ([#251](https://github.com/adanalife/guessr/pull/251))

### Behind the scenes

- Our other apps share the iPhone app's Twitch sign-in code instead of keeping their own copies. ([#253](https://github.com/adanalife/guessr/pull/253))
- Chat names are coloured the same way across our apps, whichever platform a message came from. ([#254](https://github.com/adanalife/guessr/pull/254))

## v1.15.0 — 2026-09-24

### New

- The app's Twitch kit can read a channel's chat live, send to it, and delete messages or time out and ban for a moderator, all on the viewer's own Twitch login. Lines keep the chatter's own Twitch colour and badges. ([#241](https://github.com/adanalife/guessr/pull/241))
- The iOS app has a Chat tab over the channel's Twitch chat: sign in with Twitch to read it live, with emotes, badges and each chatter's own colour, and to talk in it. A channel moderator also gets Delete, Time out and Ban on a line, after a second Twitch login that grants those powers. ([#243](https://github.com/adanalife/guessr/pull/243))
- The app's chat composer finishes an @mention from the people who have spoken, and a smiley button opens the channel's emotes and Twitch's to tap into the message. ([#246](https://github.com/adanalife/guessr/pull/246))
- The iPhone app can remind you to play each day at a time you pick, and badges its icon until you've made today's first guess. ([#247](https://github.com/adanalife/guessr/pull/247))
- The app can share a finished day — the same four lines the web game pastes, squares and all — through the iOS share sheet. ([#248](https://github.com/adanalife/guessr/pull/248))
- The iOS app reports crashes and hangs to Sentry, each with the stack the main thread was parked in and the screen that was showing, so a freeze on a player's phone arrives diagnosable. ([#249](https://github.com/adanalife/guessr/pull/249))
- The web game reports browser errors to Sentry from production and staging, including a game script that fails to load at all, so a broken page on a player's browser arrives with its stack trace instead of going unnoticed. Previews and local runs send nothing. ([#250](https://github.com/adanalife/guessr/pull/250))

### Fixed

- The post-deploy smoke test waits out the few seconds between a deployment's static files going live and its Functions going live, rather than failing on the previous build's answer. ([#244](https://github.com/adanalife/guessr/pull/244))

## v1.14.0 — 2026-09-23

### Changed

- The iOS app drops its Settings tab, which only held a Twitch sign-in that does nothing yet. Play and Boards are the whole app for now. ([#236](https://github.com/adanalife/guessr/pull/236))
- The Link a device code no longer tells the player how long it lasts. ([#240](https://github.com/adanalife/guessr/pull/240))

### Fixed

- The iOS app ships an icon: the game's pin mark in tempomat's light/dark/tinted composition, rendered by `task app:icon`. App Store Connect refused the first upload for want of one. ([#234](https://github.com/adanalife/guessr/pull/234))

### Behind the scenes

- The test copy of the game can hand its scoring, leaderboards and clips to a new server, so it can be tried out there before anyone playing the real game meets it. ([#237](https://github.com/adanalife/guessr/pull/237))
- The game's server has a Python version, which the staging copy of the game tries out before the real one does. ([#238](https://github.com/adanalife/guessr/pull/238))
- Every change to the game is checked against both of the servers it can run on, so a difference between them is caught before it ships. ([#239](https://github.com/adanalife/guessr/pull/239))

## v1.13.0 — 2026-09-23

### New

- Link a device by typing a code: **Link a device** in the About panel shows a short code beside the QR code, and a box for entering one drawn on your other device, so a Home Screen install can join the scores you have in the browser. ([#230](https://github.com/adanalife/guessr/pull/230))
- The iPhone app can join the scores you already have on the web: tap **Already playing on the web? Enter your code** before your first guess, and type the code the web game shows under **Link a device**. ([#231](https://github.com/adanalife/guessr/pull/231))

### Changed

- The alias wordlists live in one file, `web/alias.json`, which the page, the scoring endpoint and the Python server all load. The page now needs a browser that supports JSON module imports (Safari 17.2, Firefox 138, Chrome 123 or later). ([#229](https://github.com/adanalife/guessr/pull/229))

### Fixed

- A round's answer is only revealed once a guess has been made on it: practice plays only rounds from days that are over, so today's rounds can't be looked up ahead of playing them. ([#228](https://github.com/adanalife/guessr/pull/228))

### Behind the scenes

- The scorer has a Python twin, held to the same cases as the one that serves you today, as the first step of moving the game's server off JavaScript. ([#212](https://github.com/adanalife/guessr/pull/212))
- The Python server gains the daily game and the device link, held to the same cases as the versions serving you today. ([#215](https://github.com/adanalife/guessr/pull/215))
- The Python server gains both leaderboards and the drilldown behind a board row, held to the same cases as the versions serving you today. ([#216](https://github.com/adanalife/guessr/pull/216))
- The Python server gains the live-stream resolver behind the end-of-game board, held to the same cases as the version serving you today. ([#217](https://github.com/adanalife/guessr/pull/217))
- The Python server learns who may run guessr's admin: Dana, and the channel's moderators, recognized from the Twitch login they already use elsewhere. ([#218](https://github.com/adanalife/guessr/pull/218))
- The Python server gains the day review — look at an upcoming day with its answers, throw a round out, mark it looked at — behind the Twitch sign-in. ([#219](https://github.com/adanalife/guessr/pull/219))
- The Python server gains the admin player notes — the list of everyone who has played, one date's games player by player, and a note reached by board row — behind the Twitch sign-in. ([#221](https://github.com/adanalife/guessr/pull/221))
- The Python server gains `/clips` — a round's footage out of the media store, with seeking, revalidation and the same cache rules — behind a store seam an adapter fills in. ([#222](https://github.com/adanalife/guessr/pull/222))
- The Python server gains a D1 adapter for its database seam, so every ported handler can run on the Cloudflare Worker unchanged. ([#223](https://github.com/adanalife/guessr/pull/223))
- The Python server gains the R2 half of its clip store, so `/clips` can serve footage from the bucket on the Cloudflare Worker. ([#224](https://github.com/adanalife/guessr/pull/224))
- The beginnings of an iPhone app: today's rounds and the leaderboards, with sign-in through Twitch. ([#225](https://github.com/adanalife/guessr/pull/225))
- The iPhone app can be built and sent to TestFlight for testing, and each build carries the same version number as the game release it came from. ([#226](https://github.com/adanalife/guessr/pull/226))
- The iPhone app plays the day: watch each clip, drop a pin on the map, and see how close you got, on the same daily board as the web game. ([#227](https://github.com/adanalife/guessr/pull/227))
- Development builds of the iPhone app play against the staging server, so trying the app out never records a play on the real daily board. ([#233](https://github.com/adanalife/guessr/pull/233))

## v1.12.1 — 2026-09-23

### Fixed

- The admin pages now name the status code when an endpoint answers badly, instead of reporting every failure as one it could not reach. ([#206](https://github.com/adanalife/guessr/pull/206))
- The weekly super-linter sweep is green again: its bundled biome is older than the version biome.json and the pre-commit hook pin, so it rejected the config outright. ([#209](https://github.com/adanalife/guessr/pull/209))

### Behind the scenes

- A deploy is blocked when its database has migrations left to apply, rather than shipping code that queries a table which is not there yet. ([#206](https://github.com/adanalife/guessr/pull/206))
- The integration run holds every route to its HTTP contract, the admin surface and the clip endpoint included, against a throwaway local database and bucket, so the server side can be rewritten against a suite that does not care what language it is in. ([#211](https://github.com/adanalife/guessr/pull/211))
- Applying a database migration now always ends by listing what is still unapplied, including when the apply dies partway, so a half-migrated database is visible the moment it happens rather than when something reads a missing column. ([#214](https://github.com/adanalife/guessr/pull/214))

## v1.12.0 — 2026-09-17

### New

- The About panel offers one step back after a name reroll — the name you just replaced, until you draw another. ([#195](https://github.com/adanalife/guessr/pull/195))
- `/admin/scores` turns a shared score back into a player: one date's games, highest first, with every guess beside the answer it was aiming at. ([#197](https://github.com/adanalife/guessr/pull/197))
- The map says when its tiles are not loading, instead of showing an empty grey square. ([#202](https://github.com/adanalife/guessr/pull/202))
- The day preview can mark a day reviewed, so an upcoming schedule shows what somebody has actually looked at. ([#205](https://github.com/adanalife/guessr/pull/205))

### Behind the scenes

- Every deploy now checks that the live page's code all loads before the site is called healthy, so a broken build can't quietly serve a page where nothing happens when you press play. ([#192](https://github.com/adanalife/guessr/pull/192))
- A `pr-gates` step fails a PR that cites a task or a repo-relative path which does not exist — the class of bug that once put an invented task name in a 500 body players could read. ([#193](https://github.com/adanalife/guessr/pull/193))
- JavaScript is now linted on every commit by biome, the same linter the weekly sweep runs — until now only Python was gated per-commit. ([#194](https://github.com/adanalife/guessr/pull/194))
- Two constants stopped being exported from files nothing imports them from, and the release post says why it links the changelog. ([#198](https://github.com/adanalife/guessr/pull/198))
- The weekly spell-check sweep stops flagging `unparseable`, a word the test suite spells correctly. ([#200](https://github.com/adanalife/guessr/pull/200))
- The README states the pre-server-side coordinate leak as something to count rather than a fixed number the weekly top-ups had already made wrong. ([#203](https://github.com/adanalife/guessr/pull/203))
- Release-please now runs serially, can be re-run by hand, and is recognized by branch prefix — two overlapping runs can no longer half-update the release PR, a stale release branch can be rebased off current main without waiting for a releasable commit, and the changelog gate exempts any release-please branch rather than only the single-package one. ([#204](https://github.com/adanalife/guessr/pull/204))

## v1.11.1 — 2026-09-07

### Fixed

- The schedule check now counts every still-open date instead of starting its horizon at UTC midnight. A date is playable until 12:00 UTC the day after it, so through the Americas evening the check was counting the schedule from tomorrow forward — a date people were still playing could be short, or missing entirely, with nothing reporting it. Its test read its dates off local midnight while the query read UTC, which also made `task test` fail on an unmodified `main` from 20:00 EDT until midnight. ([#186](https://github.com/adanalife/guessr/pull/186))
- Documentation and comment pass: the README and two code comments described changes rather than the code as it stands ("no longer serves", "used to run", "Rounds no longer repeat"), which reads as a changelog to anyone arriving without the diff. Rewritten in present tense; the measurements and rationale they carried are kept. ([#187](https://github.com/adanalife/guessr/pull/187))

## v1.11.0 — 2026-09-06

### Behind the scenes

- The map and the typeface the game borrows from elsewhere now record exactly which release they came from, and a daily check makes sure nobody has quietly changed them. ([#181](https://github.com/adanalife/guessr/pull/181))
- The release PR's changelog is now collated on every push to main while its branch exists, not only on the runs where release-please itself touched the PR — the gap that could let a release merge with an unbuilt changelog and no checks. ([#182](https://github.com/adanalife/guessr/pull/182))
- Whoever runs the game can now jot a private note against a player from the admin pages, rather than from a terminal — a reminder of who a regular is. Nothing about it is ever shown to anyone playing. ([#183](https://github.com/adanalife/guessr/pull/183))
- A note about a player can now be written straight from a leaderboard row, so the same jotting is reachable from the stream console as well as from the game's own admin pages. ([#184](https://github.com/adanalife/guessr/pull/184))

## v1.10.0 — 2026-09-03

### New

- Staging's schedule now keeps itself filled: a daily workflow mirrors
  production's upcoming schedule onto it, so a preview deploy is playable and a
  lapsed staging schedule can no longer turn the whole open PR queue red. A row
  copy rather than a generation — one bucket holds every tier's clips — so it
  needs no corpus and finishes in seconds, and it does nothing at all when
  staging is not short, leaving a set under review in place. ([#175](https://github.com/adanalife/guessr/pull/175))

### Changed

- Each day now opens on its most striking round rather than its easiest one. The five still get harder as you go — the first one just has more to look at. ([#180](https://github.com/adanalife/guessr/pull/180))

### Fixed

- Schedule depth now accounts for the dates holding no rounds at all, not just
  the short ones. A horizon that had run out, or had a hole in it, read as
  healthy — the check grouped `round_days`' own rows, so a date with none
  produced no row to count, and the top-up's "nothing to generate" exit returned
  before any check ran. ([#175](https://github.com/adanalife/guessr/pull/175))

### Behind the scenes

- Release notes now assemble correctly when a single update contributes more than one note of the same kind. ([#172](https://github.com/adanalife/guessr/pull/172))
- The pull-request gates now name which gate failed, in the checks tab and in the run summary. ([#173](https://github.com/adanalife/guessr/pull/173))
- A pre-push hook now blocks a push whose branch adds no changelog fragment, catching it locally instead of in CI. ([#174](https://github.com/adanalife/guessr/pull/174))
- The folder that holds pending release notes now stays put between releases, so the tooling that writes them always has somewhere to go. ([#176](https://github.com/adanalife/guessr/pull/176))
- Add a pre-commit hook (run in CI too) that fails on any private-notes `vault/<dir>/` path in the tree. ([#178](https://github.com/adanalife/guessr/pull/178))
- The day in progress, your all-time map and the intro you already dismissed all live in one place now, with tests covering the private-window case where the browser refuses to remember anything at all. ([#179](https://github.com/adanalife/guessr/pull/179))

## v1.9.0 — 2026-09-01

### New

- `/api/leaderboard?board=monthly` takes a `month=YYYY-MM`, so a month that has ended can be asked for by name instead of only while it is running. `/api/guesses` takes it on the same terms. ([#170](https://github.com/adanalife/guessr/pull/170))

### Changed

- The neighbour lookup behind a round's difficulty scores now matches on the original recording's clock instead of the airing clip's, so re-trimming a clip can no longer silently re-point it at different frames. ([#168](https://github.com/adanalife/guessr/pull/168))

### Behind the scenes

- Release notes now find their way back to the pull request that added them even when that pull request finishes merging before its number gets stamped on, instead of publishing unlinked. ([#171](https://github.com/adanalife/guessr/pull/171))

## v1.8.0 — 2026-08-31

### Changed

- `/api/guesses` rows now carry `answer_lat`/`answer_lng` — where the round
  actually was — alongside the guess pin, so a drilldown can show the miss rather
  than only measure it. Withheld by the same open-date guard the pin and the clip
  use: on a date still open the round's location is the answer key itself. ([#166](https://github.com/adanalife/guessr/pull/166))

## v1.7.0 — 2026-08-30

### New

- `GET /api/guesses?board=daily|monthly&rank=N` — the plays behind one leaderboard row (round, distance, points, and the guess pin), keyed by rank so no player id is ever published. Pins are withheld for dates still open, so the monthly drilldown can't leak a strong player's guess on a round others haven't played yet. ([#162](https://github.com/adanalife/guessr/pull/162))

### Changed

- `/api/guesses` rows carry the round's `image` — both the R2 key and the path `/clips/` serves it under — so a caller can play back the footage a guess was made against. Withheld for dates still open, alongside the pin, so the monthly drilldown never names which clips today's game serves before anyone has been dealt them. ([#164](https://github.com/adanalife/guessr/pull/164))
- `GET /api/leaderboard` and `GET /api/guesses` take an optional `date=YYYY-MM-DD` on the daily board, serving that date's standings and the plays behind them rather than only the newest closed day. A date that hasn't closed is refused rather than served, so an in-progress board still can't reach a screen; a closed date nobody played answers as an empty board. Dated responses cache for an hour, since a closed board can never change again. ([#165](https://github.com/adanalife/guessr/pull/165))

### Behind the scenes

- The deploy check's advice when a tier's database is missing a table now names the migrations the game actually ships and the command that applies them, instead of a file and a task that no longer exist. ([#132](https://github.com/adanalife/guessr/pull/132))

## v1.6.0 — 2026-08-28

### Behind the scenes

- The weekly round top-up now scores from a 2,000-clip pool instead of 400, matching the pool the ranking weights were tuned against. More candidates improves how locatable and how distinctive the scheduled rounds are at the same time. Scoring takes about 20 minutes at the larger pool, well inside the job's two-hour allowance. ([#159](https://github.com/adanalife/guessr/pull/159))
- The database now refuses to delete an answer a recorded play depends on — the row the recap and share screens read their truth from. The answer-key seed script upserts rather than replaces, so a regeneration never momentarily removes one. ([#161](https://github.com/adanalife/guessr/pull/161))

## v1.5.0 — 2026-08-22

### Changed

- Rounds are now scored on a frame from the same instant they show. The corpus was re-analysed at a finer resolution, so the picture a round plays and the frame its difficulty is measured from line up far more closely than before. ([#156](https://github.com/adanalife/guessr/pull/156))

## v1.4.0 — 2026-08-21

### Fixed

- **`rebuild.py` and the clips worker now read a clip name the same way.** `parse_image` accepted any run of trailing digits as a millisecond where `functions/clips/[[path]].js` requires at least six, so a legacy slug ending in `-123` was a moment to one and no moment to the other. The disagreement failed safe — `check` caught the resulting slug mismatch and refused — but it refused with the wrong diagnosis, skipping the moment-less branch written for exactly those pre-guessr#81 rounds and reporting that the key and the round disagree instead of that the moment is recorded nowhere. ([#152](https://github.com/adanalife/guessr/pull/152))
- The stream player in the sixth cell of the end-of-game board went missing for minutes at a time whenever YouTube's channel feed hiccuped, because the failed lookup was cached as though it were an answer. Failures now expire in seconds and get one immediate second try, so a hiccup costs at most one player their embed instead of everyone's for five minutes. ([#154](https://github.com/adanalife/guessr/pull/154))
- On the testing tiers, the "place random" shortcut no longer sits in the footer of screens with no round to guess — a finished game, or somebody else's shared one. ([#155](https://github.com/adanalife/guessr/pull/155))

### Behind the scenes

- The weekly code-quality sweep now reads the game's own code rather than the mapping library bundled with it, and the release automation hands out narrower credentials. ([#146](https://github.com/adanalife/guessr/pull/146))
- The deployment smoke test no longer aborts when it is run from a checkout that has served the game locally. `task dev` leaves behind a `web/version.json` stamped tier `local`, and the smoke's version gate was treating it as the build to wait for — so a health probe against production spent two minutes waiting for a build that by definition never ships, then failed before running a single assertion. ([#147](https://github.com/adanalife/guessr/pull/147))
- A weekly top-up no longer deals a round on a stretch of road the tier played recently. Burning the whole clip only stopped the *same* clip coming back; a different clip 200 m along the same interstate leg was a fresh slug and a repeat to the player. `publish.sh --top-up` now writes an `avoid.txt` of already-dealt coordinates and `make_rounds.py --avoid` holds new rounds to the same `--min-spacing` against them. ([#149](https://github.com/adanalife/guessr/pull/149))
- The changelog-fragment numbering workflow now fails loudly when it cannot diff against the base commit, instead of reporting success having numbered nothing. ([#150](https://github.com/adanalife/guessr/pull/150))
- `task rounds:rebuild IMAGE=clips/<slug>-<ms>.mp4` restores one round's clip: it reads the round's provenance from D1, re-cuts from the corpus with the same ffmpeg invocation that made it, and replaces the object under the same key. The moment being in the filename is what makes that land the same footage at the same URL — three shipped things already assumed the command existed, including the year-long `immutable` cache header the clips endpoint sets. ([#151](https://github.com/adanalife/guessr/pull/151))
- **`test_clip_name.py` pins the one naming rule three programs implement separately.** `make_rounds.clip_name` writes `<slug>-<milliseconds>.mp4`, the clips worker decides from that name whether the footage may be cached for a year as `immutable`, and `rebuild.parse_image` reads it back to find the moment to re-cut — none of them calling the others. The test reads the worker's regex out of its own source rather than copying it, so it cannot become a fourth thing that drifts. ([#152](https://github.com/adanalife/guessr/pull/152))
- Your guesses are now kept with your scores, so a game you played can be looked at again from any device rather than only from the browser that played it. ([#155](https://github.com/adanalife/guessr/pull/155))
- Boards can show a name chosen for a player rather than the one they drew, for the regulars worth recognising. ([#155](https://github.com/adanalife/guessr/pull/155))

## v1.3.0 — 2026-08-16

### Changed

- Round clips carry a small, faint logo in the bottom-right corner, and the video file itself now says who shot the footage. The corner the map sits over, so it stays out of your way while you play — but if you save a clip, the credit comes with it. ([#127](https://github.com/adanalife/guessr/pull/127))
- The About panel now says who owns the footage, in a line under the version number: the dashcam footage is © A Dana Life, all rights reserved. The code behind the game stays open source. ([#128](https://github.com/adanalife/guessr/pull/128))

### Fixed

- A schedule push no longer reports success when it left a date holding fewer than five rounds. A run that re-picks a moment the tier has already scheduled loses that row to the `round_days_once` constraint, which had been silent -- the date became a four-round game against a five-round leaderboard, and nothing said so. ([#126](https://github.com/adanalife/guessr/pull/126))
- Nothing in the game waits forever any more. If your connection quietly goes away mid-request — leaving wifi, waking a sleeping phone — the game now gives up after a few seconds and says so, instead of sitting there. The one you would have noticed is the guess button, which could stick on "Scoring…" until you reloaded the page; it now offers the guess again with your pin still where you put it. Loading a day, linking a second device by QR code, and the live tile on the end screen behaved the same way and no longer do. ([#142](https://github.com/adanalife/guessr/pull/142))

### Behind the scenes

- A stray dot or space in the admin login's team-domain setting no longer locks out an administrator who has signed in correctly, and a login check that cannot run says so instead of asking you to sign in again. ([#121](https://github.com/adanalife/guessr/pull/121))
- Round generation can now be told which clips a tier has already used, so a future automated top-up never deals a clip players have seen — or one that was rejected — back into the schedule. ([#122](https://github.com/adanalife/guessr/pull/122))
- Production's schedule can now keep itself filled: a top-up run reads how far ahead the game is scheduled, generates only what is missing, and never places a new day inside the review window — so fresh rounds are always visible on the admin page for a few days before anyone can play them. Clips rest for six months after airing and then may return; rejected clips never do. ([#123](https://github.com/adanalife/guessr/pull/123))
- The round-set summary no longer prints an estimate of how often a daily player is served a round they have already seen. Since rounds started being scheduled ahead of time, each one plays on exactly one day and that number was simply wrong. ([#129](https://github.com/adanalife/guessr/pull/129))
- A round-set publish now reports how many spare rounds the tier has left in the queue, alongside how far ahead it is scheduled. The spares are what a rejected round is replaced from, so a tier can look healthily scheduled while being one bad clip away from losing a day of that. ([#130](https://github.com/adanalife/guessr/pull/130))
- Re-deploying a version that already shipped no longer announces it again as a new release. v1.2.0 was announced three times — once for the release, twice for routine re-deploys of the same tag. ([#131](https://github.com/adanalife/guessr/pull/131))
- The scoreboards on stream are now checked to be the ones they say they are: a test makes sure the daily board really is the last finished day and the monthly board really is this month, so the two can never quietly swap places. ([#133](https://github.com/adanalife/guessr/pull/133))
- The checks that run after every deploy now notice when the sign-in that protects the daily review page has gone missing from the live site, instead of quietly accepting a locked door nobody can open. ([#134](https://github.com/adanalife/guessr/pull/134))
- The test copies of the game grew a button that guesses a random spot and moves on, so a whole five-clip game can be played through in five clicks. It only appears where the game is being tested — never on the real one. ([#135](https://github.com/adanalife/guessr/pull/135))
- Throwing out a bad round while reviewing an upcoming day now says, before you do it, whether there is a spare round to put in its place — and when there is not, which day of the schedule it will cost instead. Nothing about the game changes; it just stops being possible to quietly shorten how far ahead the game is built by tidying it up. ([#136](https://github.com/adanalife/guessr/pull/136))
- Housekeeping with nothing to see: the parts of the site that answer the game now share one copy of the boilerplate each of them used to carry, and a decorative read-out of which timezones a day was live in has come off the internal review page. Playing the game is unchanged. ([#138](https://github.com/adanalife/guessr/pull/138))
- The round-set publish script's header now states its credential requirement correctly: the token needs write access to whichever database the run targets, which for the scheduled weekly top-up is production, not staging. ([#139](https://github.com/adanalife/guessr/pull/139))
- The day preview no longer prints its own count of spare rounds under the map. The number came from the pins it could draw, so it disagreed with the real one whenever a round was pushed without its answer; the swatches are now just a key to what the pin colours mean. ([#140](https://github.com/adanalife/guessr/pull/140))
- The checks that run after every deploy now try the daily review page at the game's own web address as well as its internal one, which is the only place a mistyped sign-in setting shows itself — the sort that quietly shut that page for a day. ([#141](https://github.com/adanalife/guessr/pull/141))

## v1.2.0 — 2026-08-07

### New

- A guess within a kilometre of the truth earns a 🏆 in place of its square — about one game in eight. ([#119](https://github.com/adanalife/guessr/pull/119))

### Changed

- "Drop a pin to guess" is readable now, in a dashed outline that shows where the guess gets submitted from. ([#120](https://github.com/adanalife/guessr/pull/120))

### Fixed

- On a phone, the end-of-game screen opens on the live stream preview instead of somewhere in the middle of your five rounds. ([#116](https://github.com/adanalife/guessr/pull/116))

### Behind the scenes

- The page used to review upcoming days now needs a login. It used to be readable by anyone who knew the address, which meant the answers to days nobody had played yet were too. ([#105](https://github.com/adanalife/guessr/pull/105))
- The check that the end-screen's stream preview can find the current broadcast now waits for the new build to be the one answering it. The v1.1.0 release was reported as a failure because that check read the previous build's answer, which could never find one — the game was fine, and the report was wrong about it. ([#109](https://github.com/adanalife/guessr/pull/109))
- YouTube's video feed can refuse to answer for a day at a time, and when it does the end-screen's stream preview falls back to a plain link — as designed. That fallback no longer blocks a release: only a feed that answers while the preview still can't read it counts as a fault worth stopping for. ([#113](https://github.com/adanalife/guessr/pull/113))
- The page used to review upcoming days now works on the live game, not only on the test copy. Days are checked where they are actually about to be played, so a bad clip or a pin in the wrong place gets caught before anyone gets it. ([#114](https://github.com/adanalife/guessr/pull/114))
- The difficulty summary printed when a round set is generated now reports where this set's easy, medium and hard thirds actually sit, instead of measuring every set against cutoffs computed from one long-retired set — and a set with little difficulty spread is reported rather than refused, the same way clustered answers already were. ([#115](https://github.com/adanalife/guessr/pull/115))
- Publishing a round set's clips now retries each upload a couple of times before giving up — one hiccup on Cloudflare's side no longer throws away a half-hour generation run. ([#117](https://github.com/adanalife/guessr/pull/117))

## v1.1.0 — 2026-08-07

### Changed

- The stream preview in the last cell of the end-of-game board actually plays now. It had never once worked — YouTube would not tell the game which video was live, so the cell always fell back to being a plain link. It finds the current broadcast a different way now, and keeps finding it on its own every time a new stream starts. ([#93](https://github.com/adanalife/guessr/pull/93))
- Rounds are now chosen from every moment the dashcam recorded a position for, rather than only the moments that happen to have a visual fingerprint on file — about three times as many per clip to pick the best of. The answer is also read from the exact moment the round is cut at, so the circle it is drawn in is tighter. ([#96](https://github.com/adanalife/guessr/pull/96))
- On a phone the end-of-game board puts the live stream preview first, instead of six tiles down. ([#106](https://github.com/adanalife/guessr/pull/106))
- Round selection weighs distinctiveness once, in the ranking, instead of also cutting a fixed slice of the pool beforehand. ([#107](https://github.com/adanalife/guessr/pull/107))

### Fixed

- `task stats:prod` reports the number of players who finished a day, rather than five times it. ([#108](https://github.com/adanalife/guessr/pull/108))

### Behind the scenes

- New releases are announced in Discord now, so there is somewhere to hear that the game changed without watching this file. A release that fails to deploy raises an alert in a separate channel, which nothing said out loud before. ([#54](https://github.com/adanalife/guessr/pull/54))
- Publishing a new set of rounds is now one command that does every step in the right order, instead of several that had to be remembered in the right order. ([#65](https://github.com/adanalife/guessr/pull/65))
- Future rounds are answered with the coordinate the dashcam printed on the frame you were shown, instead of one averaged over the whole three minutes of footage it was cut from. The answer used to land a mile or so up the road from the street in the clip; now it lands on it. Rounds already in the game are unchanged — this applies to the next batch built. ([#81](https://github.com/adanalife/guessr/pull/81))
- Round footage now streams straight from storage instead of being copied out with every update of the site. Nothing changes about how a round looks or plays — but updates ship in seconds rather than minutes, and your browser can now hold onto a clip it has already seen. ([#82](https://github.com/adanalife/guessr/pull/82))
- The daily rounds are now scheduled ahead of time rather than drawn fresh each day, which means you will never be shown a round you have already played. Practice rounds are drawn only from days that have finished, so they can no longer spoil an upcoming game. ([#83](https://github.com/adanalife/guessr/pull/83))
- The game's database structure is now managed as numbered migrations, so each environment records what it has applied and can be checked rather than guessed at. Nothing changes about how the game plays. ([#84](https://github.com/adanalife/guessr/pull/84))
- The leaderboards now look up each player's name directly instead of searching the whole play history for it once per row. The boards are fetched constantly to feed the overlay on stream, so that search was reading millions of rows a day out of a table holding a few hundred. ([#94](https://github.com/adanalife/guessr/pull/94))
- Upcoming days can now be watched through before they go live, so a clip that turns out to be unguessable or a pin in the wrong street gets caught off the test site rather than on the day itself. ([#97](https://github.com/adanalife/guessr/pull/97))
- Scores and answers can now be dumped to a file before anything risky is done to the database they live in, so a bad change has somewhere to be restored from. Nothing changes about how the game plays. ([#98](https://github.com/adanalife/guessr/pull/98))
- The check that makes sure a round's footage has the dashcam's on-screen coordinates cropped off no longer reports a false alarm when a freshly-uploaded clip arrives incomplete — it waits for the whole file, and if it still cannot read it, says so plainly instead of blaming the crop. ([#99](https://github.com/adanalife/guessr/pull/99))
- A round that turns out to be a dud — a tunnel, a blank stretch of highway, coordinates that land in a river — can now be thrown out of an upcoming day before anyone plays it, and is replaced automatically. Days already in progress are never touched. ([#100](https://github.com/adanalife/guessr/pull/100))
- The day preview now says which part of the world a day is currently being played in, rather than just that it is open, so it is obvious at a glance whether a problem can still be fixed. ([#102](https://github.com/adanalife/guessr/pull/102))
- Groundwork for a change to how the game stores its daily rounds: the days already in progress when the switch happens will play exactly the clips they would have anyway, so a game you are halfway through will not change under you. ([#102](https://github.com/adanalife/guessr/pull/102))
- Round generation reads its encoder thread count from a `THREADS` environment variable again, so the scheduled in-cluster run can pin it to the pod's CPU limit. Unset, the laptop default (half the cores) is unchanged. ([#103](https://github.com/adanalife/guessr/pull/103))
- The page used to review upcoming days now draws a map of every round the game could pick from, with the day being reviewed marked on it — so the part of the country the clips come from is visible at a glance rather than read off a list of state names. ([#104](https://github.com/adanalife/guessr/pull/104))
- The page used to review upcoming days now reads like the game itself — the same typeface and colours, and it follows the light or dark setting chosen on the game. ([#104](https://github.com/adanalife/guessr/pull/104))

## v1.0.1 — 2026-08-03

### New

- The empty sixth square on the end-of-game board now holds the live stream the footage comes from, playing muted alongside the five clips you just guessed. When the stream is off it is a plain link instead. ([#76](https://github.com/adanalife/guessr/pull/76))

### Fixed

- The five clips on the end-of-game board are clickable again. Tapping one puts it back on screen at full size, so you can replay it and zoom in on whatever you missed; Escape brings you back to all five. This was most obvious after a reload, where the tiles did nothing at all. ([#76](https://github.com/adanalife/guessr/pull/76))

### Behind the scenes

- The dashcam prints where it is along the bottom of every frame, and that strip gets cut off before a round is built from it. Each release now re-checks that on the footage it has just published, so a batch that slipped through uncropped is caught before anyone plays a round with the answer written across it. ([#66](https://github.com/adanalife/guessr/pull/66))
- No change to the game. The write-up of how rounds get picked lived in two places and had already started to disagree with itself; there is one copy of it now. ([#70](https://github.com/adanalife/guessr/pull/70))
- The test that backs the crop check was quietly skipping itself in the automated checks. It runs now, and refuses to be skipped there again. ([#72](https://github.com/adanalife/guessr/pull/72))
- The share string — the coloured squares, the total, and the link back to the game — is now covered by tests, so a result you paste keeps saying what it should. ([#74](https://github.com/adanalife/guessr/pull/74))
- Linking a device to itself — scanning your own code on the phone that drew it — is now covered by a test, so it stays the harmless no-op it is meant to be rather than something that could clear your history. ([#74](https://github.com/adanalife/guessr/pull/74))
- The checks that stop a bad round set reaching the game — a clip with the location still printed on it, or a round whose answer was accidentally sent to your browser — are now tested themselves, so they cannot quietly stop working. ([#74](https://github.com/adanalife/guessr/pull/74))
- A release now waits for the new set of rounds to actually reach the site before it checks them over. The v1.0.0 release was reported as a failure because those checks read the previous set of rounds while the new one was already live — the game was fine, and the report was wrong about it. ([#75](https://github.com/adanalife/guessr/pull/75))
- Running the game locally from a clean checkout works again — its two database setup steps were racing each other and leaving the database in a state the game refused to start against. ([#77](https://github.com/adanalife/guessr/pull/77))

## v1.0.0 — 2026-08-03

Rounds move now. Every one of them is a few seconds of the road going past instead of a single frozen frame, which is how the footage looked from the driver's seat in the first place.

### New

- Play on your phone and your laptop and it counts as one player. Scan the code from one device on the other, and everything either of them has scored ends up under a single name on the board. ([#52](https://github.com/adanalife/guessr/pull/52))
- You can pause a round to study it — the button sits with the zoom controls, and the space bar does the same thing. A round you pause stays paused for the rest of the game. ([#53](https://github.com/adanalife/guessr/pull/53))

### Changed

- Every round is now a few seconds of moving footage instead of a single frozen frame. The road goes past, and how things shift against each other is another clue about where you are. ([#53](https://github.com/adanalife/guessr/pull/53))
- The header no longer announces how hard a round is. On a phone it was pushing the other stats onto a second line and taking room the footage wants. A game still ramps from easier to harder as you play it — it just doesn't say so. ([#56](https://github.com/adanalife/guessr/pull/56))
- Rounds are drawn from further apart. The old set kept coming back to the same handful of well-driven roads — half of it sat within a few kilometres of another round, and a third of it was California. A day now spans more of the country, and more states show up at all. ([#58](https://github.com/adanalife/guessr/pull/58))
- Rounds are picked from several moments of each stretch of driving rather than one moment chosen at random, so a round is less likely to open on glare, on a truck filling the windscreen, or on a frame that is mostly sky. ([#63](https://github.com/adanalife/guessr/pull/63))
- The intro and the About panel say things more plainly, and point at the stream in one place instead of three. ([#67](https://github.com/adanalife/guessr/pull/67))
- The code for linking a second device no longer sits in a bright white square — it takes the panel's own colours now, dark or light. ([#67](https://github.com/adanalife/guessr/pull/67))

### Behind the scenes

- Tapping the version number in the About panel now leads to a changelog written for players, instead of a list of commit subjects. ([#57](https://github.com/adanalife/guessr/pull/57))
- Building a new set of rounds is faster to get right: the picking can be tried out on its own without cutting any footage, and a round whose clip comes out empty is re-cut rather than sinking the whole batch. ([#58](https://github.com/adanalife/guessr/pull/58))
- A new version is now checked against itself once it goes out, rather than against whichever version happened to still be answering — so an update no longer gets reported as broken when it was fine. And putting an older version back works the same way as shipping a new one, instead of having to be done by hand. ([#62](https://github.com/adanalife/guessr/pull/62))
- Building a new set of rounds no longer has to happen on a laptop, which is a step towards new rounds arriving on their own rather than when someone remembers to make them. ([#64](https://github.com/adanalife/guessr/pull/64))
- The check that stops a round shipping with the dashcam's location readout still printed across it now measures the footage with the same tool that cut it, instead of a hand-written reader kept alongside. Same guarantee, a lot less to go wrong in. ([#68](https://github.com/adanalife/guessr/pull/68))
- Nothing changes about how a round looks. The settings that decide how the footage is compressed are now written down in one place rather than passed in every time, which makes them harder to change by accident. ([#69](https://github.com/adanalife/guessr/pull/69))
- A little dead weight gone: a check that ran twice over the same round set, and a line in the page that could never do anything. ([#71](https://github.com/adanalife/guessr/pull/71))

## [0.8.0](https://github.com/adanalife/guessr/compare/v0.7.0...v0.8.0) (2026-08-02)


### Features

* **api:** show each player's current alias, and number the duplicates ([#49](https://github.com/adanalife/guessr/issues/49)) ([3d6fdeb](https://github.com/adanalife/guessr/commit/3d6fdeb18a3f9a7aa6f97cf1688dd5094d4187bd))

## [0.7.0](https://github.com/adanalife/guessr/compare/v0.6.0...v0.7.0) (2026-08-02)


### Features

* **api:** serve the daily and monthly boards ([#43](https://github.com/adanalife/guessr/issues/43)) ([b69dcf3](https://github.com/adanalife/guessr/commit/b69dcf36a60f9d7f4ad091d3e45004b975f0c57a))
* **score:** verify a daily play against that date's draw and window ([#42](https://github.com/adanalife/guessr/issues/42)) ([d28c646](https://github.com/adanalife/guessr/commit/d28c6463591b30bdf5b0a9687e0940c9ad0a0660))
* **web:** play under a generated two-word alias ([#45](https://github.com/adanalife/guessr/issues/45)) ([f357c40](https://github.com/adanalife/guessr/commit/f357c402d02688f1edd140189327c017dbf076bb))
* **web:** take the blog's ET Book type and light/dark palette ([#46](https://github.com/adanalife/guessr/issues/46)) ([a5937ca](https://github.com/adanalife/guessr/commit/a5937ca6faef156d9986868d6fdcadf0e928bf0b))

## [0.6.0](https://github.com/adanalife/guessr/compare/v0.5.1...v0.6.0) (2026-08-01)


### Features

* **score:** record one daily result per player per round ([#38](https://github.com/adanalife/guessr/issues/38)) ([a37323b](https://github.com/adanalife/guessr/commit/a37323b445fe8d73f9b519e2f5dfce2ef1cb06ec))
* **web:** give the frame the whole pane, the map a corner minimap ([#39](https://github.com/adanalife/guessr/issues/39)) ([eae171c](https://github.com/adanalife/guessr/commit/eae171c519556f5e9f446e11f5284a5df572e9f2))
* **web:** name guessr.dana.lol as the canonical URL ([#40](https://github.com/adanalife/guessr/issues/40)) ([3120c4a](https://github.com/adanalife/guessr/commit/3120c4a1cde20178b2e07c0bea992f99e87fb9ea))

## [0.5.1](https://github.com/adanalife/guessr/compare/v0.5.0...v0.5.1) (2026-08-01)


### Bug Fixes

* **daily:** stop a backwards clock re-opening a played-out day ([#35](https://github.com/adanalife/guessr/issues/35)) ([c1dad83](https://github.com/adanalife/guessr/commit/c1dad83f0013b9ffdef1778a72792bcc8e7ed840))
* **web:** pan the zoomed frame on Firefox ([#34](https://github.com/adanalife/guessr/issues/34)) ([e1841aa](https://github.com/adanalife/guessr/commit/e1841aa2af3d3625463f386ae7ae2ad6fb7fb0a9))

## [0.5.0](https://github.com/adanalife/guessr/compare/v0.4.0...v0.5.0) (2026-08-01)


### Features

* score guesses server-side so the answers never reach the browser ([#31](https://github.com/adanalife/guessr/issues/31)) ([71397b1](https://github.com/adanalife/guessr/commit/71397b111953b41be720e5c2d32592cd21a1538a))
* **web:** map every round at the end of a game, and every round ever ([#26](https://github.com/adanalife/guessr/issues/26)) ([c91b496](https://github.com/adanalife/guessr/commit/c91b496089c2ce5654447520349533f01a7bd83c))


### Bug Fixes

* **daily:** save progress every round so a reload resumes ([#32](https://github.com/adanalife/guessr/issues/32)) ([164cce0](https://github.com/adanalife/guessr/commit/164cce0cb8e0aaed1a7b4f275ffdc31d2c398b07))

## [0.4.0](https://github.com/adanalife/guessr/compare/v0.3.0...v0.4.0) (2026-08-01)


### Features

* **web:** add a web app manifest ([#29](https://github.com/adanalife/guessr/issues/29)) ([d663875](https://github.com/adanalife/guessr/commit/d663875585bfa0a5ab02fdee3c226c400e754e56))
* **web:** add an apple-touch-icon and badge the share card ([#27](https://github.com/adanalife/guessr/issues/27)) ([255d12c](https://github.com/adanalife/guessr/commit/255d12cee72648bdccb0706979dddd9802bc8a98))
* **web:** add platform icons to the About panel links ([#30](https://github.com/adanalife/guessr/issues/30)) ([2fb6130](https://github.com/adanalife/guessr/commit/2fb6130a3e24c7feca10e27d39132db7698eeeec))

## [0.3.0](https://github.com/adanalife/guessr/compare/v0.2.0...v0.3.0) (2026-08-01)


### Features

* **ci:** deploy a preview for every pull request ([#16](https://github.com/adanalife/guessr/issues/16)) ([d0e29cf](https://github.com/adanalife/guessr/commit/d0e29cf7e51c8df0907625e1080bcb5dcd4a432b))
* **ci:** stage/prod deploy tiers, with the version and changelog on the page ([#13](https://github.com/adanalife/guessr/issues/13)) ([3e2f5df](https://github.com/adanalife/guessr/commit/3e2f5dfe0d88cd52f694728bfc7c1dd90b65f730))
* **web:** add a reset for saved state outside production ([#23](https://github.com/adanalife/guessr/issues/23)) ([93f889b](https://github.com/adanalife/guessr/commit/93f889bb6da412b5ab81a701912cf0f1002c6230))
* **web:** add zoom buttons to the frame pane ([#19](https://github.com/adanalife/guessr/issues/19)) ([0691b5c](https://github.com/adanalife/guessr/commit/0691b5c3230d6b7369f8c67cf3b7f040321315a8))
* **web:** blend the adanalife mark into the favicon pin ([#24](https://github.com/adanalife/guessr/issues/24)) ([1599dae](https://github.com/adanalife/guessr/commit/1599dae2650f1583daec7da78c8e4a94594283a3))
* **web:** link the YouTube stream from the About panel ([#12](https://github.com/adanalife/guessr/issues/12)) ([883d25d](https://github.com/adanalife/guessr/commit/883d25dab105144f78551689e880ebb56c199f1d))
* **web:** ramp each game easy to hard and show difficulty ([#18](https://github.com/adanalife/guessr/issues/18)) ([1c3daff](https://github.com/adanalife/guessr/commit/1c3daff68a2e3921b5b3dd4e9cc084947d27e407))
* **web:** simplify the intro copy ([#25](https://github.com/adanalife/guessr/issues/25)) ([ba6a3c7](https://github.com/adanalife/guessr/commit/ba6a3c7a4c786e296ea27f31f3f07a9254d804c4))
* **web:** welcome players with a dismissible intro, and link the changelog ([#20](https://github.com/adanalife/guessr/issues/20)) ([e5fc4ee](https://github.com/adanalife/guessr/commit/e5fc4eeb5e232373a15c8c4a8fbc5d0a52228c35))


### Bug Fixes

* **ci:** queue staging deploys instead of cancelling them ([#22](https://github.com/adanalife/guessr/issues/22)) ([c0cd117](https://github.com/adanalife/guessr/commit/c0cd1178e39148a794b442b14d597035e07c3a48))
* **rounds:** make --seed reproduce the pool draw ([#17](https://github.com/adanalife/guessr/issues/17)) ([fa29f0d](https://github.com/adanalife/guessr/commit/fa29f0de9fe4bb41c6f2c24cd0488819f4102b8c))
* **web:** drop the footage byline from the about toggle ([#21](https://github.com/adanalife/guessr/issues/21)) ([e49786b](https://github.com/adanalife/guessr/commit/e49786b25aa811ef971d7bb00a8e54e2e97ba29c))


### Performance Improvements

* **ci:** read frame dimensions from the JPEG header, not ffprobe ([#15](https://github.com/adanalife/guessr/issues/15)) ([9fc900d](https://github.com/adanalife/guessr/commit/9fc900d73bfc32aae788bd393a6f7e1ccf37f073))

## [0.2.0](https://github.com/adanalife/guessr/compare/v0.1.0...v0.2.0) (2026-08-01)


### Features

* add a daily round with a spoiler-free share string ([#2](https://github.com/adanalife/guessr/issues/2)) ([af46a73](https://github.com/adanalife/guessr/commit/af46a73cade3107c40134b0a5e1ab1a975f6eb74))
* **ci:** deploy to Cloudflare Pages on every merge to main ([#6](https://github.com/adanalife/guessr/issues/6)) ([5a31467](https://github.com/adanalife/guessr/commit/5a3146703998a4551859043fcfe8f89963ff0cfc))
* pick rounds by locatability instead of sampling uniformly ([3707492](https://github.com/adanalife/guessr/commit/370749237fd9a9150b450966cf9ecf0f1c4b5392))
* playable prototype of the dashcam guessing game ([8b99f76](https://github.com/adanalife/guessr/commit/8b99f76af44d51e17fa9ae8a9ba6b9c04f3ab231))
* **rounds:** drop visually generic clips using mean cosine distance ([#5](https://github.com/adanalife/guessr/issues/5)) ([75be227](https://github.com/adanalife/guessr/commit/75be22791eb16bd07f8209d1dcb683f9c90be595))
* **web:** add a collapsible About panel ([#11](https://github.com/adanalife/guessr/issues/11)) ([9dce515](https://github.com/adanalife/guessr/commit/9dce515697a84d47a17ed433b9cf809519c7f6d9))
* **web:** add a link preview card and favicon ([#4](https://github.com/adanalife/guessr/issues/4)) ([9ced812](https://github.com/adanalife/guessr/commit/9ced81248231229dc086a53c4acaef4ada9889b6))
* **web:** let players zoom and pan the frame ([#10](https://github.com/adanalife/guessr/issues/10)) ([3124613](https://github.com/adanalife/guessr/commit/312461351b16cbc6019a30168ee135e8691fda02))


### Bug Fixes

* **rounds:** stage a generation and swap it in only once it passes check ([#7](https://github.com/adanalife/guessr/issues/7)) ([b41810a](https://github.com/adanalife/guessr/commit/b41810abe1834540e3b8defe24189c9fcb7e3e0d))
* **web:** pin the share string to guessr.dana.lol ([#9](https://github.com/adanalife/guessr/issues/9)) ([f5acfbb](https://github.com/adanalife/guessr/commit/f5acfbbea68d183b94bde3f1abb8d79b416baf9c))
