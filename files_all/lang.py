# -*- coding: utf-8 -*-
"""اللغات: عربي وإنجليزي وإيطالي وإسباني.

اللعبة كلها مكتوبة بالعربي في الكود، والترجمة بتحصل عند لحظة الكلام والكتابة:
كل نص عربي بيعدّي على tr() فبيتترجم للغة المختارة. النصوص المركّبة (زي
"العب الجولة ١ ضد الأهلي") بتتترجم جزء جزء، عشان ماتحتاجش إعادة كتابة كل سطر.
"""
import re

LANGS = ['ar', 'en', 'it', 'es']

LANG_NAMES = {
    'ar': 'العربية',
    'en': 'English',
    'it': 'Italiano',
    'es': 'Español',
}

# كود الصوت لكل لغة (لويندوز: بنختار صوت بنفس اللغة لو موجود)
VOICE_CULTURE = {'ar': 'ar', 'en': 'en', 'it': 'it', 'es': 'es'}

AR_DIGITS = ['صفر', 'واحد', 'اتنين', 'تلاتة', 'أربعة', 'خمسة', 'ستة', 'سبعة', 'تمانية',
             'تسعة', 'عشرة', 'حداشر', 'اتناشر', 'تلتاشر', 'أربعتاشر', 'خمستاشر',
             'ستاشر', 'سبعتاشر', 'تمانتاشر', 'تسعتاشر']
AR_TENS = {20: 'عشرين', 30: 'تلاتين', 40: 'أربعين', 50: 'خمسين', 60: 'ستين',
           70: 'سبعين', 80: 'تمنين', 90: 'تسعين'}

_current = 'ar'


def set_lang(code):
    global _current
    code = (code or 'ar').lower()[:2]
    _current = code if code in LANGS else 'ar'
    return _current


def get_lang():
    return _current


def is_rtl():
    return _current == 'ar'


