# Задание Ы8: боссы заново по рецепту, один файл на босса

Исполнитель: deepseek-flash. Заказчик: Claude. Ты видишь только текст, картинки смотрит заказчик, поэтому всё, что можно проверить числами, проверяй числами.

## Цель
Для каждого босса из твоего списка (id даны в запуске) нарисовать ПОЛНОСТЬЮ НОВЫЙ спрайт большого грозного босса. Результат на босса: файл `tools/paint/recipe_boss_<id>.py` с константами `OLD_W, OLD_H, FOOT`, функцией рисования `_draw(k, legs=0, mouth=0, squint=False, arm=0)` и функцией `frames(K)`.

## Правила (обязательны)
- Создавать только `tools/paint/recipe_boss_<id>.py` для своих боссов и `tools/_preview/y8/*`. `recipe_enemies.py`, `boss_anim.py`, `layers.py`, `build_*.py`, манифест НЕ трогать. Не коммитить, не делать `git add`, `stash`, `rebase`, не создавать ветки.
- Нет комментариев и приведения типов. Python: `tools/_venv/py/bin/python -I` (PIL, numpy). Без мата. Тон: злобный, мерзкий и грозный (кишки, слизь, гной, ржавчина, зубы, лишние глаза, ожоги), без оскорблений игрока.
- Детерминированность: только `random.Random(<число>)`, никакого `random.random()`.

## Образец (прочитай)
- `tools/paint/recipe_enemies.py`: функции `_minion` (строки 158-212, как рисуется босс-миньон: холст `KCanvas(96, 96, k)`, части `parts` с `ramp3`, `render(...)` с `RIM_BOSS`, потом личные детали, прищур `squint`, рот `mouth`, поднятая рука `arm`) и `minion_rows`. `tools/paint/layers.py` (слои рецепта) и `tools/paint/boss_anim.py` (готовая анимация).
- Босса рисуешь ОДИН раз функцией `_draw(k, legs=0, mouth=0, squint=False, arm=0)` на холсте `KCanvas(OLD_W, OLD_H, k)`. Все координаты пишутся в «старых» единицах (холст OLD_W x OLD_H), K=4/3 их увеличивает сам. Маски: `m = c.mask()`, `c.rect/c.poly/c.line/c.blob(m, cx, cy, rx, ry, seed, jitter, n)`.
- Параметры анимации, которые твоя `_draw` ОБЯЗАНА использовать (анимацию из них делает `boss_anim.rows`):
  - `legs` (0 или 1): чередует положение ног, лап, щупалец, колёс или нижней части (разница 2-3 единицы);
  - `mouth` (0..1): открытие пасти/рта (щель или пасть с зубами растёт с `mouth`);
  - `squint` (True/False): закрытые прищуренные глаза (все глаза);
  - `arm` (0..12): подъём/замах главной конечности или оружия или головы (рука, клешня, щупальце, метла, хвост, ковш) вверх на `arm` единиц; при `arm = 0` она опущена.
- 4-6 подвижных частей: кроме общего покачивания, части со смещением от `legs`, `mouth`, `arm` должны быть как минимум 4 разные (ноги, пасть, главная конечность, второстепенная часть вроде хвоста/ушей/щупалец/короны, качающиеся при `legs`).
- Контражур красно-оранжевый: `RIM_BOSS` (из `recipe_enemies`), `render(c, body, parts, RIM_BOSS, eyes, items, random.Random(seed), базовый_цвет)`. Зелёного как основного цвета босса не использовать (зелёный занят героем и опытом), небольшие зелёные акценты можно.
- Цвета яркие, насыщенные, красные/оранжевые/жёлтые/фиолетовые/синие акценты, не больше 12 базовых цветов; 3 тона на материал.
- `frames(K)`: `return boss_anim.rows(_draw, K, OLD_W, OLD_H, FOOT, цвет_лужи, тёмный_цвет_лужи, ACTS, радиус_лужи)` (импорт `import boss_anim` и `from recipe_enemies import RIM_BOSS`). `ACTS` дан в карточке босса. Радиус лужи бери около 0.35 x OLD_W.

