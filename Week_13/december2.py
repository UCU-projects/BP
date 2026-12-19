'''
advent of code day 2
'''

def read_file(pathfile:str) -> str:
    """
    read
    """
    with open(pathfile, 'r', encoding='utf-8') as file:
        data = file.read()

    return data

def robot(route:str, program:str) -> int:
    """
    counts distance to do program
    """
    distance = 0


    i = 0
    while program:
        color = program.find(route[i])
        if color != -1:
            distance += 6
            program = program[:color] + program[color+1:]
        else:
            i = -1
            route = route[1:]


    return distance

program = read_file('input2')
print(robot('roygbv', program)) 