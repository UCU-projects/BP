"""
Wizard Battle Simulator
Симуляція магічної битви між чарівником та босом
Розробіть тіла усіх функцій нижче.
Функція simulate_battle вже розроблена.
Її не потрібно змінювати.
Для прикладу гри, дивіться файл results_correct.txt
"""

from typing import Generator


# ====== 2 points ======
def read_spells(filepath: str) -> dict[str, dict[str, int]]:
    """
    Зчитує інформацію про закляття з файлу.

    Закляття завжди мають характеристики, що перелічені нижче.

    Args:
        filepath: Шлях до файлу з закляттями

    Returns:
        dict: Словник, де ключ - назва закляття, значення - словник з параметрами:
            - mana_cost (int): вартість у мані
            - damage (int): шкода
            - heal (int): лікування
            - timer (int): тривалість ефекту
            - armor (int): додаткова броня
            - mana_gain (int): відновлення мани

    File format (CSV):
        spell_name,mana_cost,damage,heal,timer,armor,mana_gain

    Example:
        >>> spells = read_spells('spells.txt')
        >>> spells['Magic Missile']['mana_cost']
        53
        >>> spells['Shield'] == {\
'mana_cost': 113, 'damage': 0, 'heal': 0, 'timer': 6, 'armor': 7, 'mana_gain': 0}
        True
    """
    spells = {}
    with open(filepath, 'r', encoding='utf-8') as file:
        names = file.readline().strip().split(',')[1:]
        for line in file:
            line = line.strip()
            if not line:
                continue
            stats = line.split(',')
            name = stats[0]
            stats = stats[1:]

            paired = zip(names, stats)
            inner_dict = {var: int(stat) for var, stat in paired}

            spells[name] = inner_dict

    return spells


# ====== 1 point ======
def sorted_by_efficiency(spells: dict[str, dict[str, int]]) -> list[str]:
    """
    Впорядковує закляття за спаданням їхньої ефективності.

    Ефективність закляття визначається як:
    Efficiency = ((damage+heal+armor)*timer + max(mana_gain-mana_cost, 0))/mana_cost

    Args:
        spells: Словник з інформацією про всі доступні закляття, де
            ключ — назва закляття, а значення — словник з параметрами:
            mana_cost, damage, heal, timer, armor, mana_gain

    Returns:
        list[str]: Список назв заклять, відсортованих за спаданням
            ефективності (найефективніше закляття — перше)

    Example:
        >>> spells = {\
    'Magic Missile': \
        {'mana_cost': 153, 'damage': 4, 'heal': 0, 'timer': 1, 'armor': 0, 'mana_gain': 0},\
    'Drain': \
        {'mana_cost': 73, 'damage': 2, 'heal': 2, 'timer': 1, 'armor': 0, 'mana_gain': 0},\
    'Shield': \
        {'mana_cost': 113, 'damage': 0, 'heal': 0, 'timer': 6, 'armor': 7, 'mana_gain': 0}}
        >>> sorted_by_efficiency(spells)
        ['Shield', 'Drain', 'Magic Missile']
    """
    spell_list = []

    for k, v in spells.items():
        damage = v['damage']
        heal = v['heal']
        armor = v['armor']
        timer = v['timer']
        mana_gain = v['mana_gain']
        mana_cost = v['mana_cost']

        value = ((damage+heal+armor)*timer + max(mana_gain-mana_cost, 0))/mana_cost
        spell_list.append((k, value))

    spell_list = [name for name, _ in sorted(spell_list, key=lambda item: (-item[1], item[0]))]

    return spell_list


