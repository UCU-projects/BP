"""Robot vacuum cleaner."""


def read_file(file_name:str) -> list[list]:
    """
    Read the room from the file file_name and return it as a list of rows,
    every row is a list of cells.

    >>> read_file('room_to_clean.txt')
    [['.', '.', '.', 'D', '.', '.', 'D', 'V', '.', '.'], \
['.', '.', '.', '.', '.', 'D', 'D', '.', 'D', 'V'], \
['V', '.', 'D', '.', 'D', 'D', '.', '.', 'D', '.'], \
['.', '.', '.', 'D', 'D', '.', '.', 'D', '.', '.'], \
['.', 'D', 'V', '.', '.', 'V', 'D', '.', 'V', '.'], \
['V', '.', '.', '.', '.', '.', '.', '.', 'D', '.'], \
['.', '.', '.', 'V', '.', 'D', '.', '.', '.', '.'], \
['.', '.', '.', 'D', 'V', 'D', '.', '.', 'D', 'V'], \
['.', '.', '.', 'D', '.', 'V', '.', '.', 'D', '.'], \
['D', 'V', '.', '.', '.', '.', 'D', '.', '.', '.']]
    """
    room = []
    with open(file_name, 'r', encoding='utf-8') as file:
        for line in file:
            floor = []
            line = line.strip()

            if not line:
                continue

            for elem in line:
                floor.append(elem)

            room.append(floor)

    return room


def move(coordinates:tuple[int, int], boundry:tuple[int, int]) -> tuple[int, int]:
    """
    Moves vaccum

    >>> move((0, 0), (0, 4))
    (0, 1)
    >>> move((0, 3), (0, 4))
    (1, 3)
    >>> move((3, 3), (0, 4))
    (3, 2)
    >>> move((3, 0), (0, 4))
    (2, 0)
    """

    y, x = coordinates
    lower, upper = boundry
    last = upper - 1

    if y == lower and x < last:
        return (y, x + 1)
    if x == last and y < last:
        return (y + 1, x)
    if y == last and x > lower:
        return (y, x - 1)
    if x == lower and y > lower:
        return (y - 1, x)

    return coordinates


def change_square(room:list[list], coordinates:tuple[int, int]) -> list[list]:
    """
    Changes square accordingly

    >>> change_square([['D']], (0, 0))
    [['*']]
    >>> change_square([['V']], (0, 0))
    [['D']]
    """

    y, x = coordinates

    if room[y][x] == '.':
        room[y][x] = '*'
    elif room[y][x] == 'D':
        room[y][x] = '*'
    elif room[y][x] == 'V':
        room[y][x] = 'D'

    return room


def is_room_cleaned(room: list[list]) -> bool:
    """
    >>> is_room_cleaned([['.']])
    True
    """
    return not any('D' in row or 'V' in row for row in room)


def clean(room:list[list]) -> list[tuple]:
    """
    Return the path of the robot cleaning the room (see the algorithm
    in the statement).

    >>> clean([['.']])
    []
    >>> clean([['.', 'D'], ['.', 'D']])
    [(0, 0), (0, 1), (1, 1), (1, 0), (0, 0)]
    >>> clean([['.', 'V'], ['.', 'D']])
    [(0, 0), (0, 1), (0, 0), (0, 1), (1, 1), (1, 0), (0, 0)]
    >>> clean([['.', '.'], ['D', 'V']])
    [(0, 0), (0, 1), (1, 1), (0, 1), (1, 1), (1, 0), (0, 0)]
    >>> clean([['V', '.'], ['.', 'D']])
    [(0, 0), (0, 0), (0, 1), (1, 1), (1, 0), (0, 0)]
    >>> clean([['.', '.', '.'], ['.', 'V', '.'], ['.', '.', '.']])
    [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (1, 0), \
(0, 0), (1, 1), (0, 0), (1, 1), (0, 0)]
    >>> clean([['D', 'V', '.', '.'], ['D', '.', 'D', 'V'], \
['.', '.', 'D', '.'], ['.', 'D', '.', '.']])
    [(0, 0), (0, 1), (0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (0, 3), (1, 3), \
(2, 3), (3, 3), (3, 2), (3, 1), (3, 0), (2, 0), (1, 0), (0, 0), (1, 1), \
(1, 2), (2, 2), (2, 1), (1, 1), (0, 0)]
    >>> clean(read_file('room_to_clean.txt'))[:12]
    [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (0, 6), \
(0, 7), (0, 8), (0, 9)]
    >>> len(clean(read_file('room_to_clean.txt')))
    133
    """

    if is_room_cleaned(room):
        return []
    instructions = []
    lower, upper = 0, len(room)

    while not is_room_cleaned(room) and lower < upper:
        start = (lower, lower)
        pos = start
        prev = (lower - 1, lower - 1) if lower > 0 else start

        instructions.append(pos)
        change_square(room, pos)
        if room[pos[0]][pos[1]] == 'D':
            if lower > 0:
                instructions.append(prev)
            instructions.append(pos)
            change_square(room, pos)

        if upper - lower > 1:
            while True:
                prev = pos
                pos = move(pos, (lower, upper))
                instructions.append(pos)
                if pos == start:
                    break
                change_square(room, pos)
                if room[pos[0]][pos[1]] == 'D':
                    instructions.append(prev)
                    instructions.append(pos)
                    change_square(room, pos)

        if is_room_cleaned(room):
            break

        lower += 1
        upper -= 1

    while instructions[-1] != (0, 0):
        lower -= 1
        instructions.append((lower, lower))

    return instructions

if __name__ == '__main__':
    import doctest
    print(doctest.testmod())
