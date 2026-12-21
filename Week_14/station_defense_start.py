"""
Space Station Defense Simulator - Full Implementation
Version 3.0 with single TXT file and text log
"""

from typing import Generator, Callable

# ====== 2 points ======
def read_game_data(filepath: str) -> dict[str, dict[str, int]]:
    """
    Зчитує інформацію про системи захисту з текстового файлу.

    Формат файлу:
        System Name: energy=X, damage=Y, ...

    Args:
        filepath: Шлях до текстового файлу з даними

    Returns:
        dict[str, dict[str, int]]: Словник з інформацією 
        про всі доступні системи захисту, де ключ — назва захисту,
        а значення — словник з її параметрами.

    Example:
        >>> systems = read_game_data('game_data.txt')
        >>> systems['Point Defense']
        {'energy_cost': 30, 'damage': 1, 'duration': 1, 'cooldown': 0, \
'repair': 0, 'shield_boost': 0, 'energy_regen': 0}
        >>> len(systems)
        5
    """
    result = {}
    with open(filepath, 'r', encoding='utf-8') as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            name, data = line.split(': ')
            inner_dict = {}
            stats = data.split(',')
            for stat in stats:
                naming, number = stat.strip().split('=')
                inner_dict[naming] = int(number)

            result[name] = inner_dict

    return result


# # ====== 1 point ======
def sorted_by_efficiency(systems: dict[str, dict[str, int]]) -> list[str]:
    """
    Впорядковує системи захисту за спаданням їхньої ефективності.

    Ефективність захисту визначається як:
    Efficiency = (damage + repair + shield_boost + energy_regen)×duration 
                    / (energy_cost × (1 + cooldown/10))

    Args:
        systems: Словник з інформацією про всі доступні системи захисту, де
            ключ — назва захисту, а значення — словник з її параметрами.

    Returns:
        list[str]: Список назв систем захисту, відсортованих за спаданням
            ефективності (найефективніше закляття — перше)

    Example:
        >>> systems = {\
'Point Defense': {\
'energy_cost': 30, 'damage': 1, 'duration': 1, 'cooldown': 0, \
'repair': 0, 'shield_boost': 0, 'energy_regen': 0}, \
'Laser Array': {\
'energy_cost': 50, 'damage': 1, 'duration': 1, 'cooldown': 1, \
'repair': 0, 'shield_boost': 0, 'energy_regen': 0}, \
'Repair Drones': {\
'energy_cost': 60, 'damage': 0, 'duration': 1, 'cooldown': 2, \
'repair': 3, 'shield_boost': 0, 'energy_regen': 0}}
        >>> sorted_by_efficiency(systems)
        ['Repair Drones', 'Point Defense', 'Laser Array']
    """
    results = []
    for k, v in systems.items():
        damage = v['damage']
        repair = v['repair']
        shield_boost = v['shield_boost']
        energy_regen = v['energy_regen']
        duration = v['duration']
        energy_cost = v['energy_cost']
        cooldown = v['cooldown']

        efficiency = ((damage + repair + shield_boost + energy_regen)*duration
/ (energy_cost * (1 + cooldown/10)))

        results.append((k, efficiency))

    results.sort(key=lambda item: (-item[1], item[0]))

    final = []
    for name, _ in results:
        final.append(name)

    return final


# ===== (optional) additional 2 points =====
# def sorted_by_new_efficiency(systems: dict[str, dict[str, int]]) -> list[str]:
#     """
#     Це не обовʼязкова функція до розробки. Якщо Ви розробите цю додаткову функцію,
#     і вона буде краще захищати станцію (у середньому на різних вхідних даних)
#     ніж sorted_by_efficiency, то отримаєте 2 додаткових бали.

#     Впорядковує системи захисту за спаданням їхньої ефективності.

#     Ефективність захисту визначається як:
#     ...

#     Args:
#         systems: Словник з інформацією про всі доступні системи захисту, де
#             ключ — назва захисту, а значення — словник з її параметрами.

#     Returns:
#         list[str]: Список назв систем захисту, відсортованих за спаданням
#             ефективності (найефективніше закляття — перше)
#     """


