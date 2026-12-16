import re
import heapq
import math
import time

lines = open("Day12/input.txt").readlines()

rooms = []
current_room = []
current_map = []
parsing_first = False
parsing_second = False

i = 0
while i < len(lines):
    line = lines[i].strip()
    i += 1
    if not parsing_first and not parsing_second:
        if line == "":
            continue
        room_name = line[6]
        current_room.append(room_name)
        parsing_first = True
        continue
    
    if parsing_first:
        if line == "" and current_map == []:
            continue

        if line != "":
            current_map.append(line)
        else:
            current_room.append(current_map)
            current_map = []
            parsing_first = False
            parsing_second = True

    if parsing_second:
        if line == "" and current_map == []:
            continue

        if line != "":
            current_map.append(line)
        else:
            current_room.append(current_map)
            current_map = []
            parsing_first = False
            parsing_second = False
            rooms.append(current_room)
            current_room = []

current_room.append(current_map)
rooms.append(current_room)
# print(rooms)
# Min STEPS to cross each type of room (with its depth typed as R1, R2, etc), from its entry opening to its exit opening.
# '.' is a single floor cell: crossing it takes 0 inner steps. Moving from one cell/room to the next always costs +1 extra step.
# Order is (left,down,right,up) and each has a sublist of the distances in the same order, with -1 for itself
rooms_distances = {
    '.': [[-1,0,0,0],[0,-1,0,0],[0,0,-1,0],[0,0,0,-1]],
}

inverse_directions = [2,3,0,1]

def dijkstra(start_pos,end_pos,map, depth, entry_dir, exit_dir=None, debug=False):

    smallest_path = dict() # pos: distance + entrypoint
    queue = [(0,start_pos,entry_dir)] # distance (in steps) + pos + entrypoint. Distance goes first so the heap orders by it
    directions = [(-1,0),(0,1),(1,0),(0,-1)] # (left,down,right,up)
    best_end = float('inf') # Shortest full path found so far (including crossing the end room)

    while len(queue) > 0:
        distance, pos, entrypoint = heapq.heappop(queue) # Always the smallest distance pending
        if distance >= best_end:
            return best_end # Everything left in the heap is at least as long, so best_end can't be beaten
        if debug:
            print(f" {pos=}, {distance=}, {entrypoint=}")
        path_key = (pos[0],pos[1],entrypoint)
        if smallest_path.get(path_key,float('inf')) < distance:
            continue
        if debug:
            print(smallest_path)
            time.sleep(0.5)
        for i, (dx,dy) in enumerate(directions):
            if i == entrypoint:
                continue
            nx, ny = pos[0] + dx, pos[1] + dy
            if not (0 <= nx < len(map[0]) and 0 <= ny < len(map)):
                continue

            if map[ny][nx] == '#':
                continue

            if depth == 0:
                key = '.'
            else:
                key = map[pos[1]][pos[0]] + str(depth)

            step_distance = rooms_distances[key][entrypoint][i] # Distance for that type of room entering from entrrypoint and exiting in i direction
            if step_distance == -1:
                continue # not reachable

            new_distance = distance + step_distance + 1 # cross current room + 1 step into the next one

            new_entry = inverse_directions[i]
            if (nx,ny) == end_pos:
                end_cost = 0
                if depth > 0:
                    # The last room also has to be crossed, from where we enter it to the exit side
                    end_key = map[ny][nx] + str(depth)
                    end_cost = rooms_distances[end_key][new_entry][exit_dir]
                if end_cost != -1: # -1: can't leave the end room through exit_dir from this side
                    if debug:
                        print('hallllllll')
                    # Don't return yet: the end room's cost can make a path found later shorter overall
                    best_end = min(best_end, new_distance + end_cost)
                # No continue: the path may also go through the end room and come back to it from another side
            if smallest_path.get((nx,ny,new_entry),float('inf')) <= new_distance:
                continue
            else:
                smallest_path[(nx,ny,new_entry)] = new_distance
                heapq.heappush(queue, (new_distance,(nx,ny),new_entry))

    return best_end if best_end != float('inf') else -1

# Entrypoints are shared on all basic rooms and are the middle of the sides
med_x = math.floor(len(rooms[0][2][0])/2)
med_y = math.floor(len(rooms[0][2])/2)
print(med_x,med_y)
entrypoints = [(0,med_y),(med_x,len(rooms[0][2])-1),(len(rooms[0][2][0])-1,med_y),(med_x,0)]
# print((med_x,len(rooms[0][2])-1))
# test_distance = dijkstra((0,med_y),(med_x,len(rooms[0][2])-1),rooms[0][2],0,0)
# print(test_distance)

# # Go through all basic rooms and calculate paths:
for room in rooms:
    name = room[0]
    recursive_map = room[1]
    basic_map = room[2]
    room_basic_distances = []
    for i, start_pos in enumerate(entrypoints):
        entrypoint_distances = []
        for j, end_pos in enumerate(entrypoints):
            if i == j:
                entrypoint_distances.append(-1)
            else:
                entrypoint_distances.append(dijkstra(start_pos,end_pos,basic_map,0,i))
        room_basic_distances.append(entrypoint_distances)
    rooms_distances[name + '1'] = room_basic_distances

# print(rooms_distances)

# test_distance = dijkstra((0,med_y),(len(rooms[0][2][0])-1,med_y),rooms[0][1],1,0,exit_dir=2,debug=True)
# print(test_distance)

# Build the tables for the deeper rooms. 'X1' is the mundane room (side 5), 'X2' the recursive map
# with mundane sub-rooms (side 25), ... 'Xd' has side 5^d. Each one is built from the 'X(d-1)' tables.
# We assume (checked in hypothesis_test.py) that only the middle doors matter at every depth.
EXPANSIONS = 8
for d in range(2, EXPANSIONS + 2):
    for room in rooms:
        name = room[0]
        recursive_map = room[1]
        room_distances = []
        for i, start_pos in enumerate(entrypoints):
            entrypoint_distances = []
            for j, end_pos in enumerate(entrypoints):
                if i == j:
                    entrypoint_distances.append(-1)
                else:
                    entrypoint_distances.append(dijkstra(start_pos,end_pos,recursive_map,d-1,i,exit_dir=j))
            room_distances.append(entrypoint_distances)
        rooms_distances[name + str(d)] = room_distances

# The workshop is T in recursive mode, with sub-rooms of side 5^(EXPANSIONS+1): crossing it left -> right
workshop = [room for room in rooms if room[0] == 'T'][0]
print("Zero expansions (should be 40 on the example):",
      dijkstra((0,med_y),(len(workshop[1][0])-1,med_y),workshop[1],1,0,exit_dir=2))
print(f"{EXPANSIONS} expansions:",
      dijkstra((0,med_y),(len(workshop[1][0])-1,med_y),workshop[1],EXPANSIONS+1,0,exit_dir=2))



#print(rooms)



