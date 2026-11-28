# Задание Ы6: герои заново по рецепту, один файл на героя

Исполнитель: deepseek-flash. Заказчик: Claude. Ты видишь только текст, картинки смотрит заказчик, поэтому всё, что можно проверить числами, проверяй числами.

## Цель
Для каждого героя из твоего списка (имена даны в запуске) нарисовать ПОЛНОСТЬЮ НОВЫЙ спрайт по образцу эталона Васи. Старые дизайны (`tools/paint/heroes.py`) слишком простые, их не копировать, они даны только для ориентира по цветам и предметам. Результат каждого героя: файл `tools/paint/recipe_hero_<id>.py` с функцией `frames(K)`, как у `tools/paint/recipe_hero.py`.

## Правила (обязательны)
- Создавать только файлы `tools/paint/recipe_hero_<id>.py` для своих героев и `tools/_preview/y6/*`. `recipe_hero.py`, `layers.py`, `build_*.py`, `heroes*.py`, манифест НЕ трогать. Не коммитить, не делать `git add`, `stash`, `rebase`, не создавать ветки.
- В коде нет комментариев и нет приведения типов. Python: `tools/_venv/py/bin/python -I` (PIL, numpy). Без мата. Тон: злобный и мерзкий (кишки, слизь, гной, грязь, плесень), без оскорблений игрока. Герои босые (ботинки надевает игра).
- Всё детерминировано: только `random.Random(<число>)`, никакого `random.random()`.

## Образец
Прочитай целиком `tools/paint/recipe_hero.py` (260 строк) и `tools/paint/layers.py` (174 строки). Что там важно:
- Холст `KCanvas(HW, HH, K)`, HW,HH = 48,56. Все координаты пишутся в «прежних» единицах (48x56) и сами умножаются на K (4/3 даёт 64x75 пикселей). `OX, OY = 7, 11` - смещение фигуры в холсте. Ступни стоят на `OY + 40` (константа `FOOT = 51`), макушка около `OY + 6`.
- Маски: `m = c.mask()`, затем `c.rect(m, x0, y0, x1, y1)`, `c.poly(m, [(x,y),...])`, `c.line(m, [(x,y),(x,y)], ширина)`, `c.blob(m, cx, cy, rx, ry, seed, jitter, n)`.
- Список `parts = [(маска, ramp3(светлый, средний, тёмный)), ...]` - части тела с тремя тонами; свет сверху-слева, тень дизерингом делает `layers.volume` внутри `render`.
- `body = union(...)` - силуэт целиком (все маски, включая предметы). `items = [(маска, цвет)]` - мелкие аксессуары цветом. `eyes = [(cx, cy, r, pupil, pdx, pdy), ...]` - глаза (разного размера).
- `img = render(c, body, parts, RIM, eyes, items, random.Random(seed), базовый_цвет)` собирает слои: объём, контражур (зелёный `RIM = (80, 255, 60)`, одинаковый у всех героев), материал, гниль, аксессуары, глаза, чёрная обводка.
- После `render` поверх img рисуются личные детали отдельными функциями (как `_patches`, `_hat_knit`, `_beard_clumps`, `_torn_hem`, `_belmo`, `_fly` у Васи): заплатки, швы, потёки, раны, мухи, пятна.
- Три вида: `_front`, `_back`, `_side` (бок влево). Позы (ходьба и покой по 8 кадров) уже посчитаны в `_frame` (строки 222-252 эталона). Функцию `_frame` и `frames(K)` оставь БЕЗ ИЗМЕНЕНИЙ (копируй как есть).

