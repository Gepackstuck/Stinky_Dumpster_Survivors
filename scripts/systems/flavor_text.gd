class_name FlavorText
extends RefCounted
## Случайные подписи для экранов. Каждый раз - другая фраза. Переводы - ui.csv (ключ = русский текст).

const DEATH_LINES: Array[String] = [
	"Сигнал потерян. Экран гаснет",
	"Плёнка зажёвана. Дальше только шорох",
	"Конец ленты. Тебя на ней больше нет",
	"Последним ты почувствовал чей-то зуб",
	"Помойка сыта. Кадр замер и поплыл",
	"От тебя остались ушанка и запах",
	"Ты упал лицом в лужу чего-то тёплого. Лучше не знать, чего",
	"Кальмар в кепке дожил до конца записи. Ты нет",
	"Запись оборвалась на самом мокром месте",
	"Мухи ползают по твоему лицу, и ты не смахиваешь",
	"Из тебя выйдет хорошее удобрение",
	"Мамка звонила, а ты не взял. Теперь она придёт сама",
	"Кассету вынут и бросят обратно в коробку",
	"Поскользнулся на блевотине, ударился о бутылку",
	"Лента лезет из щели. Помехи, помехи, тишина",
]
const WIN_LINES: Array[String] = [
	"Конец ленты. Ты дошёл до конца записи",
	"Перемотка. Щелчок. Стоп",
	"Выбрался с помойки. Всё, что к тебе прилипло, поехало с тобой",
	"Победа. Запах остался, но кассета цела",
	"Экран мигнул и показал титры. На помойке тихо",
	"Выжил. Помойка запомнит тебя и ещё долго будет искать",
]
const WAVE_LINES: Array[String] = [
	"Они идут. Экран уже дрожит",
	"Новая волна. Старая ещё не высохла на стенах",
	"Слышишь хлюпанье? Это не лужа",
	"Помойка хочет поздороваться. Всем телом",
	"Бегут, шлёпают, воняют",
	"Налетели мухи, приползли тараканы, пришло всё остальное",
	"Зажми нос, не закрывай глаза, открывай огонь",
	"Опять эти рожи. Они чем-то довольны. Плохой знак",
]
const BOSS_LINES: Array[String] = [
	"Земля трясётся. Это не землетрясение, это он идёт",
	"Бежать некуда. Лента идёт только вперёд",
	"Оно большое, мокрое и очень голодное",
	"Картинка дрожит. Ему это нравится",
]
const INTRO_LINES: Array[String] = [
	"Добро пожаловать на помойку. Не трогай ничего. Она всё равно трогает тебя",
	"Тут пахнет перегаром, смертью и чем-то ещё. Не нюхай",
	"Запись идёт. Это чья-то жизнь, и она не для слабонервных",
	"Сегодня в меню ты. Гарнир из мух",
	"Если по экрану пошли полосы, значит, они уже близко",
	"Если что-то тёплое капает сверху, не поднимай голову",
	"Не стой на месте. Стоящих здесь съедают первыми",
	"Оружие стреляет само. От тебя нужны только ноги",
]
const ELITE_LINES: Array[String] = [
	"Это жирный, злой и недавно блевал. Берегись",
	"Он съел троих таких, как ты, и закусил обувью",
	"У него повышенное здоровье и пониженная гигиена",
	"Элита. Даже его вши имеют ранг",
]
const HORDE_LINES: Array[String] = [
	"Орда! Все пришли. Даже те, кого не звали",
	"Их слишком много, и все хотят тебя обнять",
	"Земля кипит от тел. Некоторые ещё и поют",
]
const STREAK_BREAK_LINES: Array[String] = [
	"Задели! Теперь ты пахнешь кровью. И не только",
	"Серия оборвана. Лента порвалась",
]
const STREAK_UP_LINES: Array[String] = [
	"Цел. Пока. Но вонять не перестал",
	"Ловко. Помехи не успевают за тобой",
]

## Серии убийств: только на круглых вехах, чтобы экран не тонул в надписях.
const KILL_CHAIN_KEYS: Dictionary = {10: "KILL_CHAIN_10", 25: "KILL_CHAIN_25", 50: "KILL_CHAIN_50", 100: "KILL_CHAIN_100"}

const BOSS_TAGLINES: Dictionary = {
	&"boss_zakhar": "Морковь в руке, пинок в ноге, ярость в голове",
	&"boss_minion": "Кидается ключами и оставляет лужи. Не спрашивай чем",
	&"boss_mega_hamster": "Лопнет - и станет только хуже",
	&"boss_rat_queen": "Крысиная королева. Подданные уже бегут к тебе",
	&"boss_blue_whale": "Рыдает, плюхается и топит. Плакать ему можно, тебе нет",
	&"boss_roach_king": "Качался на объедках. Бегает быстрее, чем ты думаешь",
	&"boss_trash_golem": "Собран из мешков, которые никто не вынес",
	&"boss_pigeon_papa": "Отец всех голубей. И всего помёта на твоей куртке",
	&"boss_mother_in_law": "Пришла в гости. Навсегда. И всё ей не так",
	&"boss_uk": "Деньги взяла, трубы не починила. Теперь пришла за тобой",
}