# ===== (optional) additional 2 points =====
def sorted_by_new_efficiency(spells: dict[str, dict[str, int]]) -> list[str]:
    """
    Це не обовʼязкова функція до розробки. Якщо Ви розробите цю додаткову функцію,
    і вона буде швидше вести чарівника до перемоги (у середньому на різних вхідних даних)
    ніж sorted_by_efficiency, то отримаєте 2 додаткових бали.

    Впорядковує закляття за спаданням їхньої ефективності.

    Ефективність закляття визначається як:
     Efficiency = ((damage+heal+armor)*timer + max(mana_gain*timer-mana_cost, 0))/mana_cost
    ...

    Args:
        spells: Словник з інформацією про всі доступні закляття, де
            ключ — назва закляття, а значення — словник з параметрами:
            mana_cost, damage, heal, timer, armor, mana_gain

    Returns:
        list[str]: Список назв заклять, відсортованих за спаданням
            ефективності (найефективніше закляття — перше)
    """
    spell_list = []
    
    for k, v in spells.items():
        damage = v['damage']
        heal = v['heal']
        armor = v['armor']
        timer = v['timer']
        mana_gain = v['mana_gain']
        mana_cost = v['mana_cost']

        value = ((damage+heal+armor)*timer + max(mana_gain*timer-mana_cost, 0))/mana_cost
        spell_list.append((k, value))

    spell_list = [name for name, _ in sorted(spell_list, key=lambda item: (-item[1], item[0]))]

    return spell_list


# ====== 1 point ======
def get_spell(spells: dict[str, dict[str, int]], strategy_function: callable):
    """
    Генерує послідовність заклять для використання у битві згідно обраної стратегії.

    Функція є генератором. Вона не обирає закляття самостійно, а використовує
    передану функцію `strategy_function`, яка визначає порядок застосування
    заклять. Стратегія отримує словник `spells` і повертає список назв
    заклять у бажаному порядку.

    На основі цього списку генератор послідовно повертає пари
    `(spell_name, spell_info)`.

    Args:
        spells: Словник з інформацією про всі доступні закляття
        strategy_function: Функція-стратегія, яка приймає `spells` і повертає
            список назв заклять (`list[str]`) у порядку їх пріоритету

    Yields:
        tuple[str, dict[str, int]]: Пару `(spell_name, spell_info)` для кожного
            закляття згідно заданого порядку

    Notes:
        - Генератор не перевіряє, чи можна виконати закляття
          (ця перевірка виконується окремо)
        - Якщо всі закляття вичерпано, генератор завершує роботу
          і виникає виключення `StopIteration`

    Example:
        >>> spells = {\
'Magic Missile': \
    {'mana_cost': 153, 'damage': 4, 'heal': 0, 'timer': 1, 'armor': 0, 'mana_gain': 0},\
'Drain': \
    {'mana_cost': 73, 'damage': 2, 'heal': 2, 'timer': 1, 'armor': 0, 'mana_gain': 0},\
'Shield': \
    {'mana_cost': 113, 'damage': 0, 'heal': 0, 'timer': 6, 'armor': 7, 'mana_gain': 0}}
        >>> spells = get_spell(spells, sorted_by_efficiency)
        >>> next(spells)
        ('Shield', \
{'mana_cost': 113, 'damage': 0, 'heal': 0, 'timer': 6, 'armor': 7, 'mana_gain': 0})
        >>> next(spells)
        ('Drain', \
{'mana_cost': 73, 'damage': 2, 'heal': 2, 'timer': 1, 'armor': 0, 'mana_gain': 0})
        >>> next(spells)
        ('Magic Missile', \
{'mana_cost': 153, 'damage': 4, 'heal': 0, 'timer': 1, 'armor': 0, 'mana_gain': 0})
        >>> try:
        ...    next(spells)
        ... except StopIteration:
        ...    print('Generator is empty')
        Generator is empty
    """

    for name in strategy_function(spells):
        yield (name, spells[name])