# ====== 1 point ======
def get_system(systems: dict[str, dict[str, int]], strategy_function: Callable):
    """
    Генерує послідовність включення систем захисту згідно обраної стратегії.

    Функція є генератором. Вона не обирає системи самостійно, а використовує
    передану функцію `strategy_function`, яка визначає порядок включення систем захисту.
    Стратегія отримує словник `systems` і повертає список назв
    систем захисту у бажаному порядку.

    На основі цього списку генератор послідовно повертає пари
    `(system_name, system_info)`.

    Args:
        systems: Словник з інформацією про всі доступні системи захисту
        strategy_function: Функція-стратегія, яка приймає `systems` і повертає
            список назв систем захисту (`list[str]`) у порядку їх пріоритету

    Yields:
        tuple[str, dict[str, int]]: Пару `(system_name, system_info)` для кожної
            системи захисту згідно заданого порядку

    Notes:
        - Генератор не перевіряє, чи можна включити цю систему захисту
          (ця перевірка виконується окремо)
        - Якщо всі системи захисту вичерпано, генератор завершує роботу
          і виникає виняток `StopIteration`

    Example:
        >>> systems = {\
'Point Defense': {\
'energy_cost': 30, 'damage': 1, 'duration': 1, 'cooldown': 0, \
'repair': 0, 'shield_boost': 0, 'energy_regen': 0}, \
'Laser Array': {\
'energy_cost': 50, 'damage': 1, 'duration': 1, 'cooldown': 1, \
'repair': 0, 'shield_boost': 0, 'energy_regen': 0}, \
'Repair Drones': {\
'energy_cost': 60, 'damage': 0, 'duration': 1, 'cooldown': 2, \
'repair': 3, 'shield_boost': 0, 'energy_regen': 0}}
        >>> systems_sequence = get_system(systems, sorted_by_efficiency)
        >>> next(systems_sequence)
        ('Repair Drones', {\
'energy_cost': 60, 'damage': 0, 'duration': 1, 'cooldown': 2, \
'repair': 3, 'shield_boost': 0, 'energy_regen': 0})
        >>> next(systems_sequence)
        ('Point Defense', {\
'energy_cost': 30, 'damage': 1, 'duration': 1, 'cooldown': 0, \
'repair': 0, 'shield_boost': 0, 'energy_regen': 0})
        >>> next(systems_sequence)
        ('Laser Array', {\
'energy_cost': 50, 'damage': 1, 'duration': 1, 'cooldown': 1, \
'repair': 0, 'shield_boost': 0, 'energy_regen': 0})
        >>> try:
        ...    next(systems_sequence)
        ... except StopIteration:
        ...    print('Generator is empty')
        Generator is empty
    """

    efficiency_list = strategy_function(systems)

    efficiency_generator = (elem for elem in efficiency_list)

    for _ in range(len(efficiency_list)):
        name = next(efficiency_generator)
        yield (name, systems[name])


