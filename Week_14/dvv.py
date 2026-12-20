"""Distribution of students between elective courses (ДВВ)."""

CAPACITY = {'Responsible AI': 25,
            'AI, Decision Making, and Society': 10,
            'Representation, Inference, and Reasoning in AI': 15}


PREREQUISITES = {
    'Responsible AI': {
        'Fundamentals of Programming': 40,
        'Linear Algebra': 30,
        'Probability and Statistics': 30},
    'AI, Decision Making, and Society': {
        'Worldview core': 40,
        'Decision Making': 40,
        'Fundamentals of Programming': 20},
    'Representation, Inference, and Reasoning in AI': {
        'Introduction to Algorithms': 40,
        'Probability and Statistics': 40,
        'Data Visualisation': 20}}


def read_file(filename:str) -> dict[str, dict]:
    '''
    Reads file with registrations and
    return this information as a dictionary.
    'Number' is the ordinal number at the moment of registration.
    For our file, Robert Wilson was the first, and James Davis
    was the last (therefore, it has number 50).
    'Scores' are the scores of students for corresponding
    prerequisites.
    'Prioritization' is a prioritization of the corresponding students.
    >>> read_file('registrations.txt')['James Davis']
    {'Number': 50, 'Scores': {'Fundamentals of Programming': 70, \
'Linear Algebra': 63, 'Probability and Statistics': 71, 'Worldview core': 65, \
'Decision Making': 82, 'Introduction to Algorithms': 72, 'Data Visualisation': 93}, \
'Prioritization': {'AI, Decision Making, and Society': 1, \
'Representation, Inference, and Reasoning in AI': 2, 'Responsible AI': 3}}
    '''
    regestration = {}
    students = []
    student = []
    with open(filename, 'r', encoding='utf-8') as file:
        for line in file:
            line = line.strip()
            if not line:
                students.append(student)
                student = []
                continue
            student.append(line)
    if student:
        students.append(student)


    for number, (_, name, priorities, _, *scores) in enumerate(students, start=1):
        student_dict = {}
        name = name.split(':', 1)[1].strip()

        priority_dict = {}
        priorities = priorities.split(':', 1)[1]
        for priority in priorities.split(';'):
            prior_number, naming = priority.strip().split(' ', 1)
            priority_dict[naming] = int(prior_number.rstrip('.'))

        scores_dict = {}
        for score in scores:
            item, grade = score.lstrip('- ').split(':', 1)
            scores_dict[item] = int(grade.strip())

        student_dict['Number'] = number
        student_dict['Scores'] = scores_dict
        student_dict['Prioritization'] = priority_dict

        regestration[name] = student_dict

    return regestration

def score_calc(score:dict, subject: str) -> int:
    """
    Finds score with prequistes on some subject
    
    >>> score_calc({'Fundamentals of Programming': 70, \
'Linear Algebra': 63, 'Probability and Statistics': 71, 'Worldview core': 65, \
'Decision Making': 82, 'Introduction to Algorithms': 72, 'Data Visualisation': 93}, 'Responsible AI')
    68.2
    """
    coeff = PREREQUISITES[subject]
    total = sum(coeff.get(k, 0) * v for k, v in score.items())
    return round(total / 100, 1)


def selection(registration:dict) -> dict[str, list[tuple]]:
    '''
    Makes a selection of students based on
    the registration information (please read the
    corresponding algorithm in the statement).
    Returns the dictionary, where the keys are subjects to choose
    and values are lists of tuples with students' name and ranking score
    sorted by ranking score in descending order.
    >>> selection(read_file('registrations.txt'))['Responsible AI']
    [('Robert Davis', 92.0), ('Linda Wilson', 91.6), \
('Patricia Williams', 89.5), ('Mary Brown', 85.8), \
('Robert Rodriguez', 85.3), ('William Wilson', 85.3), \
('Michael Davis', 83.4), ('Elizabeth Miller', 82.3), \
('Elizabeth Jones', 81.4), ('James Miller', 80.7), \
('Jennifer Johnson', 80.4), ('James Jones', 79.5), \
('Robert Williams', 79.3), ('John Williams', 77.3), \
('Mary Jones', 75.9), ('William Williams', 75.8), \
('Elizabeth Wilson', 74.0), ('Linda Johnson', 73.7), \
('Robert Miller', 71.5), ('Robert Wilson', 69.5), \
('William Rodriguez', 69.4), ('Jennifer Rodriguez', 69.0), \
('Patricia Johnson', 68.6), ('James Davis', 68.2), ('Jennifer Jones', 65.1)]
    '''
    dvv_selection = {subject: [] for subject in CAPACITY}
    selected = set()

    for i in range(1, 4):
        round_selection = {subject: [] for subject in CAPACITY}
        for k, v in registration.items():
            if k in selected:
                continue
            priority = {rank: sub for sub, rank in v['Prioritization'].items()}
            subject = priority[i]
            dvv_score = score_calc(v['Scores'], subject)
            round_selection[subject].append((k, dvv_score, v['Number']))

        for subject, group in round_selection.items():
            palces_left = CAPACITY[subject] - len(dvv_selection[subject])
            if palces_left <= 0 or not group:
                continue

            group.sort(key=lambda item: (-item[1], item[2]))

            for student in group[:palces_left]:
                dvv_selection[subject].append((student[0], student[1]))
                selected.add(student[0])

    for subject in dvv_selection:
        dvv_selection[subject].sort(key=lambda item: (-item[1], item[0]))

    return dvv_selection

if __name__ == '__main__':
    import doctest
    print(doctest.testmod())
