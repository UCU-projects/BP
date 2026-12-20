"""
Choosing the best gym for a given number of visits per month.
"""

import math

def read_csv(filename: str) -> dict[str, dict[str, int]]:
    """
    Read the file with gym prices and return a dictionary
    {gym name: {column name: value}}. All values are integers.

    >>> gyms = read_csv('gyms_pricing_info.csv')
    >>> gyms['Gym_1']
    {'Price/Visit($)': 20, 'NumberVisitsPack': 5, 'DiscountPack(%)': 10, \
'PriceMembership($)': 120, 'DiscountMembership(%)': 50}
    >>> len(gyms)
    30
    """
    result = {}
    with open(filename, 'r', encoding='utf-8') as file:
        stats = file.readline().split(',')
        for line in file:
            line = line.strip()
            if not line:
                continue
            line = line.split(',')
            result[line[0]] = {}
            for i, stat in enumerate(stats[1:], start=1):
                result[line[0]].update({f'{stat.strip()}': int(line[i])})

    return result


def find_best_options(gyms:dict, n:int) -> list[tuple]:
    """
    >>> find_best_options(read_csv('gyms_pricing_info.csv'), 1)
    [('Gym_2', '1 Visit', 18)]
    >>> find_best_options(read_csv('gyms_pricing_info.csv'), 3)
    [('Gym_18', '1 Pack', 17.6), ('Gym_25', '1 Pack', 17.6)]
    """
    best = []

    for k, v in gyms.items():
        visit_price = v["Price/Visit($)"]
        pack_size = v["NumberVisitsPack"]
        pack_discount = v["DiscountPack(%)"] / 100
        membership_price = v["PriceMembership($)"]
        membership_discount = v["DiscountMembership(%)"] / 100

        options = [(visit_price, f"{n} Visit")]

        packs = n // pack_size
        visits = n % pack_size
        pack_cost = (
            packs * pack_size * visit_price * (1 - pack_discount)
            + visits * visit_price
        )
        if packs > 0 and visits == 0:
            label = f"{packs} Pack"
        elif packs > 0:
            label = f"{packs} Pack & {visits} Visit"
        else:
            label = f"{n} Visit"
        options.append((pack_cost/n, label))

        extra_pack_cost = (packs + 1) * pack_size * visit_price * (1 - pack_discount)
        options.append((extra_pack_cost / n, f"{packs + 1} Pack"))

        membership_cost = membership_price + n * visit_price * (1 - membership_discount)
        options.append((membership_cost/n, "Membership"))

        cheapest_cost, cheapest_label = min(options, key=lambda item: round(item[0], 2))
        best.append((k, cheapest_label, round(cheapest_cost, 2)))

    best.sort(key=lambda item: item[2])
    lowest_price = best[0][2]

    return [
        entry for entry in best if math.isclose(entry[2], lowest_price, abs_tol=0.0001)
    ]

def write_best_options(gyms: dict, n_max: int,
                       filename: str) -> dict[int, list[tuple]]:
    """
    Write the best options for 1..n_max visits to the csv file filename
    and return them as a dictionary
    {number of visits: [(gym, combination, price per visit), ...]}.

    >>> result = write_best_options(read_csv('gyms_pricing_info.csv'), 6, \
'best_options_6.csv')
    >>> result[3]
    [('Gym_18', '1 Pack', 17.6), ('Gym_25', '1 Pack', 17.6)]
    >>> with open('best_options_6.csv', encoding='utf-8') as file:
    ...     print(file.read())
    Visits,Gym,Combination,Price/Visit
    1,Gym_2,1 Visit,18
    2,Gym_10,1 Pack,16.8
    3,Gym_18|Gym_25,1 Pack|1 Pack,17.6
    4,Gym_5|Gym_21,1 Pack|1 Pack,16.5
    5,Gym_5|Gym_21,1 Pack & 1 Visit|1 Pack & 1 Visit,17.6
    6,Gym_10,3 Pack,16.8
    <BLANKLINE>
    """
    best_options = {}
    with open(filename, 'w', encoding='utf-8') as file:
        file.write('Visits,Gym,Combination,Price/Visit\n')
        for i in range(1, n_max+1):
            options = find_best_options(gyms, i)
            best_options[i] = options

            naming = []
            service = []
            for option in options:
                naming.append(option[0])
                service.append(option[1])
                price = option[2]

            file.write(f'{i},{'|'.join(naming)},{'|'.join(service)},{price}\n')

    return best_options


if __name__ == '__main__':
    import doctest
    print(doctest.testmod())