const HIT_WORDS: Array[String] = ["ПУК!", "ПРДЖ!", "БРЫЗГ!", "ФРРР!", "ХЛЮП!", "БЛИН!"]

const CLEAN_LINES: Array[String] = [
	"НИ ЦАРАПИНЫ. ЛЕНТА ЧИСТАЯ",
	"ВОЛНА БЕЗ ПОМЕХ. ТАК БЫВАЕТ РЕДКО",
	"ПОМОЙКА В ШОКЕ. ПЕРЕЖИВЁТ",
	"НИ ОДНОЙ ДЫРЫ. ПОКА",
	"ЧИСТО ПРОШЁЛ. ДАЛЬШЕ ГРЯЗНЕЕ",
]

const COMMENTS: Dictionary = {
	&"low_hp": ["ДЕРЖИСЬ. ЕЩЁ НЕМНОГО", "ЭКРАН КРАСНЕЕТ. ЭТО НЕ ПОМЕХИ", "ОДНА НОГА В МОГИЛЕ, ВТОРАЯ В ГОВНЕ", "ПЛЁНКА ТРЕЩИТ. ДЕРЖИСЬ"],
	&"boss": ["ОГО, ВОТ ЭТО ТУША. БЕГИ", "ТЫ ЭТО ЖДАЛ? Я НЕТ", "СЕЙЧАС БУДЕТ БОЛЬНО", "Я БЫ ЛИВНУЛ. НО МНЕ НЕКУДА"],
	&"streak": ["НЕ ЗАДЕЛИ? ВРАГИ СЛЕПЫЕ", "СКОЛЬЗКИЙ, КАК ОБМЫЛОК", "КРАСИВО БЕГАЕШЬ. ЛЕНТА НЕ ДЁРГАЕТСЯ"],
	&"streak_break": ["А ВОТ И ЦАРАПИНА", "КОНЧИЛОСЬ ВЕЗЕНИЕ", "Я ЖЕ ГОВОРИЛ"],
	&"pile": ["ВЛЯПАЛСЯ! ЩАС БУДЕТ ВЕСЕЛО", "НОГУ НЕ ОТМОЕШЬ. ЗАТО РУЛЕТКА", "ВОТ ЭТО Я ПОНИМАЮ - АЗАРТ"],
	&"ult": ["ВОТ ЭТО ДА!", "РАЗНЁС, КАК МУСОРОВОЗ", "А ТАК МОЖНО БЫЛО?"],
	&"parry": ["ОТБИЛ. ЧИСТО", "ОГО, РЕФЛЕКСЫ", "ПЛЕВОК ВЕРНУЛСЯ ХОЗЯИНУ"],
	&"survived": ["ОГО, ВЫЖИЛ. НЕ ПРИВЫКАЙ", "НА ЧЕСТНОМ СЛОВЕ И СОПЛЯХ", "ЕЩЁ ЖИВ? НУ ТЫ ДАЁШЬ"],
}


static func kill_chain_text(count: int) -> String:
	var key: String = String(KILL_CHAIN_KEYS.get(count, ""))
	return TranslationServer.translate(key) if key != "" else ""


static func _pool(lines: Array[String]) -> String:
	return TranslationServer.translate(lines[randi() % lines.size()])


static func random_intro() -> String:
	return _pool(INTRO_LINES)


static func random_elite() -> String:
	return _pool(ELITE_LINES)


static func random_horde() -> String:
	return _pool(HORDE_LINES)


static func boss_tagline(boss_id: StringName) -> String:
	if BOSS_TAGLINES.has(boss_id):
		return TranslationServer.translate(String(BOSS_TAGLINES[boss_id]))
	return random_boss()


static func random_wave() -> String:
	return _pool(WAVE_LINES)


static func random_boss() -> String:
	return _pool(BOSS_LINES)


static func random_clean() -> String:
	return _pool(CLEAN_LINES)


static func comment_line(reason: StringName) -> String:
	var lines: Array = COMMENTS.get(reason, [])
	if lines.is_empty():
		return ""
	return TranslationServer.translate(String(lines[randi() % lines.size()]))


static func random_streak_break() -> String:
	return _pool(STREAK_BREAK_LINES)


static func random_streak_up() -> String:
	return _pool(STREAK_UP_LINES)


static func random_hit_word() -> String:
	return HIT_WORDS[randi() % HIT_WORDS.size()]


static func random_death() -> String:
	return _pool(DEATH_LINES)


static func random_win() -> String:
	return _pool(WIN_LINES)
