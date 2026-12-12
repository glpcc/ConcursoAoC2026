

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
        elif words[3] == 'from':
            subject2 = words[4]

            dx,dy = words[2].split(',')
            dx,dy = int(dx),int(dy)

            if subject2 not in positions:
                if subject in positions:
                    positions[subject2] = (positions[subject][0] - dx , positions[subject][1] - dy)
                else:
                    non_resolved_lines.append(line)
                    continue


            positions[subject] = (positions[subject2][0] + dx , positions[subject2][1] + dy)
        elif words[2] == 'between':
            subject2 = words[3]
            subject3 = words[5]
            if subject2 not in positions or subject3 not in positions:
                non_resolved_lines.append(line)
                continue

            x_pos = min(positions[subject2][0],positions[subject3][0]) + abs(positions[subject2][0]-positions[subject3][0])//2
            y_pos = min(positions[subject2][1],positions[subject3][1]) + abs(positions[subject2][1]-positions[subject3][1])//2
            positions[subject] = (x_pos,y_pos)
    #print(len(non_resolved_lines))
    lines = non_resolved_lines
    if "SHOVEL" in positions:
        break

print(positions["SHOVEL"])
                