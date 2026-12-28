// The page's words in the player's language. English is the source: every
// key below is the English string as it appears in index.html or in the game's
// script, and a language table maps it to its own wording. A key with no row
// stays English, so a missing translation costs one line rather than a blank.
//
// Two kinds of string. Markup carries `data-i18n` on the element whose inner
// HTML is the key, or `data-i18n-attr="title aria-label"` naming the
// attributes to translate; translatePage() walks both once at load. The script
// calls t() for anything it builds itself, with `{name}` slots for the parts
// that vary. test_i18n.mjs checks that every key on the page and in the script
// has a row in every table.
//
// The language is `?lang=` when it names a table, else the About panel's saved
// choice, else the first browser language a table exists for (by two-letter
// prefix). `?lang=fr` lets a translation be checked without changing the browser.
//
// A module, like the rest of the page's script, so it is deferred and the
// English paints first for a moment on a translated page. ponytail: an inline
// classic script in <head> would translate before first paint, at the cost of
// the tables not being importable by the test.

export const STRINGS = {
  fr: {
    // Markup.
    'Daily': 'Du jour',
    'Round': 'Manche',
    'Score': 'Score',
    'about': 'à propos',
    'Every round is a few seconds of real dashcam footage, filmed on a year-long drive around the United States in 2018. Five rounds a day, the same five for everyone. Practice rounds are unlimited.':
      'Chaque manche est quelques secondes de vraies images de dashcam, filmées lors d\'un an de route à travers les États-Unis en 2018. Cinq manches par jour, les mêmes pour tout le monde. Les manches d\'entraînement sont illimitées.',
    'Pause the clip with the pause button or spacebar. Zoom in and look for clues.':
      'Mettez le clip en pause avec le bouton pause ou la barre d\'espace. Zoomez et cherchez des indices.',
    'All of the footage comes from the <a href="https://dana.lol">A Dana Life</a> project, a livestream that streams the trip 24/7. It\'s available on several platforms, some of which have more games you can play.':
      'Toutes les images viennent du projet <a href="https://dana.lol">A Dana Life</a>, un direct qui diffuse le voyage 24h/24. Il est disponible sur plusieurs plateformes, dont certaines proposent d\'autres jeux.',
    'Watch on YouTube': 'Regarder sur YouTube',
    'Guess in realtime on Twitch': 'Deviner en direct sur Twitch',
    'Your leaderboard name is': 'Votre nom au classement est',
    'Generate new name': 'Générer un nouveau nom',
    'Draw another name': 'Tirer un autre nom',
    'Undo': 'Annuler',
    'Go back to the name before the last reroll': 'Revenir au nom d\'avant le dernier tirage',
    'Link a device': 'Lier un appareil',
    'Show a code that adds another device\'s scores to yours': 'Afficher un code qui ajoute les scores d\'un autre appareil aux vôtres',
    'Have a code from another device?': 'Vous avez un code d\'un autre appareil ?',
    'Join': 'Rejoindre',
    'Language': 'Langue',
    'Auto': 'Auto',
    'Units': 'Unités',
    'Imperial': 'Impérial',
    'Metric': 'Métrique',
    'Running': 'Version',
    'Reset saved state': 'Réinitialiser l\'état enregistré',
    'Dashcam footage ©&nbsp;A Dana Life, all rights reserved': 'Images de dashcam ©&nbsp;A Dana Life, tous droits réservés',
    'Drop a pin where you think this clip was filmed': 'Placez un repère là où vous pensez que ce clip a été filmé',
    'This is real footage from a year of traveling in a campervan': 'Ce sont de vraies images d\'un an de voyage en van',
    'Every player guesses the same 5 clips, new ones daily': 'Tous les joueurs devinent les mêmes 5 clips, renouvelés chaque jour',
    'Play': 'Jouer',
    'Guessr is down for maintenance': 'Guessr est en maintenance',
    'It\'s not you! Please check back in a few hours.': 'Vous n\'y êtes pour rien ! Revenez dans quelques heures.',
    'Until then, <a href="https://www.twitch.tv/adanalife_">ride along on the live stream</a>.': 'En attendant, <a href="https://www.twitch.tv/adanalife_">suivez la route en direct</a>.',
    'OK': 'OK',
    'Learn more': 'En savoir plus',
    'A few seconds of dashcam footage to locate': 'Quelques secondes de dashcam à localiser',
    'Zoom in, or scroll, pinch, or double-click the frame': 'Zoom avant, ou molette, pincement ou double-clic sur l\'image',
    'Zoom in': 'Zoom avant',
    'Zoom out': 'Zoom arrière',
    'Pause, or press space': 'Pause, ou touche espace',
    'Pause': 'Pause',
    'Back to all five rounds, or press Escape': 'Retour aux cinq manches, ou touche Échap',
    'Back to all five rounds': 'Retour aux cinq manches',
    'The map is having trouble loading. You can still drop a pin — the grid is the same.': 'La carte a du mal à charger. Vous pouvez quand même placer un repère — la grille est la même.',
    'Drop a pin to guess': 'Placez un repère pour répondre',
    'Place random': 'Point aléatoire',
    'Guess a random point and move on': 'Deviner un point au hasard et passer à la suite',
    'Share': 'Partager',
    'Practice': 'Entraînement',
    'All my guesses': 'Toutes mes réponses',
    'Somewhere in the United States. Where?': 'Quelque part aux États-Unis. Où ?',
    'Toggle dark mode': 'Basculer le mode sombre',
    // Script.
    'Guess': 'Deviner',
    'Scoring…': 'Calcul du score…',
    'Practice rounds': 'Manches d\'entraînement',
    '{error}. Practice rounds still work.': '{error}. Les manches d\'entraînement fonctionnent toujours.',
    'Could not reach the scorer. Try that guess again.': 'Impossible de joindre le serveur de score. Réessayez cette réponse.',
    '<b>{state}</b>, {filmed} — you were off by <b>{distance}</b> for <b>{pts}</b> points.': '<b>{state}</b>, {filmed} — vous étiez à <b>{distance}</b>, soit <b>{pts}</b> points.',
    'Next round': 'Manche suivante',
    'Could not reach the rounds': 'Impossible de charger les manches',
    '<b>{n}</b> rounds — {daily}<b>{d} daily</b>, {practice}<b>{p} practice</b>. Each line runs from your guess to the truth.': '<b>{n}</b> manches — {daily}<b>{d} du jour</b>, {practice}<b>{p} d\'entraînement</b>. Chaque ligne va de votre réponse à la vraie position.',
    'Watch round {n} again': 'Revoir la manche {n}',
    'Round {n}': 'Manche {n}',
    'Watch live on YouTube →': 'Regarder en direct sur YouTube →',
    'A Dana Life: the 24/7 dashcam stream, live on YouTube': 'A Dana Life : le direct dashcam 24h/24, en live sur YouTube',
    'Play again': 'Rejouer',
    'Back to today\'s': 'Retour à la partie du jour',
    'Daily #{n}': 'Jour #{n}',
    'Today\'s round is done — {score}. Come back tomorrow, or play practice rounds.': 'La partie du jour est terminée — {score}. Revenez demain, ou jouez des manches d\'entraînement.',
    'Copied': 'Copié',
    'Copy your result:': 'Copiez votre résultat :',
    'Play, or press space': 'Lecture, ou touche espace',
    'Scan from your other device to play as one player': 'Scannez depuis votre autre appareil pour jouer comme un seul joueur',
    'Link a device to play as one player': 'Lier un appareil pour jouer comme un seul joueur',
    'Or enter <b id="linkcode"></b> on the other device.': 'Ou saisissez <b id="linkcode"></b> sur l\'autre appareil.',
    'That code is unknown or has expired. Draw a new one on the other device.': 'Ce code est inconnu ou a expiré. Tirez-en un nouveau sur l\'autre appareil.',
    'Could not link the devices just now. Try the code again.': 'Impossible de lier les appareils pour le moment. Réessayez le code.',
    'Link this browser?': 'Associer ce navigateur ?',
    'This code belongs to another player.': 'Ce code appartient à un autre joueur.',
    'This browser': 'Ce navigateur',
    'Entered code': 'Code saisi',
    'Scanned code': 'Code scanné',
    'Name': 'Nom',
    'Points': 'Points',
    'Days played': 'Jours joués',
    'Last played': 'Dernière partie',
    'Never': 'Jamais',
    'Play as {name}': 'Jouer en tant que {name}',
    'Keep playing as {name}': 'Continuer en tant que {name}',
    'This browser\'s scores will be merged with {name}. Both devices will play as one player from now on.': 'Les scores de ce navigateur seront fusionnés avec {name}. Les deux appareils joueront désormais comme un seul joueur.',
    'Rounds played on both, where {name}\'s score is kept: {n}': 'Manches jouées sur les deux, où le score de {name} est conservé : {n}',
    'Nothing has been played on this browser yet.': 'Rien n\'a encore été joué sur ce navigateur.',
    'Add this browser\'s scores to {name}? Both devices will play as one player from now on.': 'Ajouter les scores de ce navigateur à {name} ? Les deux appareils joueront désormais comme un seul joueur.',
    'your other device': 'votre autre appareil',
    'Could not link the devices just now. Open the link again to retry.': 'Impossible de lier les appareils pour le moment. Rouvrez le lien pour réessayer.',
    // The stats dialog.
    'Your stats': 'Vos statistiques',
    'How far off you land': 'À quelle distance vous tombez',
    'Average points by round': 'Points moyens par manche',
    'States that fool you': 'Les États qui vous trompent',
    'By month': 'Par mois',
    'Close': 'Fermer',
    'Games': 'Parties',
    'Rounds': 'Manches',
    'Streak': 'Série',
    'Longest streak': 'Plus longue série',
    'Average round': 'Manche moyenne',
    'Average game': 'Partie moyenne',
    'Median miss': 'Écart médian',
    'Best game: <b>{pts}</b> on {date}': 'Meilleure partie : <b>{pts}</b> le {date}',
    'Closest guess: <b>{distance}</b> ({where})': 'Meilleure estimation : <b>{distance}</b> ({where})',
    'Farthest: <b>{distance}</b> ({where})': 'La plus lointaine : <b>{distance}</b> ({where})',
    'under {distance}': 'moins de {distance}',
    '{distance} or more': '{distance} ou plus',
    'Loading…': 'Chargement…',
    'No games on record yet. Play today\'s five and come back.': 'Aucune partie enregistrée pour l\'instant. Jouez les cinq du jour et revenez.',
    'Could not load your stats.': 'Impossible de charger vos statistiques.',
  },
  es: {
    'Daily': 'Diaria',
    'Round': 'Ronda',
    'Score': 'Puntos',
    'about': 'acerca de',
    'Every round is a few seconds of real dashcam footage, filmed on a year-long drive around the United States in 2018. Five rounds a day, the same five for everyone. Practice rounds are unlimited.':
      'Cada ronda son unos segundos de imágenes reales de dashcam, grabadas en un viaje de un año por Estados Unidos en 2018. Cinco rondas al día, las mismas para todos. Las rondas de práctica son ilimitadas.',
    'Pause the clip with the pause button or spacebar. Zoom in and look for clues.':
      'Pausa el clip con el botón de pausa o la barra espaciadora. Haz zoom y busca pistas.',
    'All of the footage comes from the <a href="https://dana.lol">A Dana Life</a> project, a livestream that streams the trip 24/7. It\'s available on several platforms, some of which have more games you can play.':
      'Todas las imágenes vienen del proyecto <a href="https://dana.lol">A Dana Life</a>, un directo que emite el viaje las 24 horas. Está en varias plataformas, y algunas tienen más juegos.',
    'Watch on YouTube': 'Ver en YouTube',
    'Guess in realtime on Twitch': 'Adivina en directo en Twitch',
    'Your leaderboard name is': 'Tu nombre en la clasificación es',
    'Generate new name': 'Generar un nombre nuevo',
    'Draw another name': 'Sacar otro nombre',
    'Undo': 'Deshacer',
    'Go back to the name before the last reroll': 'Volver al nombre anterior',
    'Link a device': 'Vincular un dispositivo',
    'Show a code that adds another device\'s scores to yours': 'Mostrar un código que suma a los tuyos los puntos de otro dispositivo',
    'Have a code from another device?': '¿Tienes un código de otro dispositivo?',
    'Join': 'Unirse',
    'Language': 'Idioma',
    'Auto': 'Automático',
    'Units': 'Unidades',
    'Imperial': 'Imperial',
    'Metric': 'Métrico',
    'Running': 'Versión',
    'Reset saved state': 'Restablecer el estado guardado',
    'Dashcam footage ©&nbsp;A Dana Life, all rights reserved': 'Imágenes de dashcam ©&nbsp;A Dana Life, todos los derechos reservados',
    'Drop a pin where you think this clip was filmed': 'Coloca un marcador donde crees que se grabó este clip',
    'This is real footage from a year of traveling in a campervan': 'Son imágenes reales de un año viajando en furgoneta camper',
    'Every player guesses the same 5 clips, new ones daily': 'Todos los jugadores adivinan los mismos 5 clips, nuevos cada día',
    'Play': 'Jugar',
    'Guessr is down for maintenance': 'Guessr está en mantenimiento',
    'It\'s not you! Please check back in a few hours.': '¡No es culpa tuya! Vuelve en unas horas.',
    'Until then, <a href="https://www.twitch.tv/adanalife_">ride along on the live stream</a>.': 'Mientras tanto, <a href="https://www.twitch.tv/adanalife_">acompáñanos en la transmisión en vivo</a>.',
    'OK': 'OK',
    'Learn more': 'Más información',
    'A few seconds of dashcam footage to locate': 'Unos segundos de dashcam para ubicar',
    'Zoom in, or scroll, pinch, or double-click the frame': 'Acercar, o rueda, pellizco o doble clic en la imagen',
    'Zoom in': 'Acercar',
    'Zoom out': 'Alejar',
    'Pause, or press space': 'Pausar, o pulsa espacio',
    'Pause': 'Pausar',
    'Back to all five rounds, or press Escape': 'Volver a las cinco rondas, o pulsa Escape',
    'Back to all five rounds': 'Volver a las cinco rondas',
    'The map is having trouble loading. You can still drop a pin — the grid is the same.': 'El mapa no termina de cargar. Aun así puedes colocar un marcador: la cuadrícula es la misma.',
    'Drop a pin to guess': 'Coloca un marcador para responder',
    'Place random': 'Punto aleatorio',
    'Guess a random point and move on': 'Adivinar un punto al azar y seguir',
    'Share': 'Compartir',
    'Practice': 'Práctica',
    'All my guesses': 'Todas mis respuestas',
    'Somewhere in the United States. Where?': 'En algún lugar de Estados Unidos. ¿Dónde?',
    'Toggle dark mode': 'Cambiar el modo oscuro',
    'Guess': 'Adivinar',
    'Scoring…': 'Puntuando…',
    'Practice rounds': 'Rondas de práctica',
    '{error}. Practice rounds still work.': '{error}. Las rondas de práctica siguen funcionando.',
    'Could not reach the scorer. Try that guess again.': 'No se pudo conectar con el servidor de puntuación. Repite esa respuesta.',
    '<b>{state}</b>, {filmed} — you were off by <b>{distance}</b> for <b>{pts}</b> points.': '<b>{state}</b>, {filmed} — fallaste por <b>{distance}</b> y sumas <b>{pts}</b> puntos.',
    'Next round': 'Siguiente ronda',
    'Could not reach the rounds': 'No se pudieron cargar las rondas',
    '<b>{n}</b> rounds — {daily}<b>{d} daily</b>, {practice}<b>{p} practice</b>. Each line runs from your guess to the truth.': '<b>{n}</b> rondas — {daily}<b>{d} diarias</b>, {practice}<b>{p} de práctica</b>. Cada línea va de tu respuesta al lugar real.',
    'Watch round {n} again': 'Ver la ronda {n} otra vez',
    'Round {n}': 'Ronda {n}',
    'Watch live on YouTube →': 'Ver en directo en YouTube →',
    'A Dana Life: the 24/7 dashcam stream, live on YouTube': 'A Dana Life: el directo de dashcam 24 horas, en vivo en YouTube',
    'Play again': 'Jugar otra vez',
    'Back to today\'s': 'Volver a la de hoy',
    'Daily #{n}': 'Diaria #{n}',
    'Today\'s round is done — {score}. Come back tomorrow, or play practice rounds.': 'La partida de hoy está hecha — {score}. Vuelve mañana o juega rondas de práctica.',
    'Copied': 'Copiado',
    'Copy your result:': 'Copia tu resultado:',
    'Play, or press space': 'Reproducir, o pulsa espacio',
    'Scan from your other device to play as one player': 'Escanea desde tu otro dispositivo para jugar como un solo jugador',
    'Link a device to play as one player': 'Vincular un dispositivo para jugar como un solo jugador',
    'Or enter <b id="linkcode"></b> on the other device.': 'O introduce <b id="linkcode"></b> en el otro dispositivo.',
    'That code is unknown or has expired. Draw a new one on the other device.': 'Ese código es desconocido o ha caducado. Saca uno nuevo en el otro dispositivo.',
    'Could not link the devices just now. Try the code again.': 'No se pudieron vincular los dispositivos ahora mismo. Prueba el código de nuevo.',
    'Link this browser?': '¿Vincular este navegador?',
    'This code belongs to another player.': 'Este código pertenece a otro jugador.',
    'This browser': 'Este navegador',
    'Entered code': 'Código introducido',
    'Scanned code': 'Código escaneado',
    'Name': 'Nombre',
    'Points': 'Puntos',
    'Days played': 'Días jugados',
    'Last played': 'Última partida',
    'Never': 'Nunca',
    'Play as {name}': 'Jugar como {name}',
    'Keep playing as {name}': 'Seguir jugando como {name}',
    'This browser\'s scores will be merged with {name}. Both devices will play as one player from now on.': 'Los puntos de este navegador se combinarán con {name}. Ambos dispositivos jugarán como un solo jugador a partir de ahora.',
    'Rounds played on both, where {name}\'s score is kept: {n}': 'Rondas jugadas en ambos, donde se conservan los puntos de {name}: {n}',
    'Nothing has been played on this browser yet.': 'Todavía no se ha jugado en este navegador.',
    'Add this browser\'s scores to {name}? Both devices will play as one player from now on.': '¿Sumar los puntos de este navegador a {name}? Ambos dispositivos jugarán como un solo jugador a partir de ahora.',
    'your other device': 'tu otro dispositivo',
    'Could not link the devices just now. Open the link again to retry.': 'No se pudieron vincular los dispositivos ahora mismo. Abre el enlace de nuevo para reintentar.',
    // The stats dialog.
    'Your stats': 'Tus estadísticas',
    'How far off you land': 'A qué distancia caes',
    'Average points by round': 'Puntos medios por ronda',
    'States that fool you': 'Los estados que te engañan',
    'By month': 'Por mes',
    'Close': 'Cerrar',
    'Games': 'Partidas',
    'Rounds': 'Rondas',
    'Streak': 'Racha',
    'Longest streak': 'Racha más larga',
    'Average round': 'Ronda media',
    'Average game': 'Partida media',
    'Median miss': 'Error mediano',
    'Best game: <b>{pts}</b> on {date}': 'Mejor partida: <b>{pts}</b> el {date}',
    'Closest guess: <b>{distance}</b> ({where})': 'Mejor intento: <b>{distance}</b> ({where})',
    'Farthest: <b>{distance}</b> ({where})': 'El más lejano: <b>{distance}</b> ({where})',
    'under {distance}': 'menos de {distance}',
    '{distance} or more': '{distance} o más',
    'Loading…': 'Cargando…',
    'No games on record yet. Play today\'s five and come back.': 'Aún no hay partidas registradas. Juega las cinco de hoy y vuelve.',
    'Could not load your stats.': 'No se pudieron cargar tus estadísticas.',
  },
  ru: {
    'Daily': 'Игра дня',
    'Round': 'Раунд',
    'Score': 'Очки',
    'about': 'об игре',
    'Every round is a few seconds of real dashcam footage, filmed on a year-long drive around the United States in 2018. Five rounds a day, the same five for everyone. Practice rounds are unlimited.':
      'Каждый раунд — несколько секунд настоящей записи с видеорегистратора, снятой за год поездки по США в 2018 году. Пять раундов в день, одни и те же для всех. Тренировочные раунды не ограничены.',
    'Pause the clip with the pause button or spacebar. Zoom in and look for clues.':
      'Остановите ролик кнопкой паузы или пробелом. Приблизьте и ищите подсказки.',
    'All of the footage comes from the <a href="https://dana.lol">A Dana Life</a> project, a livestream that streams the trip 24/7. It\'s available on several platforms, some of which have more games you can play.':
      'Все записи — из проекта <a href="https://dana.lol">A Dana Life</a>, круглосуточной трансляции поездки. Она идёт на нескольких платформах, и на некоторых есть ещё игры.',
    'Watch on YouTube': 'Смотреть на YouTube',
    'Guess in realtime on Twitch': 'Угадывать в прямом эфире на Twitch',
    'Your leaderboard name is': 'Ваше имя в таблице лидеров:',
    'Generate new name': 'Сгенерировать новое имя',
    'Draw another name': 'Выбрать другое имя',
    'Undo': 'Отменить',
    'Go back to the name before the last reroll': 'Вернуть прежнее имя',
    'Link a device': 'Привязать устройство',
    'Show a code that adds another device\'s scores to yours': 'Показать код, который добавит очки другого устройства к вашим',
    'Have a code from another device?': 'Есть код с другого устройства?',
    'Join': 'Присоединиться',
    'Language': 'Язык',
    'Auto': 'Авто',
    'Units': 'Единицы',
    'Imperial': 'Имперские',
    'Metric': 'Метрические',
    'Running': 'Версия',
    'Reset saved state': 'Сбросить сохранённое состояние',
    'Dashcam footage ©&nbsp;A Dana Life, all rights reserved': 'Записи с видеорегистратора ©&nbsp;A Dana Life, все права защищены',
    'Drop a pin where you think this clip was filmed': 'Поставьте метку там, где, по-вашему, снят этот ролик',
    'This is real footage from a year of traveling in a campervan': 'Это настоящие записи из года путешествий в автодоме',
    'Every player guesses the same 5 clips, new ones daily': 'Все игроки угадывают одни и те же 5 роликов, каждый день новые',
    'Play': 'Играть',
    'Guessr is down for maintenance': 'Guessr на техобслуживании',
    'It\'s not you! Please check back in a few hours.': 'Дело не в вас! Загляните через несколько часов.',
    'Until then, <a href="https://www.twitch.tv/adanalife_">ride along on the live stream</a>.': 'А пока <a href="https://www.twitch.tv/adanalife_">смотрите прямую трансляцию</a>.',
    'OK': 'OK',
    'Learn more': 'Подробнее',
    'A few seconds of dashcam footage to locate': 'Несколько секунд записи с видеорегистратора, место которой нужно найти',
    'Zoom in, or scroll, pinch, or double-click the frame': 'Приблизить — или колёсико, щипок, двойной клик по кадру',
    'Zoom in': 'Приблизить',
    'Zoom out': 'Отдалить',
    'Pause, or press space': 'Пауза, или нажмите пробел',
    'Pause': 'Пауза',
    'Back to all five rounds, or press Escape': 'Назад ко всем пяти раундам, или нажмите Escape',
    'Back to all five rounds': 'Назад ко всем пяти раундам',
    'The map is having trouble loading. You can still drop a pin — the grid is the same.': 'Карта не загружается. Метку всё равно можно поставить — сетка та же.',
    'Drop a pin to guess': 'Поставьте метку, чтобы ответить',
    'Place random': 'Случайная точка',
    'Guess a random point and move on': 'Ответить случайной точкой и перейти дальше',
    'Share': 'Поделиться',
    'Practice': 'Тренировка',
    'All my guesses': 'Все мои ответы',
    'Somewhere in the United States. Where?': 'Где-то в США. Где?',
    'Toggle dark mode': 'Переключить тёмную тему',
    'Guess': 'Ответить',
    'Scoring…': 'Подсчёт…',
    'Practice rounds': 'Тренировочные раунды',
    '{error}. Practice rounds still work.': '{error}. Тренировочные раунды по-прежнему доступны.',
    'Could not reach the scorer. Try that guess again.': 'Не удалось связаться с сервером подсчёта. Попробуйте ответить ещё раз.',
    '<b>{state}</b>, {filmed} — you were off by <b>{distance}</b> for <b>{pts}</b> points.': '<b>{state}</b>, {filmed} — промах на <b>{distance}</b>, <b>{pts}</b> очков.',
    'Next round': 'Следующий раунд',
    'Could not reach the rounds': 'Не удалось загрузить раунды',
    '<b>{n}</b> rounds — {daily}<b>{d} daily</b>, {practice}<b>{p} practice</b>. Each line runs from your guess to the truth.': '<b>{n}</b> раундов — {daily}<b>{d} игры дня</b>, {practice}<b>{p} тренировки</b>. Каждая линия идёт от вашего ответа к настоящему месту.',
    'Watch round {n} again': 'Пересмотреть раунд {n}',
    'Round {n}': 'Раунд {n}',
    'Watch live on YouTube →': 'Смотреть в прямом эфире на YouTube →',
    'A Dana Life: the 24/7 dashcam stream, live on YouTube': 'A Dana Life: круглосуточная трансляция с видеорегистратора на YouTube',
    'Play again': 'Сыграть ещё',
    'Back to today\'s': 'Назад к игре дня',
    'Daily #{n}': 'День #{n}',
    'Today\'s round is done — {score}. Come back tomorrow, or play practice rounds.': 'Игра дня пройдена — {score}. Возвращайтесь завтра или сыграйте тренировочные раунды.',
    'Copied': 'Скопировано',
    'Copy your result:': 'Скопируйте результат:',
    'Play, or press space': 'Воспроизвести, или нажмите пробел',
    'Scan from your other device to play as one player': 'Отсканируйте с другого устройства, чтобы играть как один игрок',
    'Link a device to play as one player': 'Привязать устройство, чтобы играть как один игрок',
    'Or enter <b id="linkcode"></b> on the other device.': 'Или введите <b id="linkcode"></b> на другом устройстве.',
    'That code is unknown or has expired. Draw a new one on the other device.': 'Код неизвестен или истёк. Получите новый на другом устройстве.',
    'Could not link the devices just now. Try the code again.': 'Не удалось привязать устройства. Попробуйте ввести код ещё раз.',
    'Link this browser?': 'Связать этот браузер?',
    'This code belongs to another player.': 'Этот код принадлежит другому игроку.',
    'This browser': 'Этот браузер',
    'Entered code': 'Введённый код',
    'Scanned code': 'Отсканированный код',
    'Name': 'Имя',
    'Points': 'Очки',
    'Days played': 'Дней в игре',
    'Last played': 'Последняя игра',
    'Never': 'Никогда',
    'Play as {name}': 'Играть как {name}',
    'Keep playing as {name}': 'Продолжить как {name}',
    'This browser\'s scores will be merged with {name}. Both devices will play as one player from now on.': 'Очки этого браузера будут объединены с {name}. Оба устройства теперь будут играть как один игрок.',
    'Rounds played on both, where {name}\'s score is kept: {n}': 'Раунды, сыгранные на обоих, где сохраняются очки {name}: {n}',
    'Nothing has been played on this browser yet.': 'В этом браузере ещё ничего не сыграно.',
    'Add this browser\'s scores to {name}? Both devices will play as one player from now on.': 'Добавить очки этого браузера к {name}? Оба устройства теперь будут играть как один игрок.',
    'your other device': 'вашему другому устройству',
    'Could not link the devices just now. Open the link again to retry.': 'Не удалось привязать устройства. Откройте ссылку ещё раз, чтобы повторить.',
    // The stats dialog.
    'Your stats': 'Ваша статистика',
    'How far off you land': 'Насколько вы промахиваетесь',
    'Average points by round': 'Средние очки по раундам',
    'States that fool you': 'Штаты, которые вас обманывают',
    'By month': 'По месяцам',
    'Close': 'Закрыть',
    'Games': 'Игры',
    'Rounds': 'Раунды',
    'Streak': 'Серия',
    'Longest streak': 'Самая длинная серия',
    'Average round': 'Средний раунд',
    'Average game': 'Средняя игра',
    'Median miss': 'Медианный промах',
    'Best game: <b>{pts}</b> on {date}': 'Лучшая игра: <b>{pts}</b>, {date}',
    'Closest guess: <b>{distance}</b> ({where})': 'Самая точная догадка: <b>{distance}</b> ({where})',
    'Farthest: <b>{distance}</b> ({where})': 'Самая далёкая: <b>{distance}</b> ({where})',
    'under {distance}': 'меньше {distance}',
    '{distance} or more': '{distance} и больше',
    'Loading…': 'Загрузка…',
    'No games on record yet. Play today\'s five and come back.': 'Пока нет записанных игр. Сыграйте сегодняшние пять и возвращайтесь.',
    'Could not load your stats.': 'Не удалось загрузить статистику.',
  },
  cs: {
    'Daily': 'Denní',
    'Round': 'Kolo',
    'Score': 'Skóre',
    'about': 'o hře',
    'Every round is a few seconds of real dashcam footage, filmed on a year-long drive around the United States in 2018. Five rounds a day, the same five for everyone. Practice rounds are unlimited.':
      'Každé kolo je pár vteřin skutečného záznamu z palubní kamery, natočeného během roční cesty po Spojených státech v roce 2018. Pět kol denně, pro všechny stejných. Tréninková kola jsou bez omezení.',
    'Pause the clip with the pause button or spacebar. Zoom in and look for clues.':
      'Klip pozastavíte tlačítkem pauzy nebo mezerníkem. Přibližte si ho a hledejte stopy.',
    'All of the footage comes from the <a href="https://dana.lol">A Dana Life</a> project, a livestream that streams the trip 24/7. It\'s available on several platforms, some of which have more games you can play.':
      'Všechny záběry pocházejí z projektu <a href="https://dana.lol">A Dana Life</a>, nonstop živého přenosu z cesty. Běží na několika platformách a na některých najdete další hry.',
    'Watch on YouTube': 'Sledovat na YouTube',
    'Guess in realtime on Twitch': 'Hádat živě na Twitchi',
    'Your leaderboard name is': 'Vaše jméno v žebříčku je',
    'Generate new name': 'Vygenerovat nové jméno',
    'Draw another name': 'Vylosovat jiné jméno',
    'Undo': 'Zpět',
    'Go back to the name before the last reroll': 'Vrátit se k předchozímu jménu',
    'Link a device': 'Propojit zařízení',
    'Show a code that adds another device\'s scores to yours': 'Zobrazit kód, který k vašemu skóre přidá skóre z jiného zařízení',
    'Have a code from another device?': 'Máte kód z jiného zařízení?',
    'Join': 'Připojit',
    'Language': 'Jazyk',
    'Auto': 'Automaticky',
    'Units': 'Jednotky',
    'Imperial': 'Imperiální',
    'Metric': 'Metrické',
    'Running': 'Verze',
    'Reset saved state': 'Smazat uložený stav',
    'Dashcam footage ©&nbsp;A Dana Life, all rights reserved': 'Záznam z palubní kamery ©&nbsp;A Dana Life, všechna práva vyhrazena',
    'Drop a pin where you think this clip was filmed': 'Umístěte špendlík tam, kde byl podle vás tento klip natočen',
    'This is real footage from a year of traveling in a campervan': 'Jsou to skutečné záběry z roku cestování obytnou dodávkou',
    'Every player guesses the same 5 clips, new ones daily': 'Všichni hráči hádají stejných 5 klipů, každý den nových',
    'Play': 'Hrát',
    'Guessr is down for maintenance': 'Guessr má údržbu',
    'It\'s not you! Please check back in a few hours.': 'Není to vámi! Zkuste to znovu za pár hodin.',
    'Until then, <a href="https://www.twitch.tv/adanalife_">ride along on the live stream</a>.': 'Zatím <a href="https://www.twitch.tv/adanalife_">sledujte živé vysílání</a>.',
    'OK': 'OK',
    'Learn more': 'Zjistit více',
    'A few seconds of dashcam footage to locate': 'Pár vteřin záznamu z palubní kamery k určení místa',
    'Zoom in, or scroll, pinch, or double-click the frame': 'Přiblížit, nebo kolečko, gesto či dvojklik na obraz',
    'Zoom in': 'Přiblížit',
    'Zoom out': 'Oddálit',
    'Pause, or press space': 'Pozastavit, nebo stiskněte mezerník',
    'Pause': 'Pozastavit',
    'Back to all five rounds, or press Escape': 'Zpět na všech pět kol, nebo stiskněte Escape',
    'Back to all five rounds': 'Zpět na všech pět kol',
    'The map is having trouble loading. You can still drop a pin — the grid is the same.': 'Mapa se nenačítá. Špendlík můžete umístit i tak — mřížka je stejná.',
    'Drop a pin to guess': 'Umístěte špendlík a tipněte si',
    'Place random': 'Náhodný bod',
    'Guess a random point and move on': 'Tipnout náhodný bod a pokračovat',
    'Share': 'Sdílet',
    'Practice': 'Trénink',
    'All my guesses': 'Všechny mé tipy',
    'Somewhere in the United States. Where?': 'Někde ve Spojených státech. Kde?',
    'Toggle dark mode': 'Přepnout tmavý režim',
    'Guess': 'Tipnout',
    'Scoring…': 'Počítám…',
    'Practice rounds': 'Tréninková kola',
    '{error}. Practice rounds still work.': '{error}. Tréninková kola fungují dál.',
    'Could not reach the scorer. Try that guess again.': 'Server pro skóre je nedostupný. Zkuste tip znovu.',
    '<b>{state}</b>, {filmed} — you were off by <b>{distance}</b> for <b>{pts}</b> points.': '<b>{state}</b>, {filmed} — byli jste vedle o <b>{distance}</b>, za <b>{pts}</b> bodů.',
    'Next round': 'Další kolo',
    'Could not reach the rounds': 'Kola se nepodařilo načíst',
    '<b>{n}</b> rounds — {daily}<b>{d} daily</b>, {practice}<b>{p} practice</b>. Each line runs from your guess to the truth.': '<b>{n}</b> kol — {daily}<b>{d} denních</b>, {practice}<b>{p} tréninkových</b>. Každá čára vede od vašeho tipu ke skutečnému místu.',
    'Watch round {n} again': 'Přehrát kolo {n} znovu',
    'Round {n}': 'Kolo {n}',
    'Watch live on YouTube →': 'Sledovat živě na YouTube →',
    'A Dana Life: the 24/7 dashcam stream, live on YouTube': 'A Dana Life: nonstop přenos z palubní kamery, živě na YouTube',
    'Play again': 'Hrát znovu',
    'Back to today\'s': 'Zpět na dnešní',
    'Daily #{n}': 'Den #{n}',
    'Today\'s round is done — {score}. Come back tomorrow, or play practice rounds.': 'Dnešní hra je hotová — {score}. Vraťte se zítra, nebo si zahrajte tréninková kola.',
    'Copied': 'Zkopírováno',
    'Copy your result:': 'Zkopírujte svůj výsledek:',
    'Play, or press space': 'Přehrát, nebo stiskněte mezerník',
    'Scan from your other device to play as one player': 'Naskenujte z druhého zařízení a hrajte jako jeden hráč',
    'Link a device to play as one player': 'Propojit zařízení a hrát jako jeden hráč',
    'Or enter <b id="linkcode"></b> on the other device.': 'Nebo na druhém zařízení zadejte <b id="linkcode"></b>.',
    'That code is unknown or has expired. Draw a new one on the other device.': 'Kód je neznámý nebo vypršel. Vygenerujte si na druhém zařízení nový.',
    'Could not link the devices just now. Try the code again.': 'Zařízení se teď nepodařilo propojit. Zkuste kód znovu.',
    'Link this browser?': 'Propojit tento prohlížeč?',
    'This code belongs to another player.': 'Tento kód patří jinému hráči.',
    'This browser': 'Tento prohlížeč',
    'Entered code': 'Zadaný kód',
    'Scanned code': 'Naskenovaný kód',
    'Name': 'Jméno',
    'Points': 'Body',
    'Days played': 'Odehrané dny',
    'Last played': 'Naposledy',
    'Never': 'Nikdy',
    'Play as {name}': 'Hrát jako {name}',
    'Keep playing as {name}': 'Dál hrát jako {name}',
    'This browser\'s scores will be merged with {name}. Both devices will play as one player from now on.': 'Skóre tohoto prohlížeče se sloučí s hráčem {name}. Obě zařízení odteď hrají jako jeden hráč.',
    'Rounds played on both, where {name}\'s score is kept: {n}': 'Kola odehraná na obou, kde zůstává skóre hráče {name}: {n}',
    'Nothing has been played on this browser yet.': 'V tomto prohlížeči se zatím nehrálo.',
    'Add this browser\'s scores to {name}? Both devices will play as one player from now on.': 'Přidat skóre tohoto prohlížeče k {name}? Obě zařízení odteď hrají jako jeden hráč.',
    'your other device': 'vašemu druhému zařízení',
    'Could not link the devices just now. Open the link again to retry.': 'Zařízení se teď nepodařilo propojit. Otevřete odkaz znovu a zkuste to.',
    // The stats dialog.
    'Your stats': 'Vaše statistiky',
    'How far off you land': 'Jak daleko se trefujete',
    'Average points by round': 'Průměrné body podle kola',
    'States that fool you': 'Státy, které vás pletou',
    'By month': 'Podle měsíců',
    'Close': 'Zavřít',
    'Games': 'Hry',
    'Rounds': 'Kola',
    'Streak': 'Série',
    'Longest streak': 'Nejdelší série',
    'Average round': 'Průměrné kolo',
    'Average game': 'Průměrná hra',
    'Median miss': 'Mediánová odchylka',
    'Best game: <b>{pts}</b> on {date}': 'Nejlepší hra: <b>{pts}</b>, {date}',
    'Closest guess: <b>{distance}</b> ({where})': 'Nejbližší tip: <b>{distance}</b> ({where})',
    'Farthest: <b>{distance}</b> ({where})': 'Nejvzdálenější: <b>{distance}</b> ({where})',
    'under {distance}': 'méně než {distance}',
    '{distance} or more': '{distance} a více',
    'Loading…': 'Načítání…',
    'No games on record yet. Play today\'s five and come back.': 'Zatím žádné zaznamenané hry. Zahrajte si dnešních pět a vraťte se.',
    'Could not load your stats.': 'Statistiky se nepodařilo načíst.',
  },
};

