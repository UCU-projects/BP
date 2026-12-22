"""Іспит з Основ програмування 2026. Бабусин город.

Остап рятує бюджет на новий ноутбук на бабусиному городі.
Програму перевірятимуть і на інших даних та розмірах поля,
тож не прив'язуйте код до конкретних чисел із прикладів.
"""

from collections.abc import Generator

ENERGY_COST = 2
FARMER = {"balance": 150, "energy": 16}  # гроші та сили Остапа на початку
FARM_SIZE = (3, 3)  # розмір бабусиного городу: рядки, стовпчики
SUMMER_DAYS = 92  # скільки днів триває літо
LAPTOP_PRICE = 3700  # скільки коштує новий ноутбук


# 1.5 бала
def read_plants(path: str) -> dict[str, dict[str, int]]:
    """
    Зчитує бабусин CSV-файл з рослинами.

    Перший рядок файлу заголовок. Кожен наступний рядок має формат
    символ,кількість днів дозрівання,ціна насіння,ціна продажу.
    Кожен символ рослини зустрічається у файлі лише один раз.

    Args:
        path: шлях до CSV-файлу з рослинами.

    Returns:
        Словник, де ключ — символ рослини, а значення — словник з ключами:
            "days" (int): скільки днів рослина дозріває;
            "seed_price" (int): ціна насіння;
            "selling_price" (int): ціна, за яку можна продати врожай.

    >>> import tempfile, os
    >>> with tempfile.NamedTemporaryFile('w', suffix='.csv', delete=False,
    ...                                  encoding='utf-8') as file:
    ...     _ = file.write('plant,days,seed_price,selling_price\\n'
    ...                    '!,4,20,30\\n'
    ...                    '@,13,100,200\\n')
    >>> plants = read_plants(file.name)
    >>> os.remove(file.name)
    >>> plants['!']
    {'days': 4, 'seed_price': 20, 'selling_price': 30}
    >>> sorted(plants)
    ['!', '@']
    """
    result = {}
    with open(path, 'r', encoding='utf-8') as file:
        names = file.readline().strip().split(',')[1:]
        for line in file:
            line = line.strip()
            if not line:
                continue
            line = line.split(',')
            name = line[0]
            stats = line[1:]
            paired = zip(names, stats)
            inner_dict = {var: int(stat) for var, stat in paired}
            result[name] = inner_dict

    return result


# 0.5 бала
def create_farm(rows: int, cols: int) -> list[list[tuple[str, int, bool] | None]]:
    """
    Створює порожній город розміром rows x cols, де кожна грядка порожня (None).
    Якщо кількість рядків або грядок не є додатними, повертається порожній список.

    Args:
        rows: кількість рядків грядок.
        cols: кількість грядок у кожному рядку.

    Returns:
        Двовимірний список розміром rows x cols, заповнений None
        або порожній список, якщо rows чи cols не додатні.
        Кожен рядок має бути окремим списком.

    >>> create_farm(2, 3)
    [[None, None, None], [None, None, None]]
    >>> farm = create_farm(-1, 2)
    >>> farm
    []
    >>> create_farm(0, 5)
    []
    """
    farm = []
    if rows < 1 or cols < 1:
        return farm

    for _ in range(rows):
        farm.append([None] * cols)

    return farm

# 1.5 бала
def plant(
    farm: list[list[tuple[str, int, bool] | None]],
    farmer: dict[str, int],
    cell: tuple[int, int],
    plants: dict[str, dict[str, int]],
    seed: str,
) -> str:
    """
    Остап саджає насіння seed у клітинку cell = (рядок, стовпчик).
    Передбачається, що клітинка cell є на городі farm, рослина seed є у словнику plants,
    а в Остапа (farmer) достатньо енергії, тож це перевіряти не потрібно.

    Перевірки виконуються саме в такому порядку:
    1. Клітинка зайнята:              "Tile is occupied!"
    2. Бракує грошей на насіння:      "Not enough money!"
    Інакше
    - купує насіння, тобто списує seed_price
    - саджає рослину
    - списує ENERGY_COST енергії
    та повертає "Planted <seed> at (r, c)."

    Рослина на грядці записується кортежем (символ, дні, полита):
    символ рослини, скільки днів вона вже росте, і чи полита вона сьогодні.
    Щойно посаджена рослина ще не росла і не полита, тому це (seed, 0, False).

    Args:
        farm: город.
        farmer: словник {'balance': гроші, 'energy': сили} Остапа.
        cell: координати грядки (рядок, стовпчик).
        plants: словник рослин, як повертає read_plants.
        seed: символ рослини.

    Returns:
        Повідомлення про результат.

    >>> plants = {'!': {'days': 4, 'seed_price': 20, 'selling_price': 30}}
    >>> farm = [[None, ('!', 1, False)], [None, None]]
    >>> farmer = {'balance': 25, 'energy': 6}
    >>> plant(farm, farmer, (0, 0), plants, '!')
    'Planted ! at (0, 0).'
    >>> farm, farmer
    ([[('!', 0, False), ('!', 1, False)], [None, None]], {'balance': 5, 'energy': 4})
    >>> plant(farm, farmer, (0, 1), plants, '!')
    'Tile is occupied!'
    >>> plant(farm, farmer, (1, 1), plants, '!')
    'Not enough money!'
    >>> farmer
    {'balance': 5, 'energy': 4}
    """

    y, x = cell
    plant_ = plants[seed]
    cost =  plant_['seed_price']

    if not farm[y][x] is None:
        return 'Tile is occupied!'

    if farmer['balance'] < cost:
        return 'Not enough money!'

    farmer['balance'] -= cost
    farm[y][x] = (seed, 0, False)

    farmer['energy'] -= ENERGY_COST

    return f'Planted {seed} at {cell}.'

