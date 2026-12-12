import z3

lines = [a.strip() for a in open("Day07/input.txt").readlines()]

positions = dict()

while len(lines) > 0:
    non_resolved_lines = []
    for line in lines:
        words = line.split(' ')
        subject = words[0]
        if subject == "X":
            print(line)
        if words[2] == 'at':
            x,y = words[3].split(',')
            x,y = int(x),int(y)
            positions[subject] = (x,y)
        # elif words[3] == 'from':
        #     subject2 = words[4]

        #     dx,dy = words[2].split(',')
        #     dx,dy = int(dx),int(dy)

        #     if subject2 not in positions:
        #         if subject in positions:
        #             positions[subject2] = (positions[subject][0] - dx , positions[subject][1] - dy)
        #         else:
        #             non_resolved_lines.append(line)
        #             continue


        #     positions[subject] = (positions[subject2][0] + dx , positions[subject2][1] + dy)
        # elif words[2] == 'between':
        #     subject2 = words[3]
        #     subject3 = words[5]

        #     if subject in positions and subject2 in positions and subject3 not in positions:
        #         if positions[subject][0] >= positions[subject2][0]:
        #             x_pos = positions[subject][0] + abs(positions[subject][0]-positions[subject2][0])
        #         else:
        #             x_pos = positions[subject][0] - abs(positions[subject][0]-positions[subject2][0])
        #         if positions[subject][1] >= positions[subject2][1]:
        #             y_pos = positions[subject][1] + abs(positions[subject][1]-positions[subject2][1])
        #         else:
        #             y_pos = positions[subject][1] - abs(positions[subject][1]-positions[subject2][1])
        #         positions[subject3] = (x_pos,y_pos)
        #         continue

        #     if subject in positions and subject3 in positions and subject2 not in positions:
        #         if positions[subject][0] >= positions[subject3][0]:
        #             x_pos = positions[subject][0] + abs(positions[subject][0]-positions[subject3][0])
        #         else:
        #             x_pos = positions[subject][0] - abs(positions[subject][0]-positions[subject3][0])
        #         if positions[subject][1] >= positions[subject3][1]:
        #             y_pos = positions[subject][1] + abs(positions[subject][1]-positions[subject3][1])
        #         else:
        #             y_pos = positions[subject][1] - abs(positions[subject][1]-positions[subject3][1])
        #         positions[subject2] = (x_pos,y_pos)
        #         continue

        #     if (subject3 not in positions and subject2 not in positions) or (subject not in positions and (subject3 not in positions or subject2 not in positions)):
        #         non_resolved_lines.append(line)
        #         continue

        #     # if subject not in positions and subject 2 and 3 yes
        #     x_pos = min(positions[subject2][0],positions[subject3][0]) + abs(positions[subject2][0]-positions[subject3][0])//2
        #     y_pos = min(positions[subject2][1],positions[subject3][1]) + abs(positions[subject2][1]-positions[subject3][1])//2
        #     positions[subject] = (x_pos,y_pos)


    solver = z3.Solver()
    for line in lines:
        words = line.split(' ')
        subject = words[0]
        if words[3] == 'from':
            subject2 = words[4]
            x1 = z3.Real(f'{subject}_x')
            y1 = z3.Real(f'{subject}_y')
            x2 = z3.Real(f'{subject2}_x')
            y2 = z3.Real(f'{subject2}_y')
            dx,dy = words[2].split(',')
            dx,dy = int(dx),int(dy)
            solver.add(x1 == x2+dx)
            solver.add(y1 == y2+dy)
        elif words[2] == 'between':
            subject2 = words[3]
            subject3 = words[5]
            x1 = z3.Real(f'{subject}_x')
            y1 = z3.Real(f'{subject}_y')
            x2 = z3.Real(f'{subject2}_x')
            y2 = z3.Real(f'{subject2}_y')
            x3 = z3.Real(f'{subject3}_x')
            y3 = z3.Real(f'{subject3}_y')
            solver.add(x1 == (x2+x3)/2)
            solver.add(y1 == (y2+y3)/2)
    for subject in positions:
        x1 = z3.Real(f'{subject}_x')
        y1 = z3.Real(f'{subject}_y')
        solver.add(x1 == positions[subject][0])
        solver.add(y1 == positions[subject][1])

    if solver.check() == z3.sat:
        model = solver.model()
        print(f"{model[z3.Real('X_x')]},{model[z3.Real('X_y')]}")
    break


