# Задание Ы7: враги заново по рецепту, один файл на врага

Исполнитель: deepseek-flash. Заказчик: Claude. Ты видишь только текст, картинки смотрит заказчик, поэтому всё, что можно проверить числами, проверяй числами.

## Цель
Для каждого врага из твоего списка (id даны в запуске) нарисовать ПОЛНОСТЬЮ НОВЫЙ спрайт по образцу `tools/paint/recipe_enemies.py` (cockroach, microbe, spitter там нарисованы по рецепту, но блёкло: ты рисуешь свою, более яркую и детальную версию). Результат на врага: файл `tools/paint/recipe_enemy_<id>.py` с константами `OLD_W, OLD_H, FOOT` и функцией `frames(K)`.

## Правила (обязательны)
- Создавать только `tools/paint/recipe_enemy_<id>.py` для своих врагов и `tools/_preview/y7/*`. `recipe_enemies.py`, `layers.py`, `build_*.py`, манифест НЕ трогать. Не коммитить, не делать `git add`, `stash`, `rebase`, не создавать ветки.
- Нет комментариев и приведения типов. Python: `tools/_venv/py/bin/python -I` (PIL, numpy). Без мата. Тон: злобный и мерзкий (слизь, гной, плесень, ржавчина, кишки, глаза разного размера), без оскорблений игрока.
- Детерминированность: только `random.Random(<число>)`.

## Образец (прочитай целиком `tools/paint/recipe_enemies.py`, 330 строк, и `tools/paint/layers.py`)
- Враг рисуется ОДИН раз функцией `_имя(k, legs=0, mouth=0, squint=False)` на холсте `KCanvas(OLD_W, OLD_H, k)`; все координаты пишутся в «старых» единицах (холст OLD_W x OLD_H, K=4/3 даёт 4/3 пикселя на единицу). Маски: `m = c.mask()`, `c.rect/c.poly/c.line/c.blob(m, cx, cy, rx, ry, seed, jitter, n)`.
- `parts = [(маска, ramp3(светлый, средний, тёмный)), ...]` - части с тремя тонами (свет сверху-слева); `body = union(...)` - весь силуэт; `items = [(маска, цвет)]` - детали цветом; `eyes = [(cx, cy, r, pupil, pdx, pdy), ...]` - глаза разного размера (минимум два глаза разных радиусов или один огромный и один маленький; бельмо, прожилки добавляет `layers.eyes`).
- `img = render(c, body, parts, RIM_ENEMY, eyes, items, random.Random(seed), базовый_цвет)` собирает слои (объём, контражур розово-фиолетовый `RIM_ENEMY`, материал, гниль, аксессуары, глаза, обводка). После `render` поверх рисуются личные детали маленькими функциями (швы, пятна, потёки, ржавчина, мухи, зубы).
- Анимация делается преобразованием одной позы: из `recipe_enemies.py` ИМПОРТИРУЙ готовое (`from recipe_enemies import _xform, _walk, _attack, _hurt, _death, _puddle`), не копируй. `_walk(draw, 8, k, kind)` с `kind` `"hop"` (прыжками) или любым другим (покачивание); `_attack(draw, 6, k)`; `_hurt(draw, 3, k)`; `_death(draw, 8, k, OLD_W, OLD_H, цвет_лужи, тёмный_цвет_лужи, радиус)`. Эти функции вызывают `draw(k, legs=..., mouth=..., squint=...)`, поэтому твоя функция рисования ОБЯЗАНА принимать именно эти три параметра по умолчанию 0/0/False.
- `frames(K)` возвращает `[("walk", 8 кадров), ("attack", 6), ("hurt", 3), ("death", 8)]`.
- Летающие (chaser, wifi_ghost): вместо `_walk` напиши свой цикл из 8 кадров: `_xform(draw(k, legs=i % 2), 1.0, 1.0, 0, 0, round(math.sin(math.tau * i / 8) * 3))` (качание вверх-вниз), остальные ряды как у всех.

## Порядок работы для каждого врага
1. Скопируй структуру блока `_cockroach` + `cockroach_rows` + `frames` из образца в `recipe_enemy_<id>.py`, но с `OLD_W, OLD_H, FOOT` из карточки (холст рисуется `KCanvas(OLD_W, OLD_H, k)`; низ фигуры, где касается земли, на линии `y = FOOT`).
2. Нарисуй фигуру по описанию из карточки: крупные формы, 3 тона на материал, не больше 10 базовых цветов. ЦВЕТА ЯРКИЕ И НАСЫЩЕННЫЕ, кислотные пятна (жёлтые, оранжевые, салатовые, малиновые) разрешены и приветствуются: враг должен читаться в толпе как цветное пятно. Контражур (`RIM_ENEMY`) оставь.
3. Фигура должна занимать как минимум 70% ширины и высоты холста (но не выходить за него): ориентир ширина фигуры 0.7-0.95 x OLD_W.
4. Обязательные детали из карточки нарисуй все (отдельными функциями после `render`). Минимум 2 пятна гнили или слизи, глаза разного размера, рот с зубами или щелью (рот открывается по параметру `mouth`: высота щели `mouth`, у зубастых нарисуй зубы при `mouth > 0`).
5. Моргание/прищур (`squint=True`) закрывает веки глаз, как у образца.