def num(n):
    """الأرقام: كلام عربي لو اللغة عربي، وأرقام عادية لأي لغة تانية."""
    try:
        n = int(round(float(n)))
    except (TypeError, ValueError):
        return str(n)
    if _current != 'ar':
        return str(n)
    if n < 0:
        return 'سالب ' + num(-n)
    if n < 20:
        return AR_DIGITS[n]
    if n < 100:
        tens = (n // 10) * 10
        rest = n % 10
        if rest == 0:
            return AR_TENS.get(tens, str(n))
        return AR_TENS.get(tens, str(tens)) + ' و' + AR_DIGITS[rest]
    if n < 1000:
        h = n // 100
        rest = n % 100
        head = 'مية' if h == 1 else ('ميتين' if h == 2 else AR_DIGITS[h] + ' مية')
        return head if rest == 0 else head + ' و' + num(rest)
    return str(n)


# --- أسماء الأندية باللاتيني: أسماء حقيقية، مش ترجمة حرفية ---
CLUB_NAMES = {
    'الأهلي': {'en': 'Al Ahly', 'it': 'Al Ahly', 'es': 'Al Ahly'},
    'الزمالك': {'en': 'Zamalek', 'it': 'Zamalek', 'es': 'Zamalek'},
    'بيراميدز': {'en': 'Pyramids FC', 'it': 'Pyramids FC', 'es': 'Pyramids FC'},
    'المصري البورسعيدي': {'en': 'Al Masry', 'it': 'Al Masry', 'es': 'Al Masry'},
    'الإسماعيلي': {'en': 'Ismaily', 'it': 'Ismaily', 'es': 'Ismaily'},
    'الاتحاد السكندري': {'en': 'Al Ittihad Alexandria', 'it': 'Al Ittihad Alessandria',
                          'es': 'Al Ittihad Alejandría'},
    'سيراميكا كليوباترا': {'en': 'Ceramica Cleopatra', 'it': 'Ceramica Cleopatra',
                            'es': 'Ceramica Cleopatra'},
    'طلائع الجيش': {'en': "Tala'ea El Gaish", 'it': "Tala'ea El Gaish", 'es': "Tala'ea El Gaish"},
    'مانشستر سيتي': {'en': 'Manchester City', 'it': 'Manchester City', 'es': 'Manchester City'},
    'ليفربول': {'en': 'Liverpool', 'it': 'Liverpool', 'es': 'Liverpool'},
    'أرسنال': {'en': 'Arsenal', 'it': 'Arsenal', 'es': 'Arsenal'},
    'تشيلسي': {'en': 'Chelsea', 'it': 'Chelsea', 'es': 'Chelsea'},
    'مانشستر يونايتد': {'en': 'Manchester United', 'it': 'Manchester United',
                         'es': 'Manchester United'},
    'توتنهام': {'en': 'Tottenham', 'it': 'Tottenham', 'es': 'Tottenham'},
    'نيوكاسل': {'en': 'Newcastle', 'it': 'Newcastle', 'es': 'Newcastle'},
    'أستون فيلا': {'en': 'Aston Villa', 'it': 'Aston Villa', 'es': 'Aston Villa'},
    'ريال مدريد': {'en': 'Real Madrid', 'it': 'Real Madrid', 'es': 'Real Madrid'},
    'برشلونة': {'en': 'Barcelona', 'it': 'Barcellona', 'es': 'Barcelona'},
    'أتلتيكو مدريد': {'en': 'Atletico Madrid', 'it': 'Atletico Madrid', 'es': 'Atletico Madrid'},
    'أتلتيك بلباو': {'en': 'Athletic Bilbao', 'it': 'Athletic Bilbao', 'es': 'Athletic Bilbao'},
    'إنتر ميلان': {'en': 'Inter', 'it': 'Inter', 'es': 'Inter'},
    'ميلان': {'en': 'AC Milan', 'it': 'Milan', 'es': 'Milan'},
    'يوفنتوس': {'en': 'Juventus', 'it': 'Juventus', 'es': 'Juventus'},
    'نابولي': {'en': 'Napoli', 'it': 'Napoli', 'es': 'Napoli'},
    'بايرن ميونخ': {'en': 'Bayern Munich', 'it': 'Bayern Monaco', 'es': 'Bayern de Múnich'},
    'بوروسيا دورتموند': {'en': 'Borussia Dortmund', 'it': 'Borussia Dortmund',
                          'es': 'Borussia Dortmund'},
    'باير ليفركوزن': {'en': 'Bayer Leverkusen', 'it': 'Bayer Leverkusen',
                       'es': 'Bayer Leverkusen'},
    'باريس سان جيرمان': {'en': 'Paris Saint-Germain', 'it': 'Paris Saint-Germain',
                          'es': 'Paris Saint-Germain'},
    'الدوري المصري': {'en': 'Egyptian Premier League', 'it': 'Premier League egiziana',
                       'es': 'Liga Egipcia'},
    'الدوري الإنجليزي': {'en': 'English Premier League', 'it': 'Premier League inglese',
                          'es': 'Premier League inglesa'},
    'الدوري الإسباني': {'en': 'Spanish La Liga', 'it': 'Liga spagnola', 'es': 'La Liga española'},
    'الدوري الإيطالي': {'en': 'Italian Serie A', 'it': 'Serie A', 'es': 'Serie A italiana'},
    'الدوري الألماني': {'en': 'German Bundesliga', 'it': 'Bundesliga', 'es': 'Bundesliga alemana'},
    'دوري أبطال أوروبا': {'en': 'Champions League', 'it': 'Champions League',
                           'es': 'Liga de Campeones'},
}

# القواميس: كل نص عربي وبمقابله التلات لغات
S = {
    # --- القوائم ---
    'ماتش ودية': {'en': 'Friendly match', 'it': 'Partita amichevole', 'es': 'Partido amistoso'},
    'الدوري': {'en': 'League', 'it': 'Campionato', 'es': 'Liga'},
    'الكأس': {'en': 'Cup', 'it': 'Coppa', 'es': 'Copa'},
    'تدريب ركلات الترجيح': {'en': 'Penalty practice', 'it': 'Allenamento rigori',
                             'es': 'Práctica de penales'},
    'الإعدادات': {'en': 'Settings', 'it': 'Impostazioni', 'es': 'Ajustes'},
    'المساعدة': {'en': 'Help', 'it': 'Aiuto', 'es': 'Ayuda'},
    'البحث عن تحديثات': {'en': 'Check for updates', 'it': 'Cerca aggiornamenti',
                          'es': 'Buscar actualizaciones'},
    'اللغة': {'en': 'Language', 'it': 'Lingua', 'es': 'Idioma'},
    'رجوع': {'en': 'Back', 'it': 'Indietro', 'es': 'Atrás'},
    'لعب': {'en': 'Play', 'it': 'Gioca', 'es': 'Jugar'},
    'العب': {'en': 'Play', 'it': 'Gioca', 'es': 'Jugar'},
    # --- الإعدادات: أسماء الصفوف ---
    'المستوى': {'en': 'Difficulty', 'it': 'Difficoltà', 'es': 'Dificultad'},
    'طول الماتش': {'en': 'Match length', 'it': 'Durata partita', 'es': 'Duración del partido'},
    'سرعة اللعب': {'en': 'Game speed', 'it': 'Velocità di gioco', 'es': 'Velocidad de juego'},
    'صوت الجمهور': {'en': 'Crowd volume', 'it': 'Volume folla', 'es': 'Volumen de la afición'},
    'صوت لاعيبتك': {'en': 'Your team volume', 'it': 'Volume dei tuoi giocatori',
                     'es': 'Volumen de tu equipo'},
    'صوت لاعيبة الخصم': {'en': 'Opponent volume', 'it': 'Volume avversari',
                          'es': 'Volumen del rival'},
    'التعليق': {'en': 'Commentary', 'it': 'Telecronaca', 'es': 'Comentario'},
    'صوت المعلق': {'en': 'Commentator volume', 'it': 'Volume telecronista',
                    'es': 'Volumen del comentarista'},
    'المزيكا': {'en': 'Music', 'it': 'Musica', 'es': 'Música'},
    'عرض الاستريو': {'en': 'Stereo width', 'it': 'Ampiezza stereo', 'es': 'Amplitud estéreo'},
    'الصوت اللي بيتكلم': {'en': 'Speaking voice', 'it': 'Voce che parla', 'es': 'Voz que habla'},
    'نغمة الكورة': {'en': 'Ball tone', 'it': 'Tono della palla', 'es': 'Tono del balón'},
    'قارئ اللعب': {'en': 'Play reader', 'it': 'Lettore di gioco', 'es': 'Lector de juego'},
    'سرعة الكلام': {'en': 'Speech rate', 'it': 'Velocità della voce', 'es': 'Velocidad de voz'},
    'طول الجملة': {'en': 'Sentence length', 'it': 'Lunghezza frasi', 'es': 'Longitud de frases'},
    'اختبار الاستريو': {'en': 'Stereo test', 'it': 'Test stereo', 'es': 'Prueba de estéreo'},
    'إيقاف الكلام': {'en': 'Stop speech', 'it': 'Ferma la voce', 'es': 'Detener la voz'},
    'إنتر: شمال وبعدين يمين': {'en': 'Enter: left, then right',
                                 'it': 'Invio: sinistra, poi destra',
                                 'es': 'Intro: izquierda, luego derecha'},
    'دوس كيو في أي وقت': {'en': 'Press Q any time', 'it': 'Premi Q quando vuoi',
                           'es': 'Pulsa Q cuando quieras'},
    'إنتر أو إسكيب': {'en': 'Enter or Escape', 'it': 'Invio o Esc', 'es': 'Intro o Escape'},
    'شغال': {'en': 'On', 'it': 'Attivo', 'es': 'Activado'},
    'مقفول': {'en': 'Off', 'it': 'Spento', 'es': 'Desactivado'},
    'شغالة': {'en': 'On', 'it': 'Attiva', 'es': 'Activada'},
    'مقفولة': {'en': 'Off', 'it': 'Spenta', 'es': 'Desactivada'},
    'سهل': {'en': 'Easy', 'it': 'Facile', 'es': 'Fácil'},
    'متوسط': {'en': 'Normal', 'it': 'Normale', 'es': 'Normal'},
    'صعب': {'en': 'Hard', 'it': 'Difficile', 'es': 'Difícil'},
    'عشر دقايق': {'en': '10 minutes', 'it': '10 minuti', 'es': '10 minutos'},
    'عشرين دقيقة': {'en': '20 minutes', 'it': '20 minuti', 'es': '20 minutos'},
    'تلاتين دقيقة': {'en': '30 minutes', 'it': '30 minuti', 'es': '30 minutos'},
    'تسعين دقيقة': {'en': '90 minutes', 'it': '90 minuti', 'es': '90 minutos'},
    'هادي': {'en': 'Slow', 'it': 'Lenta', 'es': 'Lenta'},
    'عادي': {'en': 'Normal', 'it': 'Normale', 'es': 'Normal'},
    'سريع': {'en': 'Fast', 'it': 'Veloce', 'es': 'Rápida'},
    'بطيء': {'en': 'Slow', 'it': 'Lenta', 'es': 'Lenta'},
    'قصيرة': {'en': 'Short', 'it': 'Corte', 'es': 'Cortas'},
    'متوسطة': {'en': 'Medium', 'it': 'Medie', 'es': 'Medias'},
    'طويلة': {'en': 'Long', 'it': 'Lunghe', 'es': 'Largas'},
    ' في المية': {'en': ' percent', 'it': ' per cento', 'es': ' por ciento'},
    'قارئ الشاشة': {'en': 'Screen reader', 'it': 'Lettore di schermo', 'es': 'Lector de pantalla'},
    'صوت اللعبة': {'en': 'Game voice', 'it': 'Voce del gioco', 'es': 'Voz del juego'},
    'تلقائي، دلوقتي ': {'en': 'Automatic, now ', 'it': 'Automatico, ora ',
                         'es': 'Automático, ahora '},
    # --- التشكيل والخطة ---
    'أربعة أربعة اتنين': {'en': 'four four two', 'it': 'quattro quattro due',
                           'es': 'cuatro cuatro dos'},
    'أربعة تلاتة تلاتة': {'en': 'four three three', 'it': 'quattro tre tre',
                           'es': 'cuatro tres tres'},
    'تلاتة خمسة اتنين': {'en': 'three five two', 'it': 'tre cinque due', 'es': 'tres cinco dos'},
    'خمسة تلاتة اتنين': {'en': 'five three two', 'it': 'cinque tre due', 'es': 'cinco tres dos'},
    'دفاعي': {'en': 'defensive', 'it': 'difensiva', 'es': 'defensiva'},
    'متوازن': {'en': 'balanced', 'it': 'equilibrata', 'es': 'equilibrada'},
    'هجومي': {'en': 'attacking', 'it': 'offensiva', 'es': 'ofensiva'},
    'التشكيل: ': {'en': 'Formation: ', 'it': 'Modulo: ', 'es': 'Formación: '},
    'الخطة: ': {'en': 'Plan: ', 'it': 'Piano: ', 'es': 'Plan: '},
    'الخطة بقت ': {'en': 'Plan is now ', 'it': 'Piano ora ', 'es': 'Plan ahora '},
    'التشكيل بقى ': {'en': 'Formation is now ', 'it': 'Modulo ora ', 'es': 'Formación ahora '},
    'شوف التشكيلة': {'en': 'Read the line-up', 'it': 'Leggi la formazione',
                      'es': 'Escuchar la alineación'},
    'تشكيلة ': {'en': 'Line-up of ', 'it': 'Formazione di ', 'es': 'Alineación de '},
    '، تشكيل ': {'en': ', formation ', 'it': ', modulo ', 'es': ', formación '},
    # --- الماتش ---
    'اللاعبين بيدخلوا الملعب. %s قصاد %s.': {
        'en': 'The players walk out. %s against %s.',
        'it': 'Le squadre entrano in campo. %s contro %s.',
        'es': 'Los equipos salen al campo. %s contra %s.'},
    'الماتش بدأ.': {'en': 'The match has started.', 'it': 'La partita è iniziata.',
                     'es': 'El partido ha comenzado.'},
    'إحنا في الملعب، %s بيستقبل %s.': {
        'en': 'We are at the ground, %s host %s.',
        'it': 'Siamo allo stadio, %s ospita %s.',
        'es': 'Estamos en el estadio, %s recibe a %s.'},
    'جوووول! ': {'en': 'Goooal! ', 'it': 'Goooal! ', 'es': '¡Goool! '},
    '. النتيجة ': {'en': '. The score is ', 'it': '. Il risultato è ', 'es': '. El marcador '},
    'نص الماتش. النتيجة ': {'en': 'Half time. The score is ', 'it': 'Fine primo tempo. Il risultato è ',
                             'es': 'Descanso. El marcador '},
    'الماتش خلص. %s %s، %s %s.': {'en': 'Full time. %s %s, %s %s.',
                                   'it': 'Fine partita. %s %s, %s %s.',
                                   'es': 'Final. %s %s, %s %s.'},
    'نهاية الماتش. %s %s، %s %s.': {'en': 'That is full time. %s %s, %s %s.',
                                     'it': 'È finita. %s %s, %s %s.',
                                     'es': 'Final del partido. %s %s, %s %s.'},
    'كمّلنا.': {'en': 'Back to the match.', 'it': 'Riprendiamo.', 'es': 'Seguimos.'},
    'التبديلات: فاضل ': {'en': 'Substitutions: ', 'it': 'Sostituzioni: ', 'es': 'Cambios: '},
    'التبديلات': {'en': 'Substitutions', 'it': 'Sostituzioni', 'es': 'Cambios'},
    'كمّل اللعب': {'en': 'Resume the match', 'it': 'Riprendi la partita', 'es': 'Continuar el partido'},
    'الإحصائيات': {'en': 'Statistics', 'it': 'Statistiche', 'es': 'Estadísticas'},
    'إنهاء الماتش': {'en': 'End the match', 'it': 'Termina la partita', 'es': 'Terminar el partido'},
    'ارجع للقايمة الرئيسية': {'en': 'Back to the main menu', 'it': 'Torna al menu principale',
                              'es': 'Volver al menú principal'},
    'مفيش بدلاء': {'en': 'No substitutes', 'it': 'Nessuna riserva', 'es': 'Sin suplentes'},
    'مفيش بدلاء فاضلين على الدكة.': {'en': 'No substitutes left on the bench.',
                                      'it': 'Non ci sono più riserve in panchina.',
                                      'es': 'No quedan suplentes en el banquillo.'},
    'مفيش تبديلات فاضلة.': {'en': 'No substitutions left.', 'it': 'Nessuna sostituzione rimasta.',
                             'es': 'No quedan cambios.'},
    'مش عارف أبدّل.': {'en': 'I cannot make that substitution.',
                        'it': 'Non posso fare questa sostituzione.',
                        'es': 'No puedo hacer ese cambio.'},
    'التبديلات. فاضل لك ': {'en': 'Substitutions. You have ', 'it': 'Sostituzioni. Ti restano ',
                             'es': 'Cambios. Te quedan '},
    ' تبديلات. اختار مين يدخل.': {'en': ' left. Choose who comes on.',
                                  'it': ' sostituzioni. Scegli chi entra.',
                                  'es': ' cambios. Elige quién entra.'},
    'مين يخرج؟ دي لاعيبة فريقك اللي في الملعب.': {
        'en': 'Who goes off? These are your players on the pitch.',
        'it': 'Chi esce? Questi sono i tuoi giocatori in campo.',
        'es': '¿Quién sale? Estos son tus jugadores en el campo.'},
    'دخل %s مكان %s. فاضل لك %s تبديلات.': {
        'en': '%s comes on for %s. You have %s substitutions left.',
        'it': '%s entra al posto di %s. Ti restano %s sostituzioni.',
        'es': '%s entra por %s. Te quedan %s cambios.'},
    # --- الحكم ---
    'ركنية': {'en': 'Corner.', 'it': 'Calcio d\'angolo.', 'es': 'Córner.'},
    'ضربة مرمى': {'en': 'Goal kick.', 'it': 'Rinvio dal fondo.', 'es': 'Saque de puerta.'},
    'تماس': {'en': 'Throw-in.', 'it': 'Rimessa laterale.', 'es': 'Saque de banda.'},
    'طرد! ': {'en': 'Red card! ', 'it': 'Espulsione! ', 'es': '¡Roja! '},
    'لاعب منك': {'en': 'one of your players', 'it': 'un tuo giocatore', 'es': 'un jugador tuyo'},
    'لاعب من الخصم': {'en': 'an opponent', 'it': 'un avversario', 'es': 'un jugador rival'},
    ' خرج من الملعب.': {'en': ' is off the pitch.', 'it': ' è fuori dal campo.',
                        'es': ' se va del campo.'},
    'إنذار، بطاقة صفراء.': {'en': 'Yellow card.', 'it': 'Cartellino giallo.',
                             'es': 'Tarjeta amarilla.'},
    'خطأ.': {'en': 'Foul.', 'it': 'Fallo.', 'es': 'Falta.'},
    # --- قارئ اللعب ---
    'الكورة عندك': {'en': 'Ball at your feet', 'it': 'Palla tra i piedi', 'es': 'Balón en tus pies'},
    'الكورة جاية عليك': {'en': 'The ball is coming at you', 'it': 'La palla arriva verso di te',
                          'es': 'El balón viene hacia ti'},
    'دفاعك': {'en': 'your defence', 'it': 'la tua difesa', 'es': 'tu defensa'},
    'الخصم في دفاعك ': {'en': 'The opponent is in your defence ', 'it': 'L\'avversario è nella tua difesa ',
                         'es': 'El rival está en tu defensa '},
    'دفاع الخصم': {'en': 'the opponent half', 'it': 'la metà campo avversaria',
                    'es': 'el campo rival'},
    'هجمة ': {'en': 'Attack ', 'it': 'Attacco ', 'es': 'Ataque '},
    'الكورة ': {'en': 'The ball ', 'it': 'La palla ', 'es': 'El balón '},
    'وسط الملعب': {'en': 'in midfield', 'it': 'a centrocampo', 'es': 'en el mediocampo'},
    'على الشمال': {'en': 'on the left', 'it': 'a sinistra', 'es': 'a la izquierda'},
    'على اليمين': {'en': 'on the right', 'it': 'a destra', 'es': 'a la derecha'},
    'في النص': {'en': 'in the middle', 'it': 'al centro', 'es': 'en el centro'},
    'قريبة منك': {'en': 'close to you', 'it': 'vicina a te', 'es': 'cerca de ti'},
    'بعيدة عنك': {'en': 'far from you', 'it': 'lontana da te', 'es': 'lejos de ti'},
    'الكورة في رجلك': {'en': 'the ball is at your feet', 'it': 'la palla è tra i tuoi piedi',
                        'es': 'el balón está en tus pies'},
    'قرب من مرمى الخصم': {'en': 'near the opponent goal', 'it': 'vicino alla porta avversaria',
                           'es': 'cerca de la portería rival'},
    'لسه بعيدة عن المرمى': {'en': 'still far from the goal', 'it': 'ancora lontana dalla porta',
                             'es': 'todavía lejos de la portería'},
    'عندك': {'en': 'with you', 'it': 'con te', 'es': 'contigo'},
    'مع زميلك': {'en': 'with a team-mate', 'it': 'con un compagno', 'es': 'con un compañero'},
    'مع الخصم': {'en': 'with the opponent', 'it': 'con l\'avversario', 'es': 'con el rival'},
    'سايبة': {'en': 'loose', 'it': 'libera', 'es': 'suelto'},
    'الكورة مع زميلك ': {'en': 'The ball is with a team-mate ', 'it': 'La palla è con un compagno ',
                          'es': 'El balón está con un compañero '},
    'الخصم معاه الكورة ': {'en': 'The opponent has the ball ', 'it': 'L\'avversario ha la palla ',
                            'es': 'El rival tiene el balón '},
    'الكورة سايبة ': {'en': 'The ball is loose ', 'it': 'La palla è libera ',
                       'es': 'El balón está suelto '},
    # --- الإحصائيات ---
    'مفيش ماتش شغال': {'en': 'No match in progress', 'it': 'Nessuna partita in corso',
                        'es': 'No hay partido en curso'},
    'الدقيقة ': {'en': 'Minute ', 'it': 'Minuto ', 'es': 'Minuto '},
    'النتيجة ': {'en': 'Score ', 'it': 'Risultato ', 'es': 'Marcador '},
    'تسديداتك ': {'en': 'Your shots ', 'it': 'I tuoi tiri ', 'es': 'Tus tiros '},
    '، تسديداتهم ': {'en': ', their shots ', 'it': ', i loro tiri ', 'es': ', sus tiros '},
    'تصديات حارسك ': {'en': 'Your keeper saves ', 'it': 'Parate del tuo portiere ',
                       'es': 'Paradas de tu portero '},
    '، تصديات حارسهم ': {'en': ', their keeper saves ', 'it': ', parate del loro portiere ',
                          'es': ', paradas de su portero '},
    'تدخلاتك ': {'en': 'Your tackles ', 'it': 'I tuoi contrasti ', 'es': 'Tus entradas '},
    '، تدخلاتهم ': {'en': ', their tackles ', 'it': ', i loro contrasti ', 'es': ', sus entradas '},
    'تمريراتك ': {'en': 'Your passes ', 'it': 'I tuoi passaggi ', 'es': 'Tus pases '},
    '، تمريراتهم ': {'en': ', their passes ', 'it': ', i loro passaggi ', 'es': ', sus pases '},
    'أخطاء الماتش ': {'en': 'Fouls in the match ', 'it': 'Falli nella partita ',
                       'es': 'Faltas del partido '},
    'إنذاراتك ': {'en': 'Your yellows ', 'it': 'I tuoi gialli ', 'es': 'Tus amarillas '},
    '، طرد ': {'en': ', reds ', 'it': ', espulsioni ', 'es': ', rojas '},
    ' مقابل ': {'en': ' to ', 'it': ' a ', 'es': ' a '},
    '، ': {'en': ', ', 'it': ', ', 'es': ', '},
    '،': {'en': ',', 'it': ',', 'es': ','},
    # --- الموسم والكأس ---
    'ابدأ موسم': {'en': 'Start a season', 'it': 'Inizia una stagione', 'es': 'Empezar temporada'},
    'ابدأ كأس': {'en': 'Start a cup', 'it': 'Inizia una coppa', 'es': 'Empezar una copa'},
    'بدأنا موسم جديد في ': {'en': 'A new season has started in the ', 'it': 'Nuova stagione in ',
                             'es': 'Nueva temporada en la '},
    'بدأنا كأس جديد.': {'en': 'A new cup has started.', 'it': 'Nuova coppa iniziata.',
                         'es': 'Nueva copa iniciada.'},
    'العب الجولة ': {'en': 'Play round ', 'it': 'Gioca la giornata ', 'es': 'Juega la jornada '},
    ' ضد ': {'en': ' against ', 'it': ' contro ', 'es': ' contra '},
    'الترتيب': {'en': 'Table', 'it': 'Classifica', 'es': 'Clasificación'},
    'مبارياتي': {'en': 'My fixtures', 'it': 'Le mie partite', 'es': 'Mis partidos'},
    'موسم جديد': {'en': 'New season', 'it': 'Nuova stagione', 'es': 'Nueva temporada'},
    'كأس جديد': {'en': 'New cup', 'it': 'Nuova coppa', 'es': 'Nueva copa'},
    'نتايجي': {'en': 'My results', 'it': 'I miei risultati', 'es': 'Mis resultados'},
    'الموسم خلص. مركزك ': {'en': 'The season is over. You finished ', 'it': 'Stagione finita. Sei arrivato ',
                            'es': 'La temporada terminó. Quedaste '},
    ' بـ': {'en': ' with ', 'it': ' con ', 'es': ' con '},
    ' نقطة': {'en': ' points', 'it': ' punti', 'es': ' puntos'},
    'الكأس خلص. ': {'en': 'The cup is over. ', 'it': 'La coppa è finita. ',
                     'es': 'La copa terminó. '},
    'كسبت الكأس!': {'en': 'You won the cup!', 'it': 'Hai vinto la coppa!', 'es': '¡Has ganado la copa!'},
    'خرجت من الكأس': {'en': 'You are out of the cup', 'it': 'Sei fuori dalla coppa',
                       'es': 'Estás fuera de la copa'},
    'خرجت من الكأس.': {'en': 'You are out of the cup.', 'it': 'Sei fuori dalla coppa.',
                        'es': 'Estás fuera de la copa.'},
    'العب دور ': {'en': 'Play round ', 'it': 'Gioca il turno ', 'es': 'Juega la ronda '},
    'استنى نتيجة الدور': {'en': 'Waiting for the other results',
                           'it': 'In attesa degli altri risultati',
                           'es': 'Esperando los otros resultados'},
    'الجدول فاضي': {'en': 'The table is empty', 'it': 'La classifica è vuota',
                     'es': 'La clasificación está vacía'},
    'مفيش مباريات': {'en': 'No fixtures', 'it': 'Nessuna partita', 'es': 'Sin partidos'},
    'موسم جديد من الأول.': {'en': 'Starting a new season.', 'it': 'Si ricomincia la stagione.',
                             'es': 'Empezando una temporada nueva.'},
    'كأس جديد من الأول.': {'en': 'Starting a new cup.', 'it': 'Si ricomincia la coppa.',
                            'es': 'Empezando una copa nueva.'},
    'الموسم خلص.': {'en': 'The season is over.', 'it': 'Stagione finita.', 'es': 'Temporada terminada.'},
    'الدور ': {'en': 'Round ', 'it': 'Turno ', 'es': 'Ronda '},
    'لسه مفيش': {'en': 'Nothing yet', 'it': 'Ancora niente', 'es': 'Nada todavía'},
    'بقيت في المركز ': {'en': 'You are now in position ', 'it': 'Sei ora al posto ',
                          'es': 'Ahora estás en el puesto '},
    ' نقطة بعد ': {'en': ' points after ', 'it': ' punti dopo ', 'es': ' puntos tras '},
    ' ماتشات.': {'en': ' matches.', 'it': ' partite.', 'es': ' partidos.'},
    'عدّيت للدور اللي بعده.': {'en': 'You are through to the next round.',
                                'it': 'Sei passato al turno successivo.',
                                'es': 'Pasas a la siguiente ronda.'},
    # --- ركلات الترجيح ---
    'شمال': {'en': 'left', 'it': 'sinistra', 'es': 'izquierda'},
    'النص': {'en': 'the middle', 'it': 'centro', 'es': 'el centro'},
    'يمين': {'en': 'right', 'it': 'destra', 'es': 'derecha'},
    'عالية': {'en': 'high', 'it': 'alta', 'es': 'alta'},
    'واطية': {'en': 'low', 'it': 'bassa', 'es': 'baja'},
    'تدريب ركلات الترجيح. خمس ركلات. شمال ويمين بيختاروا الاتجاه، فوق بتخليها عالية، وإكس بتصوّب.': {
        'en': 'Penalty practice. Five kicks. Left and right choose the direction, up makes it high, X shoots.',
        'it': 'Allenamento rigori. Cinque tiri. Sinistra e destra scelgono la direzione, su la alza, X tira.',
        'es': 'Práctica de penales. Cinco tiros. Izquierda y derecha eligen la dirección, arriba la eleva, X dispara.'},
    'ركلة %s من ٥. المرمى فاضي على %s. إكس للتصويب.': {
        'en': 'Kick %s of 5. The goal is open on %s. X to shoot.',
        'it': 'Tiro %s di 5. La porta è aperta a %s. X per tirare.',
        'es': 'Tiro %s de 5. La portería está libre a %s. X para disparar.'},
    'خلصت. جبت %s من ٥. إنتر ترجع للقايمة.': {
        'en': 'Done. You scored %s of 5. Enter returns to the menu.',
        'it': 'Finito. Hai segnato %s su 5. Invio torna al menu.',
        'es': 'Fin. Marcaste %s de 5. Intro vuelve al menú.'},
    'ركلة %s من ٥. الاتجاه %s، %s. إكس للتصويب.': {
        'en': 'Kick %s of 5. Direction %s, %s. X to shoot.',
        'it': 'Tiro %s di 5. Direzione %s, %s. X per tirare.',
        'es': 'Tiro %s de 5. Dirección %s, %s. X para disparar.'},
    'جووول! الحارس راح ': {'en': 'Goal! The keeper went ', 'it': 'Gol! Il portiere è andato ',
                            'es': '¡Gol! El portero fue '},
    'حارسهم صدّها. راح ': {'en': 'Their keeper saved it. He went ',
                            'it': 'Il loro portiere ha parato. È andato ',
                            'es': 'Su portero la paró. Fue '},
    'برة! راحت جنب القايم.': {'en': 'Wide! It went past the post.',
                               'it': 'Fuori! È finita a lato del palo.',
                               'es': '¡Fuera! Se fue junto al poste.'},
    'دلوقتي الشمال.': {'en': 'Now the left.', 'it': 'Ora la sinistra.', 'es': 'Ahora la izquierda.'},
    'دلوقتي اليمين.': {'en': 'Now the right.', 'it': 'Ora la destra.', 'es': 'Ahora la derecha.'},
    # --- رسائل ---
    'ده لسه مش متوصل في نسخة بايثون. جرّب ماتش ودية أو الإعدادات.': {
        'en': 'That is not connected in the Python build yet. Try a friendly match or the settings.',
        'it': 'Non è ancora attivo nella versione Python. Prova una partita amichevole o le impostazioni.',
        'es': 'Eso aún no está conectado en la versión de Python. Prueba un amistoso o los ajustes.'},
    'الوقوف ده مش محتاج تأكيد. أي كلام بيتكلم بيتقفل بكيو.': {
        'en': 'Stopping needs no confirmation. Any speech stops with Q.',
        'it': 'Fermare non richiede conferma. Qualsiasi voce si ferma con Q.',
        'es': 'Detener no necesita confirmación. Cualquier voz se detiene con Q.'},
    'فريق': {'en': 'Team', 'it': 'Squadra', 'es': 'Equipo'},
    'الخصم': {'en': 'the opponent', 'it': 'l\'avversario', 'es': 'el rival'},
    'الخصم': {'en': 'the opponent', 'it': 'l\'avversario', 'es': 'el rival'},
    'الخصم': {'en': 'the opponent', 'it': 'l\'avversario', 'es': 'el rival'},
    # --- التحديثات ---
    'بتدوّر على تحديثات...': {'en': 'Checking for updates...', 'it': 'Controllo aggiornamenti...',
                                'es': 'Buscando actualizaciones...'},
    'انت على آخر نسخة.': {'en': 'You are on the newest version.',
                            'it': 'Hai la versione più recente.', 'es': 'Tienes la última versión.'},
    'مفيش نت. جرّب تاني بعد شوية.': {'en': 'No connection. Try again in a bit.',
                                       'it': 'Nessuna connessione. Riprova tra poco.',
                                       'es': 'Sin conexión. Inténtalo de nuevo en un rato.'},
    'نزلت النسخة الجديدة. اللعبة هتقفل وتفتح لوحدها.': {
        'en': 'The new version is downloaded. The game will close and restart by itself.',
        'it': 'La nuova versione è scaricata. Il gioco si chiuderà e riaprirà da solo.',
        'es': 'La nueva versión está descargada. El juego se cerrará y reiniciará solo.'},
    'التنزيل فشل. اللعبة زي ما هي وشغالة.': {
        'en': 'The download failed. The game is untouched and still works.',
        'it': 'Download non riuscito. Il gioco è intatto e funziona.',
        'es': 'La descarga falló. El juego está intacto y funciona.'},
    'مفيش نسخة جديدة.': {'en': 'No new version.', 'it': 'Nessuna nuova versione.',
                           'es': 'No hay versión nueva.'},
    'بنزّل التحديث: ': {'en': 'Downloading the update: ', 'it': 'Scarico l\'aggiornamento: ',
                          'es': 'Descargando la actualización: '},
    ' في المية، ': {'en': ' percent, ', 'it': ' per cento, ', 'es': ' por ciento, '},
    ' ميجا.': {'en': ' megabytes.', 'it': ' megabyte.', 'es': ' megabytes.'},
    ' ميجا، فاضل حوالي ': {'en': ' megabytes, about ', 'it': ' megabyte, mancano circa ',
                            'es': ' megabytes, faltan unos '},
    ' دقيقة.': {'en': ' minutes left.', 'it': ' minuti.', 'es': ' minutos.'},
    'بنتأكد من الملف اللي نزل...': {'en': 'Checking the downloaded file...',
                                     'it': 'Controllo il file scaricato...',
                                     'es': 'Comprobando el archivo descargado...'},
    'بنفك الضغط ونجهّز النسخة الجديدة...': {'en': 'Unpacking and preparing the new version...',
                                            'it': 'Scompatto e preparo la nuova versione...',
                                            'es': 'Descomprimiendo y preparando la versión nueva...'},
    'مفيش نسخة جديدة.': {'en': 'No new version.', 'it': 'Nessuna nuova versione.',
                           'es': 'No hay versión nueva.'},
    'حدث اللعبة': {'en': 'Update the game', 'it': 'Aggiorna il gioco', 'es': 'Actualizar el juego'},
    'دوس سبيس تسمع النسبة.': {'en': 'Press Space to hear the progress.',
                               'it': 'Premi Spazio per sentire il progresso.',
                               'es': 'Pulsa Espacio para oír el progreso.'},
    'التحديث جاهز. إنتر يقفل اللعبة ويحدّثها.': {
        'en': 'The update is ready. Enter closes the game and installs it.',
        'it': 'L\'aggiornamento è pronto. Invio chiude il gioco e lo installa.',
        'es': 'La actualización está lista. Intro cierra el juego y la instala.'},
    'استنى شوية.': {'en': 'Please wait.', 'it': 'Attendi.', 'es': 'Espera.'},
}

# ترجمات الواجهة (قوايم وإعدادات ومساعدة) في ملف منفصل، بتتضاف على القاموس
# قبل ما تتبني قايمة النصوص المركّبة، عشان القطع دي تتترجم جوه أي جملة.
try:
    from lang_ui import UI as _UI
    S.update(_UI)
except Exception as _exc:      # لو الملف مش موجود، اللعبة تكمل بالقاموس الأساسي
    print('lang_ui fail: %r' % (_exc,))

# كلام المعلق وقارئ اللعب
try:
    from lang_comm import COMM as _COMM
    S.update(_COMM)
except Exception as _exc:
    print('lang_comm fail: %r' % (_exc,))

# نصوص مش في القاموس: بنسيبها زي ما هي بالعربي
_MISSING = []


for _club_ar, _club_tr in CLUB_NAMES.items():
    S.setdefault(_club_ar, _club_tr)


def _build_fragments():
    frags = {}
    for ar, trs in S.items():
        if not ar:
            continue
        frags[ar] = trs
    return frags


FRAGMENTS = _build_fragments()
# الأطول الأول عشان الجملة الكاملة تتاخد قبل أجزائها
FRAG_ORDER = sorted(FRAGMENTS.keys(), key=len, reverse=True)


def tr(text):
    """بيترجم نص عربي للغة الحالية. النص المركّب بيتترجم جزء جزء."""
    if not text or _current == 'ar':
        return text
    text = str(text)
    trs = FRAGMENTS.get(text)
    if trs:
        return trs.get(_current, trs.get('en', text))
    out = text
    for frag in FRAG_ORDER:
        if frag in out:
            rep = FRAGMENTS[frag].get(_current) or FRAGMENTS[frag].get('en')
            if rep:
                out = out.replace(frag, rep)
    # لو لسه فيه حروف عربية، معناها نص مش مترجم: بنسجله ونرجّعه زي ما هو
    if re.search(r'[\u0600-\u06FF]', out):
        _MISSING.append(text)
    return out


def missing():
    """النصوص اللي عدّت من غير ترجمة (للتشخيص)."""
    return list(dict.fromkeys(_MISSING))


def sep():
    """الفاصل بين اسم الفريق والدوري في القوايم، بلغة الواجهة."""
    return '، ' if _current == 'ar' else ', '


def register_names(ar_name, names):
    """أسماء فريق منشورة بأربع لغات (ويكيبيديا/ويكي‑داتا) بتتضاف لخريطة الأسماء.

    الاسم المكتوب بإيد في القاموس بيفضل هو الأول، والجديد بيكمّل الناقص بس.
    """
    if not ar_name or not isinstance(names, dict):
        return
    cur = CLUB_NAMES.setdefault(ar_name, {})
    for code in ('en', 'it', 'es'):
        val = (names.get(code) or '').strip()
        if val and not cur.get(code):
            cur[code] = val


def player_name(player):
    """اسم اللاعب بلغة الواجهة: العربي لو موجود، وإلا الاسم المنشور زي ما هو."""
    if isinstance(player, dict):
        if _current == 'ar':
            return player.get('name_ar') or player.get('name') or ''
        return player.get('name_en') or player.get('name') or ''
    return player or ''


def club(name):
    """اسم النادي/الدوري باللغة الحالية."""
    if _current == 'ar':
        return name
    trs = CLUB_NAMES.get(name)
    if not trs:
        return name
    return trs.get(_current) or trs.get('en') or name