export const LANGUAGES = Object.keys(STRINGS);

// Each language's name in itself, for the About panel's picker.
export const NAMES = { en: 'English', fr: 'Français', es: 'Español', ru: 'Русский', cs: 'Čeština' };

// The localStorage key the Units picker saves 'mi' or 'km' under.
export const UNITS_KEY = 'units';

// A saved choice, else miles where the browser's first language implies a
// region that signs its roads in miles, else kilometers.
export function pickUnits(preferred, saved = null) {
  if (saved === 'mi' || saved === 'km') return saved;
  let region = 'US';
  try {
    region = new Intl.Locale(preferred[0] ?? 'en').maximize().region;
  } catch {
    /* an unparseable tag keeps the US default */
  }
  return ['US', 'GB', 'LR', 'MM'].includes(region) ? 'mi' : 'km';
}

// A distance in whole miles or kilometers, with the unit written the page's way.
export function formatDistance(km, units, lang = LANG) {
  const metric = units === 'km';
  return new Intl.NumberFormat(lang, { style: 'unit', unit: metric ? 'kilometer' : 'mile', maximumFractionDigits: 0 })
    .format(metric ? km : km * 0.621371);
}

// The localStorage key the picker saves a choice under; none saved is Auto.
export const LANG_KEY = 'lang';