# 1.5 бала
def handle_cell(
    farm: list[list[tuple[str, int, bool] | None]],
    farmer: dict[str, int],
    cell: tuple[int, int],
    action: str,
) -> str:
    """
    Остап поливає (action="water") або викопує (action="dig") рослину
    у клітинці cell = (рядок, стовпчик).
    Передбачається, що клітинка cell є на городі, а в Остапа достатньо енергії
    (не менше ENERGY_COST), тож це перевіряти не потрібно.

    Якщо клітинка порожня, повертає "Nothing to <action>!".
    Інакше списує ENERGY_COST енергії і
    - для "water" позначає рослину политою (True) і повертає "Watered at (r, c).";
    - для "dig" очищає клітинку (None) і повертає "Dug <символ> at (r, c)."

    Args:
        farm: город.
        farmer: словник {'balance': гроші, 'energy': сили} Остапа.
        cell: координати грядки (рядок, стовпчик).
        action: дія: "water" або "dig".

    Returns:
        Повідомлення про результат.

    >>> farm = [[None, ('!', 1, False)]]
    >>> farmer = {'balance': 5, 'energy': 6}
    >>> handle_cell(farm, farmer, (0, 1), 'water')
    'Watered at (0, 1).'
    >>> farm, farmer
    ([[None, ('!', 1, True)]], {'balance': 5, 'energy': 4})
    >>> handle_cell(farm, farmer, (0, 1), 'dig')
    'Dug ! at (0, 1).'
    >>> farm, farmer
    ([[None, None]], {'balance': 5, 'energy': 2})
    >>> handle_cell(farm, farmer, (0, 0), 'water')
    'Nothing to water!'
    >>> handle_cell(farm, farmer, (0, 1), 'dig')
    'Nothing to dig!'
    >>> farmer
    {'balance': 5, 'energy': 2}
    """

    y, x = cell

    if farm[y][x] is None:
        return f"Nothing to {action}!"
    seed, days, _ = farm[y][x]
    farmer['energy'] -= ENERGY_COST

    if action == 'water':
        farm[y][x] = (seed, days, True)
        return f'Watered at {cell}.'

    if action == 'dig':
        farm[y][x] = None
        return f'Dug {seed} at {cell}.'

    return None


# 2 бали
def act(
    farm: list[list[tuple[str, int, bool] | None]],
    farmer: dict[str, int],
    plants: dict[str, dict[str, int]],
    command: str,
) -> str:
    """
    Виконує одну команду Остапа.

    Команда — це рядок, частини якого розділені пробілами:
    - "<дія> <рядок> <стовпчик>" для дій "water" і "dig", наприклад "water 1 2";
    - "plant <рядок> <стовпчик> <символ>" для дії 'plant', наприклад "plant 0 0 !".
    Передбачається, що команда завжди записана саме в такому вигляді
    і дія в ній — одна з названих.

    Спочатку загальні перевірки саме в такому порядку:
    1. Клітинка поза городом:         "Invalid cell!"
    2. Енергії менше ніж ENERGY_COST: "Not enough energy!"
    Далі для "plant" викликає plant, а для "water" і "dig" — handle_cell,
    і повертає її результат.

    Args:
        farm: город.
        farmer: словник {'balance': гроші, 'energy': сили} Остапа.
        plants: словник рослин, як повертає read_plants.
        command: команда Остапа, наприклад "plant 0 0 !" або "dig 1 2".

    Returns:
        Повідомлення про результат.

    >>> plants = {'!': {'days': 4, 'seed_price': 20, 'selling_price': 30}}
    >>> farm = [[None, None]]
    >>> farmer = {'balance': 25, 'energy': 4}
    >>> act(farm, farmer, plants, 'plant 0 0 !')
    'Planted ! at (0, 0).'
    >>> act(farm, farmer, plants, 'water 0 0')
    'Watered at (0, 0).'
    >>> act(farm, farmer, plants, 'dig 0 0')
    'Not enough energy!'
    >>> farmer['energy'] = 10
    >>> act(farm, farmer, plants, 'dig 0 0')
    'Dug ! at (0, 0).'
    >>> act(farm, farmer, plants, 'water 1 0')
    'Invalid cell!'
    >>> act(farm, farmer, plants, 'water 0 -1')
    'Invalid cell!'
    >>> farm, farmer
    ([[None, None]], {'balance': 5, 'energy': 8})
    """
    if farmer['energy'] - ENERGY_COST < 0:
        return "Not enough energy!"

    if command.startswith('plant'):
        _, y, x, seed = command.strip().split()
        y, x = int(y), int(x)
        try:
            _ = farm[y][x]
            if y < 0 or x < 0:
                raise IndexError
        except IndexError:
            return "Invalid cell!"

        return plant(farm, farmer, (y, x), plants, seed)

    action, y, x = command.strip().split()
    y, x = int(y), int(x)
    try:
        _ = farm[y][x]
        if y < 0 or x < 0:
            raise IndexError
    except IndexError:
        return "Invalid cell!"

    return handle_cell(farm, farmer, (y, x), action)

