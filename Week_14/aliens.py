"""
Escape from the alien ship.
"""


def read_file(filename: str) -> dict[tuple[int, int], str]:
    """
    Read the map of the corridor from the file filename and return
    a dictionary {(row, column): symbol}. Rows and columns are numbered
    from 0, the newline symbol is not a part of the map.

    >>> alien_map = read_file('map_example.txt')
    >>> alien_map[(4, 0)], alien_map[(4, 13)], alien_map[(1, 4)]
    ('S', 'E', '@')
    >>> len(alien_map)
    84
    """
    mapa = {}
    with open(filename, 'r', encoding='utf-8') as file:
        for y, line in enumerate(file):
            for x, char in enumerate(line.strip()):
                mapa[(y, x)] = char

    return mapa

def get_aliens(alien_map: dict[tuple[int, int], str]) -> list[tuple]:
    """
    Gets aliens from dict

    >>> get_aliens(read_file('map_example.txt'))
    [(2, 4), (1, 4), (4, 8), (3, 8), (1, 8)]
    """
    aliens = []
    for k, v in alien_map.items():
        if v == '@':
            aliens.append(k)

    aliens.sort(key=lambda item: (item[1], -item[0]))
    return aliens

def nearest_free_y(alien_map: dict[tuple[int, int], str], py: int, px: int) -> int:
    """
    >>> alien_map = read_file('map_example.txt')
    >>> nearest_free_y(alien_map, 4, 0)
    4
    """
    free_rows = [
        y for (y, x), val in alien_map.items()
        if x == px and val not in ('#', 'X', '@')
    ]
    return min(free_rows, key=lambda y: (abs(y - py), -y))


def move(alien_map: dict[tuple[int, int], str],
        pos_alien:tuple[int, int],
        pos_player:tuple[int, int]
        ) -> tuple[dict[tuple[int, int], str], list[tuple]]:
    """
    Moves player to position
    >>> alien_map = read_file('map_example.txt')
    >>> alien_map[(4, 0)] = 'O'
    >>> move(alien_map, (2, 4), (4, 0))
    ({(0, 0): '#', (0, 1): '#', (0, 2): '#', (0, 3): '#', \
(0, 4): '#', (0, 5): '#', (0, 6): '#', (0, 7): '#', \
(0, 8): '#', (0, 9): '#', (0, 10): '#', (0, 11): '#', \
(0, 12): '#', (0, 13): '#', (1, 0): '#', (1, 1): '.', \
(1, 2): '.', (1, 3): '.', (1, 4): '@', (1, 5): '.', \
(1, 6): '.', (1, 7): '.', (1, 8): '@', (1, 9): '.', \
(1, 10): '.', (1, 11): '.', (1, 12): '.', (1, 13): '#', \
(2, 0): '#', (2, 1): '.', (2, 2): '.', (2, 3): 'O', \
(2, 4): 'X', (2, 5): '.', (2, 6): '.', (2, 7): '.', \
(2, 8): '.', (2, 9): '.', (2, 10): '.', (2, 11): '.', \
(2, 12): '.', (2, 13): '#', (3, 0): '#', (3, 1): '.', \
(3, 2): '.', (3, 3): 'O', (3, 4): '.', (3, 5): '.', \
(3, 6): '.', (3, 7): '.', (3, 8): '@', (3, 9): '.', \
(3, 10): '.', (3, 11): '.', (3, 12): '.', (3, 13): '#', \
(4, 0): 'O', (4, 1): 'O', (4, 2): 'O', (4, 3): 'O', \
(4, 4): '.', (4, 5): '.', (4, 6): '.', (4, 7): '.', \
(4, 8): '@', (4, 9): '.', (4, 10): '.', (4, 11): '.', \
(4, 12): '.', (4, 13): 'E', (5, 0): '#', (5, 1): '#', \
(5, 2): '#', (5, 3): '#', (5, 4): '#', (5, 5): '#', \
(5, 6): '#', (5, 7): '#', (5, 8): '#', (5, 9): '#', \
(5, 10): '#', (5, 11): '#', (5, 12): '#', (5, 13): '#'}, \
[(4, 1), (4, 2), (4, 3), (3, 3), (2, 3)])
    """

    path = []
    py, px = pos_player
    ay, ax = pos_alien

    while px < ax - 1:
        if alien_map[(py, px + 1)] in ('#', 'X'):
            target_y = nearest_free_y(alien_map, py, px + 1)
            step = 1 if target_y > py else -1
            while py != target_y:
                py += step
                path.append((py, px))
                alien_map[(py, px)] = 'O'

        px += 1
        path.append((py, px))
        alien_map[(py, px)] = 'O'

    if ay != py:
        step = 1 if ay > py else -1
        while py != ay:
            py += step
            path.append((py, px))
            alien_map[(py, px)] = 'O'

    alien_map[pos_alien] = 'X'
    return (alien_map, path)


def write_win_map(alien_map: dict[tuple[int, int], str],
                  filename: str) -> list[tuple[int, int]]:
    """
    Find the path from S to E according to the rules, write the map with
    the path to the file filename and return the path as a list of
    coordinates in the order of passing (from S to E inclusive).
    In the file every cell of the path is 'O', every killed monster is 'X',
    all other symbols stay the same.

    >>> path = write_win_map(read_file('map_example.txt'), 'map_example_out.txt')
    >>> path[:8]
    [(4, 0), (4, 1), (4, 2), (4, 3), (3, 3), (2, 3), (1, 3), (2, 3)]
    >>> path[-5:]
    [(4, 9), (4, 10), (4, 11), (4, 12), (4, 13)]
    >>> with open('map_example_out.txt', encoding='utf-8') as file:
    ...     print(file.read())
    ##############
    #..OX..OX....#
    #..OX..OOO...#
    #..OOOOOXO...#
    OOOO...OXOOOOO
    ##############
    """
    start = next(k for k, v in alien_map.items() if v == 'S')
    end = next(k for k, v in alien_map.items() if v == 'E')

    py, px = start
    alien_map[(py, px)] = 'O'
    result = [(py, px)]

    aliens = get_aliens(alien_map)

    for alien in aliens:
        alien_map[start] = 'O'
        alien_map, path = move(alien_map, alien, start)
        result.extend(path)
        start = path[-1]


    py, px = start
    ey, ex = end

    if px < ex and alien_map[(py, px + 1)] in ('#', 'X'):
        target_y = nearest_free_y(alien_map, py, px + 1)
        step = 1 if target_y > py else -1
        while py != target_y:
            py += step
            alien_map[(py, px)] = 'O'
            result.append((py, px))
        for _ in range(min(2, ex - px)):
            px += 1
            alien_map[(py, px)] = 'O'
            result.append((py, px))

    if py != ey:
        step = 1 if ey > py else -1
        while py != ey:
            py += step
            alien_map[(py, px)] = 'O'
            result.append((py, px))
            if path:
                start = path[-1]

    while px < ex:
        px += 1
        alien_map[(py, px)] = 'O'
        result.append((py, px))

    max_y = max(y for y, _ in alien_map)
    max_x = max(x for _, x in alien_map)

    lines = [
        ''.join(alien_map[(y, x)] for x in range(max_x + 1))
        for y in range(max_y + 1)
    ]
    with open(filename, 'w', encoding='utf-8') as file:
        file.write('\n'.join(lines))

    return result

if __name__ == '__main__':
    import doctest
    print(doctest.testmod())
