'''
Script to coordinate rescue operation from aliens
'''

def read_file(file_path: str) -> dict[str, int]:
    '''
    Reads file and returns dict with name and surname as key and IQ as value

    :param file_path: str, A path to file to read

    :return: dict[str, int], A dict with name and surname as key and IQ as value

    >>> import tempfile, os
    >>> with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False,
    ...                                  encoding='utf-8') as tmp:
    ...     _ = tmp.write("#data from https://iqcertificate.org/famous-people-iq-score\\n\
Elon Musk,100\\nMark Zuckerberg,152\\nWill Smith,157")
    >>> read_file(tmp.name)
    {'Elon Musk': 100, 'Mark Zuckerberg': 152, 'Will Smith': 157}
    >>> os.remove(tmp.name)
    >>> with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False,
    ...                                  encoding='utf-8') as tmp:
    ...     _ = tmp.write("")
    >>> read_file(tmp.name)
    {}
    >>> os.remove(tmp.name)
    '''

    with open(file_path, 'r', encoding='utf-8') as file:
        data = file.read().splitlines()

    smarties = {}
    for line in data:
        if not line or line.startswith('#'):
            continue

        name, iq = line.split(',')
        smarties[name] = int(iq)

    return smarties


def rescue_people(smarties:dict[str, int], limit_iq: int) -> tuple[int, list[list]]:
    '''
    Decides order of rescue, forms list of rescued in list limited with iq_limit
    and gives number of lists and list

    :param smarties: dict[str, int], A dict with name and iq of people
    :param limit_iq: int, A limit of iq in one list

    :return: tuple[int, list[list]], tuple with number of convoys required and list of rescued

    >>> rescue_people({"Steve Jobs": 160, "Albert Einstein": 160, \
"Sir Isaac Newton": 195, "Nikola Tesla": 189}, 500)
    (2, [['Sir Isaac Newton', 'Nikola Tesla'], ['Albert Einstein', 'Steve Jobs']])
    >>> rescue_people({'Elon Musk': 100, 'Mark Zuckerberg': 152, 'Will Smith': 157}, 500)
    (1, [['Will Smith', 'Mark Zuckerberg']])
    >>> rescue_people({}, 500)
    (0, [])
    '''

    if not smarties:
        return (0, [])

    rescued_list = []
    sorted_smarties = sorted([(-v, k) for k, v in smarties.items() if 130 <= v])

    while sorted_smarties:
        convoy = []
        convoy_limit = limit_iq

        for v, k in sorted_smarties[:]:
            if abs(v) <= convoy_limit:
                convoy_limit -= abs(v)
                convoy.append(k)
                sorted_smarties.remove((v, k))

        rescued_list.append(convoy)

    return (len(rescued_list), rescued_list)

if __name__ == '__main__':
    import doctest
    print(doctest.testmod())