# ====== 0.5 points ======
def can_activate(
        system_name: str,
        system_info: dict[str, int],
        station: dict[str, int],
        active_systems: dict[str, int],
        system_cooldowns: dict[str, int]) -> bool:
    """
    Перевіряє чи можна активувати систему.

    Систему можна виконати, якщо:
    - вистачає енергії станції для її запуску
    - вона ще не активна
    - якщо цей захист не знаходиться на охолодженні

    Args:
        system_name: назва захисту
        system_info: характеристики захисту
        station: характеристики станції
        active_systems: активні системи захисту
        system_cooldowns: системи, що знаходяться на охолоджені

    Returns:
        bool: True якщо систему можна включити, False якщо ні

    Example:
        >>> station = {'hull': 25, 'energy': 35, 'shields': 4}
        >>> system_cooldowns = {'Laser Array': 1}
        >>> active_systems = {'Shield Boost': 4}

        # не вистачить енергії, щоб запустити
        >>> system_name = 'Repair Drones'
        >>> system_info = {\
'energy_cost': 60, 'damage': 0, 'duration': 1, 'cooldown': 2, \
'repair': 3, 'shield_boost': 0, 'energy_regen': 0}
        >>> can_activate(system_name, system_info, station, active_systems, system_cooldowns)
        False

        # cистема потребує охолодження
        >>> system_name = 'Laser Array'
        >>> system_info =  {\
'energy_cost': 50, 'damage': 1, 'duration': 1, 'cooldown': 1, \
'repair': 0, 'shield_boost': 0, 'energy_regen': 0}
        >>> can_activate(system_name, system_info, station, active_systems, system_cooldowns)
        False

        # cистема вже активна
        >>> system_name = 'Shield Boost'
        >>> system_info =  {\
'energy_cost': 80, 'damage': 0, 'duration': 4, 'cooldown': 3,\
'repair': 0, 'shield_boost': 2, 'energy_regen': 0}
        >>> can_activate(system_name, system_info, station, active_systems, system_cooldowns)
        False

        # усе гаразд
        >>> system_name = 'Point Defense'
        >>> system_info = {\
'energy_cost': 30, 'damage': 1, 'duration': 1, 'cooldown': 0, \
'repair': 0, 'shield_boost': 0, 'energy_regen': 0}
        >>> can_activate(system_name, system_info, station, active_systems, system_cooldowns)
        True
    """

    if active_systems.get(system_name, False):
        return False

    if system_cooldowns.get(system_name, False):
        return False

    system = station['energy']
    requirements = system_info['energy_cost']
    if system < requirements:
        return False

    return True


# ====== 0 points =====
def damage_asteroids(asteroids: list[list[int]], damage: int) -> None:
    '''
    Зменшує шкоду від астероїдів на рівень `damage`.

    Функція у першу чергу зменшує шкоду від астероїда,
    який найшвидше дістанеться станції (кількість таких 
    ходів можна знайти поділивши відстань на швидкість).
    Якщо після цього ще лишається damage, то переходить до
    наступного астероїда. 

    Нічого не повертає

    Args:
        asteroids: астероїди, що наближаються
        damage: рівень шкоди, на який можна зменшити
            шкоду від астероїдів

    Returns:
        None

    >>> asteroids = [[15, 1, 2], [12, 2, 3], [18, 3, 4], [20, 1, 3]]
    >>> damage = 4
    >>> damage_asteroids(asteroids, damage)
    >>> asteroids
    [[15, 1, 2], [18, 3, 3], [20, 1, 3]]
    '''
    while damage > 0 and asteroids:
        nearest_asteroid = min(asteroids, key=lambda x: x[0]/x[1])
        ind = asteroids.index(nearest_asteroid)
        nearest_asteroid_damage = asteroids[ind][2]
        if damage >= nearest_asteroid_damage:
            asteroids.pop(ind)
        else:
            asteroids[ind][2] -= damage
        damage -= nearest_asteroid_damage