# 1.5 бала
def ripe_plants(
    farm: list[list[tuple[str, int, bool] | None]],
    plants: dict[str, dict[str, int]],
) -> Generator[tuple[int, int, str]]:
    """
    Генератор: повертає (рядок, стовпчик, символ) для кожної стиглої рослини,
    обходячи поле рядок за рядком. Рослина стигла, якщо днів >= days.

    >>> plants = {'!': {'days': 4, 'seed_price': 20, 'selling_price': 30},
    ...           '@': {'days': 13, 'seed_price': 100, 'selling_price': 200}}
    >>> farm = [[None, ('!', 4, True)], [('@', 12, True), ('!', 7, False)]]
    >>> list(ripe_plants(farm, plants))
    [(0, 1, '!'), (1, 1, '!')]
    >>> gen = ripe_plants(farm, plants)
    >>> next(gen)
    (0, 1, '!')
    """
    for i, row in enumerate(farm):
        for j, elem in enumerate(row):
            if elem is None:
                continue
            seed, passed, _ = elem

            to_ripe = plants[seed]['days']

            if passed >= to_ripe:
                yield (i, j, seed)



# 2 бали
def harvest(farm: list[list[tuple[str, int, bool] | None]],
            farmer: dict[str, int], plants: dict[str, dict[str, int]]) -> str:
    """
    Збирає стиглі рослини, які повертає ripe_plants, поки в Остапа
    вистачає енергії (не менше ENERGY_COST). Кожну стиглу рослину
    викопує (dig) і додає її selling_price до балансу.
    Якщо енергія закінчилася, решта стиглих рослин лишається на городі.

    Повідомлення:
    - нічого не зібрано: "Nothing to harvest!"
    - інакше:            "Harvested <n> plant(s) for <сума>."

    >>> plants = {'!': {'days': 4, 'seed_price': 20, 'selling_price': 30},
    ...           '@': {'days': 13, 'seed_price': 100, 'selling_price': 200}}
    >>> farm = [[('!', 4, True), ('@', 13, False)], [('@', 2, True), ('!', 5, True)]]
    >>> farmer = {'balance': 0, 'energy': 4}
    >>> harvest(farm, farmer, plants)
    'Harvested 2 plant(s) for 230.'
    >>> farm, farmer
    ([[None, None], [('@', 2, True), ('!', 5, True)]], {'balance': 230, 'energy': 0})
    >>> harvest(farm, farmer, plants)
    'Nothing to harvest!'
    >>> farmer['energy'] = 2
    >>> harvest(farm, farmer, plants)
    'Harvested 1 plant(s) for 30.'
    >>> harvest(farm, farmer, plants)
    'Nothing to harvest!'
    >>> farm = [[('!', 4, True), ('!', 6, False), ('@', 13, True)]]
    >>> harvest(farm, {'balance': 0, 'energy': 10}, plants)
    'Harvested 3 plant(s) for 260.'
    """
    harvested = 0
    money = 0
    sequence = ripe_plants(farm, plants)
    for y, x, seed in sequence:
        if farmer['energy'] >= ENERGY_COST:
            response = handle_cell(farm, farmer, (y, x), 'dig')
            if response.startswith('Dug'):
                harvested += 1
                money += plants[seed]['selling_price']

    if harvested > 0:
        farmer['balance'] += money
        return f'Harvested {harvested} plant(s) for {money}.'

    return 'Nothing to harvest!'