## Порядок работы для каждого босса
1. Создай `recipe_boss_<id>.py` по образцу `_minion`, константы `OLD_W, OLD_H, FOOT`, `ACTS` из карточки; низ фигуры (подошвы, колёса, брюхо) на линии `y = FOOT`.
2. Фигура занимает 75-92% ширины и 80-95% высоты холста, симметрична не обязательно, должна читаться чёрным силуэтом и сильно отличаться от других боссов.
3. Нарисуй ВСЕ «Обязательные детали» из описания карточки: отдельные функции после `render` (шрамы, швы, заплатки, слюна, кровь, ржавчина, мухи, цепи, лишние глаза и т.д.), минимум 6 различных деталей. Глаза разного размера, один или несколько с бельмом/прожилками (список `eyes` для `render`; боссы могут иметь 3 и больше глаз).
4. Пасть, зубы, язык: при `mouth > 0` пасть заметно открывается.

## Самопроверка (обязательно, числами; подставь ID)
`tools/_venv/py/bin/python -I -c "import sys; sys.path.insert(0,'tools/paint'); import recipe_boss_ID as r; rows=r.frames(4/3); print([(n,len(f)) for n,f in rows], rows[0][1][0].size, r.OLD_W, r.OLD_H, r.FOOT); a=[x.getchannel('A').getbbox() for n,f in rows if n!='death' for x in f]; print(min(b[0] for b in a), min(b[1] for b in a), max(b[2] for b in a), max(b[3] for b in a))"`
Ожидается: ряды `walk 12`, `attack 8`, `act2 8`, ..., по списку ACTS, `hurt 4`, `death 14`; размер кадра `(round(OLD_W*4/3)+28, round(OLD_H*4/3)+28)` (кадры уже с запасом по краям в 14 px); рамка фигуры в кадрах без смерти внутри холста. Сохрани контактный лист `tools/_preview/y8/ID_contact.png`: все ряды (в строке по порядку кадры ряда), масштаб x2 NEAREST, фон (30,28,34). Ошибки исправь.

## Критерии приёмки
Для каждого босса: файл создан, `frames(4/3)` работает, самопроверка пройдена, нет комментариев и `random.random`, фигура яркая, грозная, не зелёная, `legs/mouth/squint/arm` реально меняют картинку (проверь: `_draw(1.0)` и `_draw(1.0, legs=1, mouth=1, squint=True, arm=10)` дают разные изображения: покажи число отличающихся пикселей).

## Отчёт (до 8 строк)
По каждому боссу: файл, вывод самопроверки (две строки), число различающихся пикселей, что из деталей нарисовано, что не получилось.

# Карточки боссов

## mega_hamster
- Описание: The Mega Hamster: a giant enraged hamster as big as a car, grown on rotten shawarma, cheeks stuffed to bursting with garbage and bones, red hateful eyes, a kebab skewer through its ear, greasy fur with bald patches, its belly is cracking and tiny slimy microbes crawl out of the cracks. Front view.
- Холст: `OLD_W = 112`, `OLD_H = 104`, `FOOT = 98` (низ фигуры на линии y=FOOT)
- `ACTS = ["attack", "act2", "act3", "act4"]`

## zakhar
- Описание: Zakhar from Morkovsk: a mad village man with a giant carrot-shaped orange head and green carrot-top hair, a long beard, a quilted jacket and felt boots, a bandolier of carrots across his chest, a green toxic fart cloud behind him, one leg raised for a running kick, crazy grin. Front view.
- Холст: `OLD_W = 112`, `OLD_H = 120`, `FOOT = 114` (низ фигуры на линии y=FOOT)
- `ACTS = ["attack", "act2", "act3", "act4", "act5"]`