## Порядок работы для каждого героя
1. Скопируй `recipe_hero.py` в `recipe_hero_<id>.py`. Дальше правь копию.
2. Замени палитру (`ramp3(светлый, средний, тёмный)` на каждый материал: одежда, кожа или шерсть, волосы, головной убор, штаны, предмет в руке, предмет на спине). Не больше 10 разных базовых цветов на героя. Цвета бери из карточки, насыщенные и грязные, кислотные акценты разрешены.
3. Перепиши `_front`, `_back`, `_side`: форма тела, голова, головной убор, одежда, руки, предмет в руке, предмет на спине по карточке. Размеры: ширина торса 20-30 единиц, высота от макушки до ступней около 40, голова 12-16 в диаметре (как у Васи). Силуэт должен читаться одним чёрным пятном и отличаться от других героев (головной убор, форма головы, предмет).
4. В карточке героя список «Обязательные детали»: каждая должна быть нарисована на виде спереди, а где логично (рюкзак, предмет на спине, хвост, шляпа) ещё и сбоку или сзади. Это личные функции вроде `_hat_knit`: маски нужного цвета, положение считай от `OX, OY`, `hx` (сдвиг головы), `bob` (покачивание).
5. Глаза: два разного размера (радиусы 2 и 3, как у Васи), с зрачком, у одного бельмо или кровяные прожилки; у героев-животных по описанию. Моргание закрывает веки, как у Васи.
6. Гниль и грязь: минимум 2 пятна (кровь, слизь, гной, плесень) на видимых местах; мухи, потёки, мусор по карточке.
7. Рот: чёрная щель, высота зависит от `mouth` (как у Васи).

## Самопроверка (обязательно, числами)
Выполни и приведи вывод (подставь id):
`tools/_venv/py/bin/python -I -c "import sys; sys.path.insert(0,'tools/paint'); import recipe_hero_ID as r; rows=r.frames(4/3); print(len(rows), [len(f) for _,f in rows], rows[0][1][0].size); a=[x.getchannel('A').getbbox() for _,f in rows for x in f]; print(min(b[0] for b in a), min(b[1] for b in a), max(b[2] for b in a), max(b[3] for b in a))"`
Ожидается: 6 рядов, в каждом по 8 кадров, размер кадра (64, 75), рамка фигуры внутри холста (min x >= 2, min y >= 2, max x <= 62, max y <= 73), кадры не пустые. Сохрани контактный лист: все 48 кадров сеткой 8 колонок x 6 рядов в `tools/_preview/y6/ID_contact.png` (PIL, масштаб x2, NEAREST). Ошибки исправь.

## Критерии приёмки
- Для каждого героя: файл создан, `frames(4/3)` работает без ошибок, проверка выше пройдена, нет комментариев, нет `random.random`, импорты только стандартная библиотека, PIL, numpy, `layers`, `gen_art`.
- Силуэты разных героев не совпадают: у каждого свой головной убор или форма головы.

## Отчёт (до 8 строк)
По каждому герою: файл, вывод самопроверки (две строки), что из «Обязательных деталей» нарисовано и что не получилось.

# Карточки героев

## clerk
- Описание: An office plankton clerk, a pale exhausted office zombie: white shirt with sweat stains, red tie strangling his neck like a noose, name badge, thick cracked glasses with one eyeball popped out and hanging on a nerve, mouth stapled shut and leaking blood, dark bags under eyes. He clutches a coffee mug full of maggots, a stapler is stuck in his skull.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(232, 232, 232); coat_d=(150, 150, 158); pants=(92, 92, 102); tie=(255, 0, 51); hat=None; hair=(60, 40, 30); glasses=True; back=None; hand=mug
- Обязательные детали (из досье, статика на теле): кровь капает изо рта, выпавший глаз качается на нерве, мухи над кружкой
- Жест в покое (для настроения, не обязателен): отхлёбывает из кружки с опарышами, поправляет степлер в черепе

## janitor
- Описание: Yard janitor Palych, an old street sweeper: peaked cap, huge grey walrus mustache with garbage tangled in it, orange safety vest with reflective stripes, rubber boots. He holds a broom made of a human spine and hair, one eye is replaced by a bottle cap, rotten teeth, a rat peeks out of his vest pocket, brown sludge on his boots.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(255, 122, 0); coat_d=(150, 60, 0); pants=(92, 92, 102); hat=cap; hat_c=(150, 150, 158); stache=(150, 150, 158); back=broom; hand=None
- Обязательные детали (из досье, статика на теле): мышь выглядывает из кармана жилета, коричневая жижа капает с сапог, мусор в усах
- Жест в покое (для настроения, не обязателен): почёсывает усы, из них сыплется мусор

