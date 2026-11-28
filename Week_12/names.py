"""
Sorting script to sort name
"""

def read_file(file_path:str) -> list[tuple]:
    """
    Reads file with names and returns list of tuples contaning: number of kids and name  

    :param file_path: str, A path to the file with names

    :return: list[tuple], A list of tuple contaning: number of kids and name
    
    >>> import tempfile, os
    >>> with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False,
    ...                                  encoding='utf-8') as tmp:
    ...     _ = tmp.write("234\\nМАРКО \\t(269)\\nОЛЕКСАНДР \\t(373)\\nНІКОЛАС \\t(1)\\n")
    >>> read_file(tmp.name)
    [(269, 'МАРКО'), (373, 'ОЛЕКСАНДР'), (1, 'НІКОЛАС')]
    >>> os.remove(tmp.name)
    """
    with open(file_path, 'r', encoding='utf-8') as file:
        data = file.read().splitlines()[1:]

    names = []
    for line in data:
        if not line:
            continue

        name, number = line.split('\t')
        name, number = name.strip(), int(number.strip()[1:-1])

        names.append((number, name))

    return names


def merge(lst1:list, lst2:list, reverse: bool = False) -> list:
    """
    Merges two lists in one sorting them in process

    :param lst1: list, The first list with numbers
    :param lst2: list, The second list with numbers
    :param reverse:, Merge in descending order if True, ascending if False

    :return: list, The merged list sorted in ascending order

    >>> arr1 = [4]
    >>> arr2 = [3, 5]
    >>> merge(arr1, arr2)
    [3, 4, 5]
    >>> arr1 = [4]
    >>> arr2 = [5, 3]
    >>> merge(arr1, arr2, True)
    [5, 4, 3]
    """
    new_lst = []

    if reverse:
        while lst1 and lst2:
            if lst1[0] > lst2[0]:
                new_lst.append(lst1.pop(0))
            else:
                new_lst.append(lst2.pop(0))
    else:
        while lst1 and lst2:
            if lst1[0] < lst2[0]:
                new_lst.append(lst1.pop(0))
            else:
                new_lst.append(lst2.pop(0))

    new_lst.extend(lst1[:])
    new_lst.extend(lst2[:])

    return new_lst


def merge_sort(lst:list, reverse:bool=False) -> list:
    """
    Sorts list with merge sort

    :param lst: list, A unsorted list
    :param reverse: bool, Sort in descending order if True, ascending if False

    :return: list, A sorted list

    >>> arr = [1, 45, 67, 34, 23]
    >>> merge_sort(arr) == sorted(arr)
    True
    >>> merge_sort(arr, True) == sorted(arr, reverse=True)
    True
    """
    lenght = len(lst)

    if lenght <= 1:
        return lst

    midpoint = lenght // 2

    lst1 = merge_sort(lst[:midpoint], reverse)
    lst2 = merge_sort(lst[midpoint:], reverse)

    return merge(lst1, lst2, reverse)


def find_names(file_path: str) -> tuple[set, tuple, tuple]:
    """
    Finds 3 most popular names, unique names, most popular first letter

    :param file_path: str, A path to the file with names

    :return: tuple[set, tuple, tuple], A tuple with 3 elements, set of three most popular names;
            tuple with first element as number of unique names, second element as set of this names;
            tuple with first element is the most common first letter,
            second number of names, third number of kids

    >>> import tempfile, os
    >>> with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False,
    ...                                  encoding='utf-8') as tmp:
    ...     _ = tmp.write("2323\\nМАРКО \\t(269)\\nOЛЕКСАНДР \\t(373)\\nНІКОЛАС \\t(1)\\n")
    >>> return1, return2, return3 = find_names(tmp.name)
    >>> 'НІКОЛАС' in return1
    True
    >>> return2[0] == 1
    True
    >>> 'НІКОЛАС' in return2[1]
    True
    >>> 'O' == return3[0]
    True
    >>> 1 == return3[1]
    True
    >>> 373 == return3[2]
    True
    >>> os.remove(tmp.name)
    """

    names = read_file(file_path)

    names_popular = set(elem[1] for elem in merge_sort(names, True)[:3])

    names_desc = merge_sort(names)

    unique_names = set()

    for count, name in names_desc:
        if count != 1:
            break
        unique_names.add(name)

    names_unique = (len(unique_names), unique_names)

    previous_letter, popular_letter = None, None
    max_popularity, popularity = 0, 0
    letter_names_count, popular_names_count = 0, 0

    for count, name in names:
        if name[0] == previous_letter:
            popularity += count
            letter_names_count += 1
        else:
            if letter_names_count > popular_names_count:
                max_popularity = popularity
                popular_letter = previous_letter
                popular_names_count = letter_names_count

            previous_letter = name[0]
            popularity = count
            letter_names_count = 1

    if letter_names_count > popular_names_count:
        max_popularity = popularity
        popular_letter = previous_letter
        popular_names_count = letter_names_count

    most_common = (popular_letter, popular_names_count, max_popularity)

    return (names_popular, names_unique, most_common)


if __name__ == "__main__":
    import doctest
    print(doctest.testmod())
