'''
Sortting algorithms
'''

def linear_search(lst:list, el:int) -> int:
    '''
    Searches element via linear search

    :param lst: list, A list
    :param el: int, A searched elemenet

    :return: int, An index of searched element or -1 if it doesn't exists
    >>> arr = [1, 2, 3, 5, 5]
    >>> linear_search(arr, 5) == arr.index(5)
    True
    >>> linear_search(arr, 23)
    -1
    '''
    for i, v in enumerate(lst):
        if v == el:
            return i

    return -1


def binary_search(lst: list, el: int, low: int = 0, high: int | None = None) -> int:
    '''
    Searches element via binary search

    :param lst: list, A sorted list
    :param el: int, A searched element
    :param low: int, Lower index bound of search
    :param high: int | None, Upper index bound of search

    :return: int, An index of searched element or -1 if it doesn't exist

    >>> arr = [1, 2, 3, 5, 5]
    >>> binary_search(arr, 5) == arr.index(5)
    True
    >>> binary_search(arr, 4)
    -1
    >>> binary_search([], 5)
    -1
    '''
    if high is None:
        high = len(lst) - 1

    if low > high:
        return -1

    midpoint = (low + high) // 2

    if el > lst[midpoint]:
        return binary_search(lst, el, midpoint + 1, high)
    if el < lst[midpoint]:
        return binary_search(lst, el, low, midpoint - 1)

    return midpoint


def insertion_sort(lst:list) -> list:
    """
    Sorts using insertion sort

    :param lst: list, An unsorted list

    :return: list, A sorted list
    
    >>> arr = [1, 45, 67, 34, 23]
    >>> insertion_sort(arr) == sorted(arr)
    True
    """

    for i, elem in enumerate(lst):
        j =  i - 1
        while j >= 0 and elem < lst[j]:
            lst[j+1] = lst[j]
            j -= 1

        lst[j + 1] = elem

    return lst


def selection_sort(lst:list) -> list:
    """
    Sorts using selection sort

    :param lst: list, An unsorted list
    
    :return: list, A sorted list

    >>> arr = [1, 45, 67, 34, 23]
    >>> selection_sort(arr) == sorted(arr)
    True
    """

    for i, curr in enumerate(lst):
        for j, elem in enumerate(lst):
            if elem > curr:
                lst[j], lst[i] = lst[i], lst[j]
    return lst


def merge(lst1:list, lst2:list, reverse: bool = False) -> list:
    """
    Merges two lists in one sorting them in process

    :param lst1: list, The first list with numbers
    :param lst2: list, The second list with numbers
    :param reverse=False:, A setting that regulates sorting order
    ascending or descending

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
    Sorts a list with merge sort

    :param lst: list, An unsorted list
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


def quick_sort(lst: list, reverse: bool = False) -> list:
    """
    Sorts a list using the quick sort algorithm.

    :param lst: list, A list of comparable elements
    :param reverse: bool, Sort in descending order if True, ascending if False

    :return: list, A new sorted list

    >>> quick_sort([4, 2, 7, 1, 3, 2])
    [1, 2, 2, 3, 4, 7]
    >>> quick_sort([4, 2, 7, 1, 3, 2], reverse=True)
    [7, 4, 3, 2, 2, 1]
    >>> quick_sort([])
    []
    """
    if len(lst) <= 1:
        return lst[:]

    pivot = lst[len(lst) // 2]
    less = [x for x in lst if x < pivot]
    equal = [x for x in lst if x == pivot]
    greater = [x for x in lst if x > pivot]

    if reverse:
        return quick_sort(greater, True) + equal + quick_sort(less, True)
    return quick_sort(less) + equal + quick_sort(greater)


if __name__ == '__main__':
    import doctest
    print(doctest.testmod())