# ====== 1 point ======
def activate_system(
        system_name: str,
        system_info: dict[str, int],
        station: dict[str, int],
        asteroids: list[list[int]],
        active_systems: dict[str, int],
        system_cooldowns: dict[str, int]) -> None:
    """
    Активує захисну систему.

    Не потрібно перевірки чи систему захисту можна підключити.
    Змінює інформацію про станцію та активні системи. Нічого не повертає.

    Steps:
        - Витратити енергію для підключення нової системи захисту.
        - Якщо вона має `damage`, то знищити астероїди на цей рівень
          починаючи з того, що найшвидше дістанеться станції
        - якщо `duration` == 1 та `cooldown` > 0, то додати до словника
            систем на охолоджені
        - якщо `duration` > 1, то додати до словника активних систем
            з duration-1
        - Включити цю систему захисту та змінити інформацію про станцію
            repair: збільшити hull станції
            shield_boost: збільшити shields станції
            energy_regen: збільшити energy станції
        
    Args:
        system_name: назва захисту
        system_info: характеристики захисту
        station: характеристики станції
        asteroids: cписок астероїдів
        active_systems: активні системи захисту
        system_cooldowns: системи, що знаходяться на охолодженні

    Returns:
        None

    Example:
        >>> station = {'hull': 25, 'energy': 135, 'shields': 4}
        >>> asteroids = [[12, 2, 3], [15, 1, 2], [18, 3, 4], [20, 1, 3]]
        >>> system_cooldowns = {'Laser Array': 1}
        >>> active_systems = {'Shield Boost': 4}

        >>> system_name = 'Point Defense'
        >>> system_info = {\
'energy_cost': 30, 'damage': 1, 'duration': 1, 'cooldown': 0, \
'repair': 0, 'shield_boost': 0, 'energy_regen': 0}
        >>> activate_system(system_name, system_info, station, \
asteroids, active_systems, system_cooldowns)
        >>> station['energy']
        105
        >>> asteroids[0]
        [12, 2, 2]

        >>> system_name = 'Repair Drones'
        >>> system_info = {\
'energy_cost': 60, 'damage': 0, 'duration': 1, 'cooldown': 2,\
'repair': 3, 'shield_boost': 0, 'energy_regen': 0}
        >>> activate_system(system_name, system_info, station, \
asteroids, active_systems, system_cooldowns)
        >>> station['energy']
        45
        >>> station['hull']
        28
        >>> system_cooldowns
        {'Laser Array': 1, 'Repair Drones': 2}
    """

    damage = system_info['damage']
    energy_cost = system_info['energy_cost']
    duration = system_info['duration']
    cooldown =  system_info['cooldown']
    repair = system_info['repair']
    shield_boost = system_info['shield_boost']
    energy_regen = system_info['energy_regen']

    station['energy'] -= energy_cost
    if damage > 0:
        damage_asteroids(asteroids, damage)

    if duration == 1 and cooldown > 0:
        system_cooldowns[system_name] = cooldown
    elif duration > 1:
        active_systems[system_name] = duration-1

    if repair > 0:
        station['hull'] += repair
    if shield_boost > 0:
        station['shields'] += shield_boost
    if energy_regen > 0:
        station['energy'] += energy_regen


# ====== 1 points ======
def apply_systems(
        systems: dict[str, dict[str, int]],
        station: dict[str, int],
        asteroids: list[list[int]],
        active_systems: dict[str, int],
        system_cooldowns: dict[str, int]) -> None:
    """
    Застосовує всі активні системи.

    Для кожної активної системи:
        - Знищити астероїди на рівень damage починаючи від 
            найближчого за кількістю ходів
        - repair: збільшити hull станції
        - shield_boost: збільшити shields станції
        - energy_regen: збільшити energy станції
        - Зменшити duration на 1
        - Якщо duration=0, a cooldown >0, то додати до systems_cooldown
        - Видалити з active, якщо duration == 0

    Args:
        systems: Всі системи з характеристиками
        station: Характеристики станції
        asteroids: Список астероїдів
        active_systems: Активні системи
        system_cooldowns: системи, що знаходяться на охолодженні

    Returns:
        None

    Example:
        >>> station = {'hull': 20, 'energy': 100, 'shields': 0}
        >>> asteroids = [[12, 2, 3], [15, 1, 2], [18, 3, 4]]
        >>> active_systems = {'Shield Boost': 2}
        >>> systems = {'Shield Boost': {'energy_cost': 80, 'damage': 0, \
'duration': 4, 'cooldown': 3, 'repair': 0, 'shield_boost': 2, 'energy_regen': 0}}
        >>> system_cooldowns = {}
        >>> apply_systems(systems, station, asteroids, active_systems, system_cooldowns)
        >>> station['shields']
        2
        >>> active_systems
        {'Shield Boost': 1}
        >>> system_cooldowns
        {}
    """
    to_clean = []
    for k in active_systems:
        system = systems[k]

        if system['damage'] > 0:
            damage_asteroids(asteroids, system['damage'])
        if system['repair'] > 0:
            station['hull'] += system['repair']
        if system['shield_boost'] > 0:
            station['shields'] += system['shield_boost']
        if system['energy_regen'] > 0:
            station['energy'] += system['energy_regen']

        active_systems[k] -= 1
        if active_systems[k] == 0:
            if system['cooldown'] > 0:
                system_cooldowns[k] = system['cooldown']
            to_clean.append(k)

    for name in to_clean:
        del active_systems[name]