## uncle_vitya
- Описание: Uncle Vitya, a bloated alcoholic in a dirty white sleeveless undershirt stretched over a giant hairy beer belly, rosy purple nose, grey stubble, a vodka bottle sticking out of his tracksuit pants pocket. He sways drunk, his liver hangs out of a hole in his side and he holds it like a handbag, green vomit on his chest, slippers on bare feet, a cigarette behind his ear.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(232, 232, 232); coat_d=(150, 150, 158); pants=(30, 30, 255); belly=True; hat=None; hair=(150, 150, 158); nose=True; stache=(70, 38, 16); hand=bottle
- Обязательные детали (из досье, статика на теле): печень покачивается в дыре в боку, блевотина на майке, сигарета за ухом тлеет
- Жест в покое (для настроения, не обязателен): отпивает из бутылки из кармана, рыгает

## blogger
- Описание: A zombie blogger: rotten green zombie with bright pink hair, dark circles under the eyes, gold chain, ring light halo stuck on his head. One hand holds a glowing cracked smartphone on a selfie stick, his lower jaw hangs on one tendon, a worm crawls out of his eye socket making a duck face, torn hoodie, exposed ribs with a like-button heart inside.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(165, 40, 225); coat_d=(86, 24, 150); pants=(92, 92, 102); hat=halo; hair=(255, 16, 240); skin=(150, 210, 140); hand=phone
- Обязательные детали (из досье, статика на теле): кольцо света на голове мигает, экран телефона светится, червяк ползёт из глазницы, нижняя челюсть болтается
- Жест в покое (для настроения, не обязателен): снимает себя на телефон, утиные губы, высовывает язык

## granny
- Описание: Granny from the bench, an evil old woman in a polka dot headscarf, thick glasses, a shark-toothed grin too wide for her face, a flowery house robe, a crooked cane, a string bag full of sunflower seeds and human eyeballs. Seed husks stuck in her bloody teeth, varicose legs in felt slippers, a third tiny hand grows from her hump.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(255, 16, 240); coat_d=(170, 10, 160); pants=(170, 10, 160); hat=babushka; hat_c=(247, 255, 0); glasses=True; hand=cane; back=hump
- Обязательные детали (из досье, статика на теле): шелуха в окровавленных зубах, глаза в авоське моргают, третья рука на горбу шевелится
- Жест в покое (для настроения, не обязателен): щёлкает семечки, сплёвывает шелуху, глаз из авоськи косится

## courier
- Описание: A delivery courier in a green jacket and cap with a giant yellow thermal box on his back. The box is rotting: tentacles, flies and brown sludge leak out of it, the long-cold order has come alive and looks out with one eye. His face is gaunt with sunken cheeks, bicycle chain wrapped around his arm, torn sneakers, a pizza slice with teeth stuck to his shoulder.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(57, 255, 20); coat_d=(22, 120, 30); pants=(92, 92, 102); hat=cap; hat_c=(57, 255, 20); back=box
- Обязательные детали (из досье, статика на теле): щупальца и жижа вытекают из коробки, глаз внутри моргает, мухи
- Жест в покое (для настроения, не обязателен): коробка шевелится, щупальце хватает кусок пиццы

## pigeon
- Описание: A mutant pigeon hero: fat grey pigeon with white wing stripes, iridescent green and purple neck, crazy bulging eyes and a third red eye on the forehead. Scabby featherless patches, a human finger in its beak, pink scaly legs with one too many toes, bread crumbs and white droppings stuck to its chest, a tiny crown made of a bottle cap.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(150, 150, 158); coat_d=(92, 92, 102); pants=(255, 16, 240); head=pigeon; skin=(150, 150, 158); back=wings
- Обязательные детали (из досье, статика на теле): третий красный глаз пульсирует, перья на шее переливаются, крошки и помёт
- Жест в покое (для настроения, не обязателен): клюёт крошки с земли, вертит головой