## Самопроверка (обязательно, числами; подставь ID)
`tools/_venv/py/bin/python -I -c "import sys; sys.path.insert(0,'tools/paint'); import recipe_enemy_ID as r; rows=r.frames(4/3); print([(n,len(f)) for n,f in rows], rows[0][1][0].size, r.OLD_W, r.OLD_H, r.FOOT); a=[x.getchannel('A').getbbox() for _,f in rows for x in f]; print(min(b[0] for b in a), min(b[1] for b in a), max(b[2] for b in a), max(b[3] for b in a))"`
Ожидается: `[('walk', 8), ('attack', 6), ('hurt', 3), ('death', 8)]`, размер кадра `(round(OLD_W*4/3), round(OLD_H*4/3))`, рамка фигуры внутри холста (отступ от краёв не меньше 1 px, кроме кадров смерти). Сохрани контактный лист `tools/_preview/y7/ID_contact.png`: 4 ряда (walk, attack, hurt, death) по числу кадров в строке, масштаб x3 NEAREST, фон тёмный (30,28,34). Ошибки исправь.

## Критерии приёмки
Для каждого врага: файл создан, `frames(4/3)` работает, самопроверка пройдена, нет комментариев, нет `random.random`, силуэт отличается от остальных врагов, фигура яркая и заполняет холст.

## Отчёт (до 8 строк)
По каждому врагу: файл, вывод самопроверки (две строки), что нарисовано из «Обязательных деталей», что не получилось.

# Карточки врагов

## squid_gopnik
- Описание: A gopnik squid thug standing with hands in pockets: bloated crimson squid head with a beard of writhing tentacles and a gaping maw of crooked teeth, a red flat cap, a cigarette butt, a black tracksuit with three stripes. He spits sunflower seed husks, brass knuckles on a tentacle, slime and blood dripping. Menacing and stupid. Front view.
- Холст: `OLD_W = 44`, `OLD_H = 56`, `FOOT = 49` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## microbe
- Описание: A giant slimy microbe that grew in an old fridge: a translucent sickly green blob with dozens of tiny eyes of different sizes, a drooling toothless mouth, hairy cilia, bubbles and mold spots inside, a piece of rotten sausage and a fridge magnet stuck in its body. Slow and dumb. Front view.
- Холст: `OLD_W = 44`, `OLD_H = 44`, `FOOT = 37` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## npc_bot
- Описание: A soulless NPC bot: a stiff grey mannequin office worker with a blank smooth face that has only a pasted paper smile, a wind-up key in its back, a yellow exclamation mark floating above its head, cheap suit, arms stretched forward like a sleepwalker, cracks in its plastic skin leaking black oil. Front view.
- Холст: `OLD_W = 40`, `OLD_H = 60`, `FOOT = 54` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## cockroach
- Описание: A small fast disgusting cockroach standing on its hind legs: glossy brown shell, long twitching antennae, a tiny human face with a mustache, six hairy legs, it carries a bread crumb, crushed wing oozing yellow goo. Front view.
- Холст: `OLD_W = 44`, `OLD_H = 32`, `FOOT = 28` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## wifi_ghost
- Описание: The ghost of bad wifi signal: a translucent pale blue floating ghost whose body is an old router with two bent antennas, loading spinner circles for eyes, a screaming mouth, a torn ethernet cable for a tail, weak signal bars glowing on its forehead, glitch pixels around it. Floating, front view.
- Холст: `OLD_W = 48`, `OLD_H = 52`, `FOOT = 46` (низ фигуры на линии y=FOOT); ЛЕТАЕТ: вместо `_walk` свой цикл качания вверх-вниз (см. общую часть)
- Ряды: walk 8, attack 6, hurt 3, death 8

## chaser
- Описание: A fat dung fly in flight: bloated hairy black body, huge red faceted eyes, a human mouth with yellow teeth and a long licking tongue, dirty transparent wings, legs smeared with brown dung, a stinger dripping. Flying, front view.
- Холст: `OLD_W = 48`, `OLD_H = 44`, `FOOT = 32` (низ фигуры на линии y=FOOT); ЛЕТАЕТ: вместо `_walk` свой цикл качания вверх-вниз (см. общую часть)
- Ряды: walk 8, attack 6, hurt 3, death 8