// The first browser language a table exists for, by its two-letter prefix;
// English when none is. `?lang=` wins when it names a table, then the
// picker's saved choice.
export function pickLanguage(preferred, query = '', saved = null) {
  for (const asked of [new URLSearchParams(query).get('lang'), saved]) {
    if (asked === 'en' || (asked && STRINGS[asked])) return asked;
  }
  for (const tag of preferred) {
    const lang = tag.slice(0, 2).toLowerCase();
    if (STRINGS[lang]) return lang;
  }
  return 'en';
}

function savedLanguage() {
  try {
    return globalThis.localStorage?.getItem(LANG_KEY) ?? null;
  } catch {
    return null; // storage refused: the browser's language stands
  }
}

export const LANG = pickLanguage(globalThis.navigator?.languages ?? [], globalThis.location?.search, savedLanguage());

// The string for `key` in the page's language, English when there is no row,
// with each `{name}` filled from `vars`.
export function t(key, vars = {}) {
  let out = STRINGS[LANG]?.[key] ?? key;
  for (const [name, value] of Object.entries(vars)) out = out.replaceAll(`{${name}}`, value);
  return out;
}

// Rewrites every marked element and attribute in place. Whitespace inside a
// key collapses to single spaces, so the markup can wrap a sentence freely.
export function translatePage(root = document) {
  if (LANG === 'en') return;
  root.documentElement.lang = LANG;
  for (const node of root.querySelectorAll('[data-i18n]')) {
    node.innerHTML = t(node.innerHTML.replace(/\s+/g, ' ').trim());
  }
  for (const node of root.querySelectorAll('[data-i18n-attr]')) {
    for (const attr of node.dataset.i18nAttr.split(' ')) node.setAttribute(attr, t(node.getAttribute(attr)));
  }
}