## punk
- Описание: A punk rat: rat with a tall acid-green mohawk, torn pink ears with safety pins, long yellow buck teeth, a studded black leather jacket, tail sticking up defiantly with a rusty ring on it. One eye is a red button, mangy fur with bald spots, combat boots too big for it, it holds a broken bottle, anarchy sign scratched on its belly.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(92, 92, 102); coat_d=(10, 10, 10); pants=(10, 10, 10); head=rat; skin=(150, 150, 158); hat=mohawk; hat_c=(57, 255, 20); back=tail
- Обязательные детали (из досье, статика на теле): иглы на ушах блестят, красная кнопка-глаз мигает, хвост подёргивается
- Жест в покое (для настроения, не обязателен): отхлёбывает из разбитой бутылки, скалит зубы

## shawarma
- Описание: a rotten shawarma wrap leaking brown sauce, a hair and a rat tail sticking out of it
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(232, 232, 232); coat_d=(150, 150, 158); pants=(92, 92, 102); hat=chef; stache=(10, 10, 10); hand=spit; nose=True; belly=True
- Обязательные детали (из досье, статика на теле): жир и пот капают, мухи над шпилем, хвост из мяса шевелится
- Жест в покое (для настроения, не обязателен): срезает мясо ножом, глаз в мясе косится

## guard
- Описание: Security guard Sanych: dark blue uniform, peaked cap with a cockade, big mustache, belt with a rubber truncheon. Bloated and half-asleep, one eye closed, a crossword puzzle glued to his hand with spider web, mold growing on his shoulders because he never left his post, a thermos, his legs have taken root into a piece of asphalt he drags along.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(30, 30, 255); coat_d=(12, 12, 150); pants=(30, 30, 255); hat=cap; hat_c=(30, 30, 255); stache=(10, 10, 10); hand=baton
- Обязательные детали (из досье, статика на теле): плесень на плечах, паутина на кроссворде колышется, глаз приоткрыт
- Жест в покое (для настроения, не обязателен): клюёт носом, задремал, вздрагивает

## student
- Описание: A debtor student: purple hoodie, wild messy hair, giant dark circles under red insomniac eyes, an energy drink can fused into his fist with veins. Skinny, shaking, a debt receipt nailed to his forehead, instant noodles hanging from his mouth like tentacles, backpack with a skull, one sneaker missing, twitching eyelid.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(165, 40, 225); coat_d=(86, 24, 150); pants=(92, 92, 102); hat=None; hair=(107, 62, 31); back=pack; hand=can
- Обязательные детали (из досье, статика на теле): веко дёргается, лапша свисает изо рта, квитанция на лбу колышется
- Жест в покое (для настроения, не обязателен): глотает энергетик, лапша лезет изо рта

## plumber
- Описание: Plumber Valera: red cap, enormous mustache, blue overalls over a yellow t-shirt, a huge rusty pipe wrench. Brown sewage sludge drips from him, a toilet plunger is stuck on his head under the cap, a rusty pipe goes through his chest in one side and out the other with a rat living in it, rubber boots full of sludge.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(30, 30, 255); coat_d=(12, 12, 150); pants=(30, 30, 255); hat=cap; hat_c=(255, 0, 51); stache=(10, 10, 10); hand=wrench
- Обязательные детали (из досье, статика на теле): жижа капает, мышь живёт в трубе в груди, присоска на голове
- Жест в покое (для настроения, не обязателен): стучит ключом по трубе, из трубы выглядывает мышь

## dacha
- Описание: Aunt Zina from the dacha: straw hat with flowers, pink dress, white apron, rosy cheeks, a bucket in her hand. The flowers on the hat are carnivorous with teeth, the bucket is full of manure and worms, seedlings grow out of her ears and back, a garden trowel dripping blood, dirt under long nails, a sweet smile with rotten teeth.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(255, 16, 240); coat_d=(170, 10, 160); pants=(232, 232, 232); hat=straw; hat_c=(247, 255, 0); hand=bucket
- Обязательные детали (из досье, статика на теле): цветы на шляпе тянутся и щёлкают зубами, рассада шевелится на спине, кровь капает с лопатки
- Жест в покое (для настроения, не обязателен): поливает рассаду из ведра, цветы кусаются