# ====== 0.5 points ======
def is_possible_cast_spell(
        spell_name: str,
        spell_info: dict[str, int],
        wizard: dict[str, int],
        active_effects: dict[str, int]) -> bool:
    """
    Перевіряє чи можна виконати закляття чарівника.

    Закляття можна виконати, якщо:
    - вистачає ман для цього закляття
    - якщо закляття є ефектом (тобто timer>1), то цей ефект повинен бути неактивним

    Args:
        spell_name: Назва закляття
        spell_info: Інформація про закляття з read_spells
        wizard: Характеристики чарівника
        active_effects: Активні ефекти

    Returns:
        bool: True якщо закляття можна виконати, False якщо ні

    Example:
        >>> wizard = {'hp': 10, 'mana': 200, 'armor': 0}
        >>> active_effects = {'Poison': 1}

        # не вистачить ман, оскільки ефект починає діяти 
        # тільки після того, як його промовили
        >>> spell_name = 'Recharge'
        >>> spell_info = {\
'mana_cost': 229, 'damage': 0, 'heal': 0, 'timer': 5, 'armor': 0, 'mana_gain': 101}
        >>> is_possible_cast_spell(spell_name, spell_info, wizard, active_effects)
        False

        # такий ефект вже діє
        >>> spell_name = 'Poison'
        >>> spell_info = {\
'mana_cost': 173, 'damage': 3, 'heal': 0, 'timer': 6, 'armor': 0, 'mana_gain': 0}
        >>> is_possible_cast_spell(spell_name, spell_info, wizard, active_effects)
        False

        # усе гаразд
        >>> spell_name = 'Shield'
        >>> spell_info = {\
'mana_cost': 113, 'damage': 0, 'heal': 0, 'timer': 6, 'armor': 7, 'mana_gain': 0}
        >>> is_possible_cast_spell(spell_name, spell_info, wizard, active_effects)
        True
    """

    if active_effects.get(spell_name, False):
        return False

    wiz_mana = wizard['mana']
    spell_mana = spell_info['mana_cost']
    if wiz_mana < spell_mana:
        return False

    return True


# ====== 1 point ======
def cast_spell(
        spell_name: str,
        spell_info: dict[str, int],
        wizard: dict[str, int],
        boss: dict[str, int],
        active_effects: dict[str, int]) -> None:
    """
    Виконує закляття чарівника.

    Не потрібна перевірка чи закляття можна виконати.
    Змінює інформацію про чарівника, боса та активні ефекти. Нічого не повертає.

    Steps:
        - Витратити ману на проголошення закляття
        - Для миттєвих заклять (timer=1): застосувати закляття одразу:
            damage (у боса втрачаються HP),
            heal (у чарівника поповнюються HP),
            armor (у чарівника збільшується броня),
            mana_gain (у чарівника збільшується мана)
        - Для ефектів (timer>1): додати до active_effects

    Args:
        spell_name: Назва закляття
        spell_info: Інформація про закляття з read_spells
        wizard: Характеристики чарівника
        boss: Характеристики боса
        active_effects: Активні ефекти

    Returns:
        None

    Example:
        >>> wizard1 = {'hp': 10, 'mana': 250, 'armor': 0}
        >>> boss1 = {'hp': 14, 'damage': 8}
        >>> active_effects = {}
        >>> spell_name = 'Magic Missile'
        >>> spell_info = {\
'mana_cost': 53, 'damage': 4, 'heal': 0, 'timer': 1, 'armor': 0, 'mana_gain': 0}
        >>> cast_spell(spell_name, spell_info, wizard1, boss1, active_effects)
        >>> wizard1['mana']
        197
        >>> boss1['hp']
        10
        >>> active_effects
        {}

        >>> wizard2 = {'hp': 10, 'mana': 250, 'armor': 0}
        >>> boss2 = {'hp': 14, 'damage': 8}
        >>> active_effects = {}
        >>> spell_name = 'Recharge'
        >>> spell_info = {\
'mana_cost': 229, 'damage': 0, 'heal': 0, 'timer': 5, 'armor': 0, 'mana_gain': 101}
        >>> cast_spell(spell_name, spell_info, wizard2, boss2, active_effects)
        >>> wizard2['mana']
        21
        >>> active_effects
        {'Recharge': 5}
    """

    timer =  spell_info['timer']
    damage =  spell_info['damage']
    heal =  spell_info['heal']
    armor = spell_info['armor']
    mana_gain = spell_info['mana_gain']
    mana_cost = spell_info['mana_cost']

    wizard['mana'] -= mana_cost

    if timer > 1:
        active_effects[spell_name] = timer
    else:
        if damage > 0:
            boss['hp'] -= damage

        if heal > 0:
            wizard['hp'] += heal

        if armor > 0:
            wizard['armor'] += armor

        if mana_gain > 0:
            wizard['mana'] += mana_gain


