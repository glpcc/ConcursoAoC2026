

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

            if subject in positions and subject2 in positions and subject3 not in positions:
                if positions[subject][0] >= positions[subject2][0]:
                    x_pos = positions[subject][0] + abs(positions[subject][0]-positions[subject2][0])
                else:
                    x_pos = positions[subject][0] - abs(positions[subject][0]-positions[subject2][0])
                if positions[subject][1] >= positions[subject2][1]:
                    y_pos = positions[subject][1] + abs(positions[subject][1]-positions[subject2][1])
                else:
                    y_pos = positions[subject][1] - abs(positions[subject][1]-positions[subject2][1])
                positions[subject3] = (x_pos,y_pos)
                continue

            if subject in positions and subject3 in positions and subject2 not in positions:
                if positions[subject][0] >= positions[subject3][0]:
                    x_pos = positions[subject][0] + abs(positions[subject][0]-positions[subject3][0])
                else:
                    x_pos = positions[subject][0] - abs(positions[subject][0]-positions[subject3][0])
                if positions[subject][1] >= positions[subject3][1]:
                    y_pos = positions[subject][1] + abs(positions[subject][1]-positions[subject3][1])
                else:
                    y_pos = positions[subject][1] - abs(positions[subject][1]-positions[subject3][1])
                positions[subject2] = (x_pos,y_pos)
                continue

            if (subject3 not in positions and subject2 not in positions) or (subject not in positions and (subject3 not in positions or subject2 not in positions)):
                non_resolved_lines.append(line)
                continue

            # if subject not in positions and subject 2 and 3 yes
            x_pos = min(positions[subject2][0],positions[subject3][0]) + abs(positions[subject2][0]-positions[subject3][0])//2
            y_pos = min(positions[subject2][1],positions[subject3][1]) + abs(positions[subject2][1]-positions[subject3][1])//2
            positions[subject] = (x_pos,y_pos)


    print(len(non_resolved_lines))

    # Try to solve lines of positions 
    if len(lines) == len(non_resolved_lines):
        # filter out to only in betweens:
        b_raw_lines = [line for line in non_resolved_lines if line.split(' ')[2] == 'between']
        b_lines = []
        for line in b_raw_lines:
            words = line.split(' ')
            b_lines.append((words[0],words[3],words[5]))

        rays = []
        for a,b,c in b_lines:
            rays_they_belong_to = []
            for i,(ray,ray_b_lines) in enumerate(rays):
                total_coincidence = int(a in ray) + int(b in ray) + int(c in ray)
                if total_coincidence > 1:
                    rays_they_belong_to.append(i)
            if len(rays_they_belong_to) == 0:
                rays.append((set([a,b,c]),[[a,b,c]]))
            elif len(rays_they_belong_to) == 1:
                rays[rays_they_belong_to[0]][0].update([a,b,c])
                rays[rays_they_belong_to[0]][1].append([a,b,c])
            else:
                merged_ray = set.union([rays[i][0] for i in rays_they_belong_to])
                merge_ins = sum([rays[i][1] for i in rays_they_belong_to])
                rays = [ray for i,ray in enumerate(rays) if i not in rays_they_belong_to] # Remove duplicate rays
                rays.append((merged_ray,merge_ins))

        print("Length prev rays: ", len(rays))
        while True:
            new_rays = []
            merged_rays = set()
            for z,ray1 in enumerate(rays):
                mergeable_rays = [z]
                if z in merged_rays:
                    continue
                for j,ray2 in enumerate(rays):
                    if z == j:
                        continue
                    if len(ray1[0].intersection(ray2[0])) >= 2:
                        mergeable_rays.append(j)
                if len(mergeable_rays) > 1:
                    merged_ray = set.union([rays[i][0] for i in mergeable_rays])
                    merge_ins = sum([rays[i][1] for i in mergeable_rays])
                    new_rays.append((merged_ray,merge_ins))
                    merged_rays.update(mergeable_rays)
                else:
                    new_rays.append(ray1)

            if len(new_rays) == len(rays):
                break
            else:
                rays = new_rays
        print("Length merged rays:", len(rays))
        # Now find the rays that have more than one position known
        tot = 0
        for ray in rays:
            #print(len(ray[0]))
            elements_with_pos = 0
            for element in ray[0]:
                if element in positions:
                    elements_with_pos +=1
            #print(elements_with_pos)
            if elements_with_pos > 1:
                tot +=1
        print(tot)
        break

    lines = non_resolved_lines
    if "SHOVEL" in positions and "X" in positions:
        break


# x1 = x2+ax*b, y1 = y2+ay*b , 
print(positions["SHOVEL"])
print(positions["X"])