
'''
Script for finding seat in a train to Arrakis 
'''

def binary_search(boundaries: tuple[int, int], direction: str) -> tuple[int, int]:
    """
    Corrects boundaries according to new ones according to direction

    :param boundaries: tuple[int, int], A tuple containg lower and upper boundry of search
    :param direction: str, A string with one character to know how to form new boundry

    :return: return, tuple[int, int], A tuple with updated boundaries
    >>> boundaries = (0, 1024)
    >>> binary_search(boundaries, 'r')
    (512, 1024)
    >>> boundaries = (4, 5)
    >>> binary_search(boundaries, 'r')
    (4, 5)
    """

    mid_point = (boundaries[1] + boundaries[0]) // 2

    if direction == 'r':
        boundaries = (mid_point, boundaries[1])
    else:
        boundaries = (boundaries[0], mid_point)

    return boundaries


def transform_ticket(ticket: str) -> tuple[int] | None:
    '''
    Find place in train with ticket or return None if it doesn't exist

    :param ticket: str, A string with instruction to seat

    :return: tuple[int], A tuple with car place, compartment and seat
    
    >>> transform_ticket("ГГХГХХГЛЛП")
    (3, 7, 2)
    >>> transform_ticket("ГГХГХХЛЛГП")
    >>> transform_ticket("Вагон 7, місце 3")
    '''

    if not isinstance(ticket, str) or len(ticket) != 10:
        return None

    for char in ticket[:7]:
        if char not in ('Г', 'Х'):
            return None

    for char in ticket[7:]:
        if char not in ('Л', 'П'):
            return None

    boundaries = (0, 1024)

    car_place = 0
    compartment_place = 0
    seat = 0

    for i, char in enumerate(ticket):
        if char in ('Г', 'Л'):
            boundaries = binary_search(boundaries, 'l')
        elif char in ('Х', 'П'):
            boundaries = binary_search(boundaries, 'r')

        if i == 3:
            car_place = boundaries[1] // 64
        elif i == 6:
            compartment_place = ((boundaries[0] // 8) % 8) + 1
        elif i == 9:
            seat = (boundaries[0] % 8) + 1

    return (car_place, compartment_place, seat)


if __name__ == '__main__':
    import doctest
    print(doctest.testmod())