# ====== 1.5 points ======
def apply_effects(
        wizard: dict[str, int],
        boss: dict[str, int],
        active_effects: dict[str, int],
        spells: dict[str, dict[str, int]]) -> None:
    """
    Застосовує всі активні ефекти на початку ходу.
    
    Оновлює інформацію для чарівника, боса та активні ефекти. Нічого не повертає.
    Не потрібно робити перевірки для ефектів, вони вже промовлені і тепер виконують свою дію.

    Ефекти:
        - Ефекти впливають тільки на:
            damage (у боса втрачаються HP),
            heal (у чарівника поповнюються HP),
            armor (у чарівника збільшується броня),
            mana_gain (у чарівника збільшується мана)
        - Після застосування timer активного ефекта зменшується на 1
        - Активні ефекти з timer=0 видаляються

    Args:
        wizard: Словник з характеристиками чарівника {'hp': int, 'mana': int, 'armor': int}
        boss: Словник з характеристиками боса {'hp': int, 'damage': int}
        active_effects: Словник активних ефектів {spell_name: timer}
        spells: Словник з інформацією про всі доступні закляття

    Returns:
        None

    Example:
        >>> wizard = {'hp': 10, 'mana': 122, 'armor': 0}
        >>> boss = {'hp': 14, 'damage': 8}
        >>> active_effects = {'Recharge': 5, 'Poison': 1}
        >>> spells = {\
'Poison': \
{'mana_cost': 173, 'damage': 3, 'heal': 0, 'timer': 6, 'armor': 0, 'mana_gain': 0}, \
'Recharge': \
{'mana_cost': 229, 'damage': 0, 'heal': 0, 'timer': 5, 'armor': 0, 'mana_gain': 101}}
        >>> apply_effects(wizard, boss, active_effects, spells)
        >>> wizard['mana']
        223
        >>> active_effects['Recharge']
        4
        >>> 'Poison' in active_effects
        False
        >>> boss['hp']
        11
    """

    to_remove = []

    for k in active_effects:
        spell = spells[k]
        mana_gain = spell['mana_gain']
        damage =  spell['damage']
        heal =  spell['heal']
        armor = spell['armor']

        if damage > 0:
            boss['hp'] -= damage

        if heal > 0:
            wizard['hp'] += heal

        if armor > 0:
            wizard['armor'] += armor

        if mana_gain > 0:
            wizard['mana'] += mana_gain

        active_effects[k] -= 1

        if active_effects[k] == 0:
            to_remove.append(k)

    for effect in to_remove:
        del active_effects[effect]


# ====== 0.5 points ======
def boss_attack(wizard: dict[str, int], boss: dict[str, int]) -> str:
    """
    Виконує атаку боса.

    Оновлює характеристики чарівника. Повертає опис дії, що відбулася.

    Хід боса:
        - зменшує `hp` чарівника на рівень `damage` боса з урахуванням `armor`
        - мінімальна шкода має бути 1
        - зменшує `armor` чарівника, якщо він зменшив damage

    Args:
        wizard: Характеристики чарівника
        boss: Характеристики боса

    Returns:
        str: 'Boss attacks for {boss_damage} damage'

    Example:
        >>> wizard = {'hp': 10, 'mana': 250, 'armor': 8}
        >>> boss = {'hp': 14, 'damage': 8}
        >>> boss_attack(wizard, boss)
        'Boss attacks for 1 damage'
        >>> wizard['hp']
        9
        >>> wizard['armor']
        1
        >>> boss_attack(wizard, boss)
        'Boss attacks for 7 damage'
        >>> wizard['hp']
        2
        >>> wizard['armor']
        0
    """

    damage =  boss['damage']
    hp = wizard['hp']
    armor =  wizard['armor']

    absorbed = min(armor, max(1, damage - 1))

    wizard['armor'] -= absorbed
    wizard['hp'] -= damage - absorbed

    return f'Boss attacks for {hp-wizard['hp']} damage'