## rat_queen
- Описание: The Rat Queen: an obese giant rat sitting on a throne of garbage, a crown made of beer bottle caps, a royal mantle made of a black garbage bag, a scepter made of a bone with a tin can, long greasy tail, many small rats peeking from under her mantle, yellow teeth, cruel eyes. Front view.
- Холст: `OLD_W = 112`, `OLD_H = 104`, `FOOT = 98` (низ фигуры на линии y=FOOT)
- `ACTS = ["attack", "act2", "act3", "act4"]`

## roach_king
- Описание: The Roach King: a huge muscular bodybuilder cockroach standing upright and flexing, glossy brown shell like armor, a golden champion wrestling belt, a small crown, veiny arms, six-pack abs on its belly plates, a tub of protein powder from the dump in one hand, an egg sac on its back. Front view.
- Холст: `OLD_W = 112`, `OLD_H = 120`, `FOOT = 114` (низ фигуры на линии y=FOOT)
- `ACTS = ["attack", "act2", "act3", "act4"]`

## trash_golem
- Описание: The Trash Golem: a towering giant made of black garbage bags tied together, with a rusty bin for a head with two glowing eyes, arms made of rotten furniture and pipes, bags are torn and leak brown sludge, rats and flies live in it, a fish skeleton necklace, it holds a garbage bag ready to throw. Front view.
- Холст: `OLD_W = 112`, `OLD_H = 128`, `FOOT = 122` (низ фигуры на линии y=FOOT)
- `ACTS = ["attack", "act2", "act3", "act4"]`

## pigeon_papa
- Описание: The Pigeon Papa: a giant fat pigeon mafia boss in a black bowler hat, with an iridescent green and purple neck, a monocle, a cigar, one wing spread showing knives made of feathers, white droppings bombs strapped to its belly, red mad eyes, scaly feet with rings. Front view.
- Холст: `OLD_W = 112`, `OLD_H = 124`, `FOOT = 118` (низ фигуры на линии y=FOOT)
- `ACTS = ["attack", "act2", "act3", "act4"]`

## mother_in_law
- Описание: The Mother-in-law: a giant furious woman in a flowery house robe with hair curlers, a rolling pin raised in her fist, her mouth is opened impossibly wide in a scream with letters and spit flying out, a hairy wart, fluffy slippers, a tiny scared husband hides in her robe pocket, veins bulging on her neck. Front view.
- Холст: `OLD_W = 112`, `OLD_H = 120`, `FOOT = 114` (низ фигуры на линии y=FOOT)
- `ACTS = ["attack", "act2", "act3", "act4"]`

## uk
- Описание: The Management Company boss: a shabby soviet housing office booth standing on two giant scaly chicken legs. A small service window with a hateful bureaucrat woman's face in curlers peeking out, a sign plate on top, rubber stamps and utility bills flying out, rusty pipes leaking brown sludge, a red rotary phone hanging on a cord. Huge and intimidating. Three-quarter front view.
- Холст: `OLD_W = 112`, `OLD_H = 128`, `FOOT = 122` (низ фигуры на линии y=FOOT)
- `ACTS = ["attack", "act2", "act3", "act4"]`

## blue_whale
- Описание: The Blue Whale: a huge sad blue whale stranded on a garbage dump, lying on its belly on bags and tires, crying big salty tears, a mouth full of garbage and a shopping cart stuck in its baleen, barnacles and plastic bags on its skin, a harpoon in its back, a fountain of brown water from its blowhole. Side view facing left.
- Холст: `OLD_W = 128`, `OLD_H = 96`, `FOOT = 90` (низ фигуры на линии y=FOOT)
- `ACTS = ["attack", "act2", "act3", "act4"]`

## minion
- Описание: A psycho minion: a small yellow pill-shaped creature in blue overalls with one giant bloodshot goggle eye, twitching and insane, a mad grin of sharp teeth, it throws rusty wrenches, a brown puddle spreads under it, straitjacket straps hanging from its arms, foam at its mouth. Front view.
- Холст: `OLD_W = 96`, `OLD_H = 96`, `FOOT = 90` (низ фигуры на линии y=FOOT)
- `ACTS = ["attack", "act2", "act3", "act4"]`
