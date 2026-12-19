'''
adcent of code day 4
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
        result.append(line)
    
    return result


def processor_barcode(barcodes:list) -> int:
    how_much = 0
    for barcode in barcodes:
        n = len(barcode)
        for length in range(1, n + 1):
            instruction = [None] * length
            valid = True

            for i, char in enumerate(barcode):
                if char == '?':
                    continue
                if instruction[i % length] is None:
                    instruction[i % length] = char
                elif instruction[i % length] != char:
                    valid = False
                    break

            if valid:
                how_much += length
                break

    return how_much

data = read_file('input4')
print(processor_barcode(data))