# 1 бал
def rank_plants(plants: dict[str, dict[str, int]], budget: int) -> list[str]:
    """
    Повертає символи рослин, насіння яких Остап може купити за budget
    (кожну рослину окремо: її seed_price не більший за budget),
    відсортовані за прибутком на день (selling_price - seed_price) / days
    від найбільшого до найменшого. За однакового прибутку на день
    рослини йдуть у порядку символів.

    Args:
        plants: словник рослин, як повертає read_plants.
        budget: скільки грошей є в Остапа.

    Returns:
        Список символів рослин від найвигіднішої.

    >>> plants = {'@': {'days': 13, 'seed_price': 100, 'selling_price': 200},
    ...           '!': {'days': 4, 'seed_price': 20, 'selling_price': 30},
    ...           '*': {'days': 6, 'seed_price': 35, 'selling_price': 65},
    ...           '%': {'days': 2, 'seed_price': 10, 'selling_price': 15}}
    >>> rank_plants(plants, 1000)
    ['@', '*', '!', '%']
    >>> rank_plants(plants, 35)
    ['*', '!', '%']
    >>> rank_plants(plants, 30)
    ['!', '%']
    >>> rank_plants(plants, 5)
    []
    """
    plant_list = []
    for k, v in plants.items():
        price = v['seed_price']
        sell = v['selling_price']
        days = v['days']
        if price <= budget:
            efficiency = (sell - price) / days
            plant_list.append((k, efficiency))

    rank = [seed for seed, _ in sorted(plant_list, key=lambda item: (-item[1], item[0]))]
    return rank


# 0 балів (готова функція, не змінюйте)
def simulate(
    farm: list[list[tuple[str, int, bool] | None]],
    farmer: dict[str, int],
    plants: dict[str, dict[str, int]],
    days: int = SUMMER_DAYS,
) -> list[str]:
    """Симулює сезон і повертає журнал подій."""
    max_energy = farmer["energy"]
    log = []
    for day in range(1, days + 1):
        farmer["energy"] = max_energy
        log.append(f"Day {day}: balance={farmer['balance']}")
        log.append(harvest(farm, farmer, plants))
        for r, row in enumerate(farm):
            for c, tile in enumerate(row):
                if tile is not None and not tile[2]:
                    log.append(act(farm, farmer, plants, f"water {r} {c}"))
        for r, row in enumerate(farm):
            for c, tile in enumerate(row):
                options = rank_plants(plants, farmer["balance"])
                if tile is None and farmer["energy"] >= 2 * ENERGY_COST and options:
                    log.append(act(farm, farmer, plants, f"plant {r} {c} {options[0]}"))
                    log.append(act(farm, farmer, plants, f"water {r} {c}"))
        # нічний ріст: полита рослина росте на 1 день, неполита гине
        before = sum(tile is not None for row in farm for tile in row)
        for r, row in enumerate(farm):
            for c, tile in enumerate(row):
                if tile is not None:
                    farm[r][c] = (tile[0], tile[1] + 1, False) if tile[2] else None
        grew = sum(tile is not None for row in farm for tile in row)
        log.append(f"Night: {grew} grew, {before - grew} died.")
    verdict = "Laptop bought!" if farmer["balance"] >= LAPTOP_PRICE else "Not enough for a laptop."
    log.append(f"Summer is over: balance={farmer['balance']}. {verdict}")
    return log


# 0.5 бала
def write_report(path: str, log: list[str]) -> None:
    """
    Записує журнал сезону log у файл path, кожен запис з нового рядка.
    Перед кожним записом стоїть його номер, крапка і пробіл: записи
    нумеруються з 1, щоб бабусі було зручно на них посилатися.
    Якщо файл існує, він перезаписується.

    Args:
        path: шлях до файлу звіту.
        log: журнал сезону — список рядків, який повертає готова функція simulate
             (вона вже написана, її реалізовувати не треба).

    >>> import tempfile, os
    >>> with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as file:
    ...     path = file.name
    >>> write_report(path, ['Day 1: balance=150', 'Nothing to harvest!', 'Night: 1 grew, 0 died.'])
    >>> with open(path, encoding='utf-8') as file:
    ...     print(file.read(), end='')
    1. Day 1: balance=150
    2. Nothing to harvest!
    3. Night: 1 grew, 0 died.
    >>> os.remove(path)
    """
    with open(path, 'w', encoding='utf-8') as file:
        for i, line in enumerate(log, start=1):
            if i == len(log):
                file.write(f'{i}. ' + line)
            else:
                file.write(f'{i}. ' + line + '\n')



if __name__ == "__main__":
    import doctest
    print(doctest.testmod())
    # Коли закодите всі функції, розкоментуйте чотири рядки нижче:
    # вони запустять сезон і створять result.txt для бабусі.
    plants_ = read_plants("plants.csv")
    farm_ = create_farm(*FARM_SIZE)
    farmer_ = dict(FARMER)
    write_report("result.txt", simulate(farm_, farmer_, plants_))