# ====== 1 points ======
def wizard_cast(
        wizard: dict[str, int],
        boss: dict[str, int],
        spell_sequence: Generator,
        active_effects: dict[str, int]) -> str:
    """
    Виконує проголошення закляття чарівником.

    Оновлює характеристики чарівника та боса.
    Повертає опис дії, що відбулася.

    Чарівник проголошує (виконує) наступне
    закляття з відповідного переліку `spell_sequence`,
    якщо його можливо виконати. Якщо ні,то переходить до
    наступного з цього ж переліку.

    Args:
        wizard: Характеристики чарівника
        boss: Характеристики боса
        spell_sequence: Перелік наступних заклять, що планує промовляти чарівник
        active_effects: Активні ефекти

    Returns:
        str: 'Wizard casts {spell_name} with cost {mana_cost}'
            якщо чарівник може проголосити закляття,
            або "Wizard can't cast a spell", якщо ні

    Example:
        >>> spells = {\
'Magic Missile': {\
'mana_cost': 53, 'damage': 4, 'heal': 0, 'timer': 1, 'armor': 0, 'mana_gain': 0}, \
'Shield': {\
'mana_cost': 113, 'damage': 0, 'heal': 0, 'timer': 6, 'armor': 7, 'mana_gain': 0}}
        >>> spell_sequence = ((spell_name, spell_info) for spell_name, spell_info in spells.items())
        >>> active_effects = {'Shield': 6}
        >>> wizard = {'hp': 10, 'mana': 253, 'armor': 7}
        >>> boss = {'hp': 14, 'damage': 8}
        >>> wizard_cast(wizard, boss, spell_sequence, active_effects)
        'Wizard casts Magic Missile with cost 53'
        >>> boss['hp']
        10
        >>> wizard['mana']
        200
    """
    for name, info in spell_sequence:
        if is_possible_cast_spell(name, info, wizard, active_effects):
            cast_spell(name, info, wizard, boss, active_effects)
            return f'Wizard casts {name} with cost {info['mana_cost']}'

    return "Wizard can't cast a spell"


# ====== 0.5 points ======
def check_win(wizard: dict[str, int], boss: dict[str, int]) -> tuple[bool, str]:
    """
    Перевіряє, чи завершилась битва (hp <= 0 у чарівника або боса), і визначає її результат.

    Args:
        wizard: Словник з характеристиками чарівника
        boss: Словник з характеристиками боса

    Returns:
        tuple[bool, str]:
            - bool: True, якщо битва завершена; False, якщо битва триває
            - str: Текстове повідомлення з результатом перевірки

    Example:
        >>> wizard = {'hp': 10, 'mana': 250, 'armor': 0}
        >>> boss = {'hp': 0, 'damage': 8}
        >>> check_win(wizard, boss)
        (True, 'Boss dies! Wizard wins!')

        >>> wizard = {'hp': -1, 'mana': 50, 'armor': 0}
        >>> boss = {'hp': 5, 'damage': 8}
        >>> check_win(wizard, boss)
        (True, 'Wizard dies! Boss wins!')

        >>> wizard = {'hp': 3, 'mana': 20, 'armor': 0}
        >>> boss = {'hp': 7, 'damage': 8}
        >>> check_win(wizard, boss)
        (False, 'Battle continues!')
    """

    if boss['hp'] <= 0:
        return (True, 'Boss dies! Wizard wins!')

    if wizard['hp'] <= 0:
        return (True, 'Wizard dies! Boss wins!')

    return (False, 'Battle continues!')


