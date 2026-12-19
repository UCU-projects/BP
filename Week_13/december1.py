'''
adcent of code day 1
'''

def read_file(pathfile:str) -> list:
    """
    read
    """
    with open(pathfile, 'r', encoding='utf-8') as file:
        data = file.read().splitlines()

    result = []
    for line in data:
        if not line:
            continue
        result.append(int(line))
    
    return result

def find_product(numbers:list) -> int:
    """
    finds product of 3 most common
    """

    prob_map = {}
    for num in numbers:
        prob_map[num] = prob_map.get(num, 0) + 1

    most_common = sorted(prob_map, key=lambda k: prob_map[k], reverse=True)[:3]
    least_common = sorted(prob_map, key=lambda k: prob_map[k], )[:3]

    most_product =  1
    for el in most_common:
        most_product *= el

    least_product =  1
    for el in least_common:
        least_product *= el

    return most_product, least_product

num_list = read_file('input1')
print(find_product(num_list))