## charger
- Описание: A killer shopping cart monster: a rusty supermarket trolley whose metal basket is a giant jaw with crooked bloody teeth, a long tongue of rotten sausages, two crazed eyeballs on the handle bar, wobbly wheels leaving blood tracks, the basket is full of rotting groceries, a severed hand and a dead pigeon. It leans forward ready to ram. Three-quarter front view.
- Холст: `OLD_W = 60`, `OLD_H = 48`, `FOOT = 36` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## spitter
- Описание: An acid spitter: a cowardly bloated toad-like creature with warty skin covered in sores, enormous swollen cheeks full of glowing acid-green bile, a puckered mouth ready to spit, small scared eyes, skinny trembling legs, bile dripping from its chin and burning holes in its belly. Front view.
- Холст: `OLD_W = 48`, `OLD_H = 44`, `FOOT = 32` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## bruiser
- Описание: A loader thug: a huge fat mover in dirty blue overalls with an enormous belly, tiny bald head sunk into the shoulders, small angry eyes, massive hairy arms carrying a crate of kefir on his shoulder, a cigarette, a hernia bulging from his side, sweat stains. Front view.
- Холст: `OLD_W = 52`, `OLD_H = 60`, `FOOT = 50` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## looter
- Описание: A thief rat: a fat cunning grey rat standing upright, a black robber mask over its eyes, a big patched sack full of coins and stolen things over its shoulder, long greasy tail, yellow teeth in a sly grin, gold coins falling out of the sack. Front view.
- Холст: `OLD_W = 48`, `OLD_H = 52`, `FOOT = 40` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## healer
- Описание: A suck-up medic: a creepy thin paramedic in a dirty white coat with a red cross, a medical mask soaked with blood, a huge syringe full of green liquid, leeches hanging from his arms, a bag of pills, a fawning servile smile seen through the mask, bandages trailing behind. Front view.
- Холст: `OLD_W = 48`, `OLD_H = 60`, `FOOT = 46` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## egg
- Описание: A larva egg: a big pulsating slimy translucent egg with veins, a dark creature with one eye visible curled inside pressing a clawed hand against the shell, cracks leaking green slime, it sits in a nest of garbage and hair. Front view.
- Холст: `OLD_W = 44`, `OLD_H = 52`, `FOOT = 46` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## mamka
- Описание: Mamka, a breeding mother monster: an enormous fat woman-creature in a stained nightgown with curlers in her hair, a gigantic swollen belly with small hands and faces pushing out from inside, several larva babies crawling on her and hanging from her, a rolling pin in her hand, tired furious face. Front view.
- Холст: `OLD_W = 60`, `OLD_H = 64`, `FOOT = 52` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## glutton
- Описание: A glutton: a monstrously fat creature that is mostly a giant mouth, sitting in a broken armchair, a tongue hanging to the floor, chewing a leg of another monster, grease and green vomit on its many chins, bones and wrappers around it, tiny greedy eyes, the belly is splitting at the seams. Front view.
- Холст: `OLD_W = 60`, `OLD_H = 56`, `FOOT = 46` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## blinker
- Описание: A glitchy hobo who drank a teleport potion: a ragged homeless man whose body is half broken into purple glitch pixels and static, his head displaced sideways from his neck, a purple swirling hole in his belly, an empty vial in his hand, surprised stupid face, torn coat. Front view.
- Холст: `OLD_W = 44`, `OLD_H = 60`, `FOOT = 46` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## shield_bearer
- Описание: A gopnik with a dumpster lid: a squat thug in a tracksuit and flat cap hiding behind a big round rusty garbage can lid used as a shield, covered with dents and blood, only his mean eyes and cap are visible above it, he chews sunflower seeds, a crowbar in the other hand. Front view.
- Холст: `OLD_W = 52`, `OLD_H = 60`, `FOOT = 46` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## mirror
- Описание: A mutant vanity mirror: grandma's old wooden three-panel dressing table mirror that has grown fleshy tentacles instead of legs, the cracked glass shows a distorted screaming face, shards of glass float around it, lace doily and perfume bottles on its shelf, blood runs from the cracks. Front view.
- Холст: `OLD_W = 52`, `OLD_H = 64`, `FOOT = 51` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## thief
- Описание: A pickpocket: a small sneaky hunched man in a flat cap pulled over his eyes and a long coat, extremely long thin fingers, a sack full of brown turd-shaped coins on his back, tiptoeing, a sly toothy grin, wallets and watches hanging inside his open coat. Front view.
- Холст: `OLD_W = 44`, `OLD_H = 52`, `FOOT = 40` (низ фигуры на линии y=FOOT)
- Ряды: walk 8, attack 6, hurt 3, death 8

## trash_bin
- Описание: An ordinary small round metal trash can, a plain lifeless object with no face, no legs and no eyes: dented rusty zinc bin with a crooked lid half open, stuffed with garbage bags, a fish skeleton, a boot and empty bottles, brown sludge dripping down its side, flies above, a gold coin glinting inside. Three-quarter top-down view.
- Холст: `OLD_W = 44`, `OLD_H = 56`, `FOOT = 44` (низ фигуры на линии y=FOOT)
- ОСОБЕННОСТЬ: это неодушевлённый предмет, глаз и рта нет (для него требование про глаза и рот не действует): список `eyes` пустой `[]`, параметры `mouth` и `squint` принимай, но игнорируй; walk это лёгкое покачивание корпуса (через `_walk` с обычным kind), attack это рывок вперёд, смерть это лужа. Яркость даёт содержимое: мусорные пакеты, рыбий скелет, сапог, бутылки, монета (жёлтая), ржавчина (рыже-коричневая), потёки.
- Ряды: walk 8, attack 6, hurt 3, death 8