# ====== 1 point ======
def asteroid_impacts(asteroids: list[list[int]], station: dict[str, int]) -> None:
    """
    Обробляє удари астероїдів по станції та оновлює її потужності.

    Удар відбувається тоді, коли астероїд має відстань до станції <= 0.
    Міцність корпусу станції зменшується на рівень заподіяної шкоди.
    Щити можуть захистити корпус, але при цьому вони зменшаться на цей рівень.
    Кожен астероїд наносить шкоду, хоча б на 1, навіть якщо повний захист.
    
    Після удару астероїд знищується. Нічого не повертає.

    Args:
        asteroids: Cписок астероїдів, що складається з списку його характеристик, а
            саме `distance`, `speed`, `damage`

    Returns:
        None

    Example:
        >>> asteroids = [[0, 2, 3], [-1, 1, 5], [10, 1, 2]]
        >>> station = {'hull': 25, 'energy': 350, 'shields': 4}
        >>> asteroid_impacts(asteroids, station)
        >>> asteroids
        [[10, 1, 2]]
        >>> station['hull']
        21
        >>> station['shields']
        0

        >>> asteroids1 = [[0, 2, 2]]
        >>> station1 = {'hull': 25, 'energy': 350, 'shields': 4}
        >>> asteroid_impacts(asteroids1, station1)
        >>> asteroids1
        []
        >>> station1['hull']
        24
        >>> station1['shields']
        3
    """
    destroyed = []

    for i, (distance, _, damage) in enumerate(asteroids):
        if distance <= 0:
            absorbed = min(station['shields'], max(0, damage - 1))
            station['shields'] -= absorbed
            station['hull'] -= damage - absorbed
            destroyed.append(i)

    for i in reversed(destroyed):
        asteroids.pop(i)


# ====== 1 point ======
def player_turn(
        station: dict[str, int],
        asteroids: list[list[int]],
        system_sequence: Generator,
        active_systems: dict[str, int],
        system_cooldowns: dict[str, int]) -> str:
    """
    Виконує хід гравця - активує одну систему.

    Для цього послідовно з переліку system_sequence,
    перевіряє чи систему можна запустити, і якщо так,
    то запускає її.

    Args:
        station: Характеристики станції
        asteroids: Список астероїдів
        system_sequence: Генератор систем
        active_systems: Активні системи
        system_cooldowns: Cooldowns систем

    Returns:
        str: Опис активованої системи
            'Activated {SYSTEM} for energy cost {COST}'
          або повідомлення про неможливість
            "No system available"

    Example:
        >>> station = {'hull': 20, 'energy': 100, 'shields': 0}
        >>> asteroids = [[5, 1, 3]]
        >>> systems = {'Point Defense': {'energy_cost': 30, 'damage': 1, \
'duration': 1, 'cooldown': 0, 'repair': 0, 'shield_boost': 0, 'energy_regen': 0}}
        >>> gen = get_system(systems, sorted_by_efficiency)
        >>> active = {}
        >>> cooldowns = {}
        >>> player_turn(station, asteroids, gen, active, cooldowns)
        'Activated Point Defense for energy cost 30'
        >>> asteroids
        [[5, 1, 2]]
    """

    for name, system in system_sequence:

        if can_activate(name, system, station, active_systems, system_cooldowns):
            activate_system(name, system, station, asteroids, active_systems, system_cooldowns)
            return f'Activated {name} for energy cost {system['energy_cost']}'

    return "No system available"


# ====== 0.5 points ======
def check_game_over(asteroids: list[list[int]], station: dict[str, int]) -> tuple[bool, str]:
    """
    Перевіряє чи гра завершена.

    Returns:
        tuple[bool, str]:
            - (True, "All asteroids destroyed! Victory!") якщо всі астероїди знищені
            - (True, "Station destroyed! Game Over!") якщо hull <= 0
            - (False, "Defense continues!") якщо гра триває

    Example:
        >>> asteroids = []
        >>> station = {'hull': 10, 'energy': 50, 'shields': 0}
        >>> check_game_over(asteroids, station)
        (True, 'All asteroids destroyed! Victory!')
    """

    if len(asteroids) == 0:
        return (True, "All asteroids destroyed! Victory!")

    if station['hull'] <= 0:
        return (True, "Station destroyed! Game Over!")

    return (False, "Defense continues!")