# ====== 0 points ======
def simulate_battle(
        wizard: dict[str, int],
        boss: dict[str, int],
        spells: dict[str, dict[str, int]],
        strategy_function: callable) -> tuple[str, list[str]]:
    """
    Симулює повну битву згідно послідовності закляттів.

    Як відбувається битва:
        1. Хід чарівника: 
            застосувати ефекти -> 
            перевірити чи вистачає ман на закляття -> 
            виголосити закляття -> 
            перевірити чи бос живий
        2. Хід боса: 
            застосувати ефекти -> 
            перевірити чи бос живий ->
            бос атакує -> 
            перевірити чи чарівник живий
        3. Повторити поки обидва гравця живі

    Args:
        wizard: Початкові характеристики чарівника
        boss: Початкові характеристики боса
        spells: Інформація про всі закляття
        strategy_function: Стратегія обрання заклинань
        
    Returns:
        tuple: (result, battle_log)
            - result (str): 'Wizard wins', 'Boss wins', 'Game continues'
            - battle_log (list[str]): Список подій битви

    Example:
        >>> wizard = {'hp': 10, 'mana': 350, 'armor': 0}
        >>> boss = {'hp': 13, 'damage': 8}
        >>> spells = read_spells('spells.txt')
        >>> result, log = simulate_battle(wizard, boss, spells, sorted_by_efficiency)
        >>> result
        'Boss dies! Wizard wins!'
        >>> len(log)
        42
    """
    log: list[str] = []
    active_effects: dict[str, int] = {}

    turn = 1
    while True:
        log.append(f"Turn {turn} ({'Wizard' if turn%2 else 'Boss'}):")
        log.append(f'- Wizard has {wizard["hp"]} HP, \
{wizard["mana"]} mana, {wizard["armor"]} armor')
        log.append(f'- Boss has {boss["hp"]} HP')

        # Застосувати ефекти (якщо є)
        if active_effects:
            for effect, timer in active_effects.items():
                log.append(f'{effect} effect applies; its timer is now {timer-1}')
            apply_effects(wizard, boss, active_effects, spells)

            log.append(f'- Wizard has {wizard["hp"]} HP, \
{wizard["mana"]} mana, {wizard["armor"]} armor')
            log.append(f'- Boss has {boss["hp"]} HP')

        # Перевірка перемоги після ефектів
        is_win, message = check_win(wizard, boss)
        if is_win:
            log.append(message)
            return message, log

        if turn % 2:
            # непарний хід чарівника
            spell_sequence = get_spell(spells, strategy_function)
            message = wizard_cast(wizard, boss, spell_sequence, active_effects)
            log.append(message)
        else:
            # зробити хід босом
            message = boss_attack(wizard, boss)
            log.append(message)

        # Перевірка перемоги після ходу
        status, message = check_win(wizard, boss)
        if status:
            log.append(message)
            return message, log

        turn += 1


# ====== 1 point ======
def write_log_to_file(log: list[str], filename: str) -> None:
    """
    Записує журнал битви у файл.

    Кожен елемент списку `log` записується в окремий рядок файлу.
    Якщо файл з таким ім'ям вже існує, він буде перезаписаний.

    Args:
        log: Список рядків з подіями битви
        filename: Назва файлу для запису

    Returns:
        None

    Example:
        >>> log = ['Turn 1 (Wizard):', '- Wizard has 10 HP, 350 mana, 0 armor',\
'- Boss has 14 HP', 'Wizard casts Shield with cost 113']
        >>> write_log_to_file(log, 'test_log.txt')
        >>> with open('test_log.txt', 'r', encoding='utf-8') as f:
        ...     f.read()
        'Turn 1 (Wizard):\\n- Wizard has 10 HP, 350 mana, 0 armor\\n\
- Boss has 14 HP\\nWizard casts Shield with cost 113'
    """

    with open(filename, 'w', encoding='utf-8') as file:
        file.write('\n'.join(log))

if __name__ == "__main__":
    import doctest
    print(doctest.testmod())

    # Uncomment to run simulation:
    wizard_ = {"hp": 10, "mana": 350, "armor": 0}
    boss_ = {"hp": 20, "damage": 8}
    print("wizard:\n", wizard_)
    print("Boss:\n", boss_)
    spells_ = read_spells("spells.txt")
    print("Spells:\n", spells_)
    result, log_info = simulate_battle(wizard_, boss_, spells_, sorted_by_new_efficiency)
    print(result)
    write_log_to_file(log_info, "results.txt")