## skater
- Описание: An eternal skater: red sun visor, yellow t-shirt, big headphones, a skateboard under his arm. His knees are smeared with brilliant green antiseptic and a bone sticks out of one shin, the skateboard has teeth and a tongue, band-aids everywhere, one eye swollen shut, missing front teeth in a happy grin, long skinny arms.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(247, 255, 0); coat_d=(190, 190, 0); pants=(92, 92, 102); hat=visor; hat_c=(255, 0, 51); hand=board
- Обязательные детали (из досье, статика на теле): зелёнка на коленях блестит, скейт скалится и высовывает язык, глаз заплыл
- Жест в покое (для настроения, не обязателен): подкидывает скейт и ловит

## gopnik_jock
- Описание: A gopnik jock: blue track jacket with white stripes, eight-panel flat cap, gold chain, a gold tooth in a small dumb face. His arms are absurdly gigantic, wider than his shoulders, covered with veins and prison tattoos, tiny head, tiny legs in pointy shoes, he squeezes a kettlebell made of a skull, sunflower seeds spill from his pocket.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(30, 30, 255); coat_d=(12, 12, 150); pants=(10, 10, 10); hat=cap; hat_c=(150, 150, 158); hand=kettle; arms_big=True
- Обязательные детали (из досье, статика на теле): вены на руках пульсируют, семечки сыплются из кармана
- Жест в покое (для настроения, не обязателен): качает череп-гирю, жим

## squid
- Описание: A gopnik squid thug: bloated blue squid head with a beard of slimy tentacles, flat cap tilted sideways, a cigarette butt stuck in its beak, cocky confident eyes of different sizes. Black tracksuit with three white stripes, gold chain, pointy shoes, sunflower seed husks stuck to the tentacles, one tentacle holds a beer bottle, slime dripping.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(30, 30, 255); coat_d=(12, 12, 150); pants=(10, 10, 10); head=squid; skin=(255, 16, 240); hat=cap; hat_c=(255, 0, 51); hand=cig
- Обязательные детали (из досье, статика на теле): дым от сигареты, тление кончика, слизь капает со щупалец, шелуха от семечек на щупальцах
- Жест в покое (для настроения, не обязателен): затяжка (кончик вспыхивает, густой дым, выдох облаком), достаёт бутылку и пьёт

## cat
- Описание: A grey striped street tomcat standing upright on two legs, with a torn ear, a scar across his face and two different eyes, one yellow and one milky white, wearing old oversized leather boots. A fish skeleton in his teeth, nine tally marks scratched on his chest, mangy tail with a bandage, fleas jumping, a smug evil look.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): coat=(150, 150, 158); coat_d=(92, 92, 102); pants=(92, 92, 102); head=cat; skin=(150, 150, 158); back=tail; hand=fish
- Обязательные детали (из досье, статика на теле): блохи прыгают, хвост с бинтом подёргивается, глаза разные (жёлтый и белый)
- Жест в покое (для настроения, не обязателен): вылизывает лапу, трёт ею морду, глодает рыбий скелет

## slime
- Описание: Slime Grisha: a green lump of sewer slime with huge bulging eyes on stalks, a long tongue hanging out, and small brown legs. Inside its translucent body float garbage, a boot, bones, a toilet brush and a rubber duck, brown sludge drips from it, a proud stupid smile, flies above it.
- Прежний простой дизайн (только для ориентира по цветам и предметам, не копировать): комок слизи
- Обязательные детали (из досье, статика на теле): мусор плавает внутри тела, язык колышется, жижа капает, мухи, утка булькает
- Жест в покое (для настроения, не обязателен): рыгает, из него вылетает мусор