# ====== 0 points ======
def simulate_defense(
        station: dict[str, int],
        asteroids: list[list[int]],
        systems: dict[str, dict[str, int]],
        strategy_function: Callable) -> tuple[str, list[str]]:
    """
    Симулює повний захист станції.

    Послідовність кожного ходу:
        1. Рух астероїдів (зменшити distance на speed)
        2. Удари астероїдів (якщо distance <= 0)
        3. Застосування активних систем
        4. Перевірка завершення після систем
        5. Оновлення cooldowns
        6. Активація нової системи
        7. Перевірка завершення гри після активації

    Args:
        station: Початкові характеристики станції
        asteroids: Список астероїдів
        systems: Інформація про всі системи
        strategy_function: Стратегія вибору систем

    Returns:
        tuple: (result, defense_log)
    """
    log: list[str] = []
    active_systems: dict[str, int] = {}
    system_cooldowns: dict[str, int] = {}

    turn = 1
    while True:
        log.append(f"Turn {turn}:")
        log.append(f"- Station: {station['hull']} hull, \
{station['energy']} energy, {station['shields']} shields")
        log.append(f"- Asteroids: {len(asteroids)} remaining")

        for i, asteroid in enumerate(asteroids):
            log.append(f"Asteroid {i}: distance {asteroid[0]}, \
speed {asteroid[1]}, damage {asteroid[2]}")

        for i, asteroid in enumerate(asteroids):
            asteroid[0] -= asteroid[1]

        asteroid_impacts(asteroids, station)

        if active_systems:
            for system_name, duration in list(active_systems.items()):
                log.append(f"{system_name} applies (duration: {duration})")
            apply_systems(systems, station, asteroids, active_systems, system_cooldowns)

        is_over, message = check_game_over(asteroids, station)
        if is_over:
            log.append(message)
            return message, log

        for system_name in system_cooldowns.copy():
            system_cooldowns[system_name] -= 1
            if system_cooldowns[system_name] == 0:
                del system_cooldowns[system_name]

        system_sequence = get_system(systems, strategy_function)
        activation_msg = player_turn(station, asteroids, system_sequence,
                                     active_systems, system_cooldowns)
        log.append(activation_msg)

        is_over, message = check_game_over(asteroids, station)
        if is_over:
            log.append(message)
            return message, log

        turn += 1


# ====== 1 point ======
def write_log_to_file(log: list[str], filename: str) -> None:
    """
    Записує лог гри у текстовий файл.
    
    Кожен рядок логу записується в окремий рядок файлу.

    Args:
        log: Список рядків з подіями
        filename: Назва файлу

    Returns:
        None

    Example:
        >>> log = ['Turn 1:', '- Station: 25 hull, 350 energy, 0 shields']
        >>> write_log_to_file(log, 'test.txt')
        >>> with open('test.txt', 'r', encoding='utf-8') as f:
        ...     f.read()
        'Turn 1:\\n- Station: 25 hull, 350 energy, 0 shields'
    """

    with open(filename, 'w', encoding='utf-8') as file:
        file.write('\n'.join(log))

if __name__ == "__main__":
    import doctest
    print(doctest.testmod())


    # Uncomment to run simulation:
    # station_ = {"hull": 25, "energy": 350, "shields": 0}
    # systems_ = read_game_data("game_data.txt")
    # # [distance, speed, damage]
    # asteroids_ = [[12, 2, 3], [15, 1, 2], [18, 3, 4], [20, 1, 3]]
    # print("Station: \n", station_)
    # print("Systems: \n", systems_)
    # print("Asteroids: \n", asteroids_)

    # result, log_info = simulate_defense(station_, asteroids_, systems_, sorted_by_efficiency)
    # print(result)
    # write_log_to_file(log_info, "defense_log.txt")
