from collections import deque
import time
all_lines = open("Day10/input.txt").readlines()

grids = []
current_grid = []
for line in all_lines:
    line = line.strip()
    if line == "":
        grids.append(current_grid)
        current_grid = []
    else:
        current_grid.append(line)

grids.append(current_grid)

def find_robots(grid):
    results = []
    for y,line in enumerate(grid):
        for x, val in enumerate(line):
            if val == '@':
                results.append((x,y))
    return results

def find_shelters(grid):
    results = []
    for y,line in enumerate(grid):
        for x, val in enumerate(line):
            if val == 'S':
                results.append((x,y))
    return results

def find_path(start, end, grid):
    # DFS
    positions_to_process = deque([(start,[start])])
    visited_pos = set([start])
    directions = [(0,1),(0,-1),(1,0),(-1,0)]

    while len(positions_to_process) > 0:
        pos, path = positions_to_process.pop()
        #print(f"Exploring: {pos}, path: {path}, visited_pos: {visited_pos}")
        #time.sleep(1)
        x, y = pos[0], pos[1]
        for dx, dy in directions:
            nx, ny = x+dx , y + dy
            if (nx,ny) in visited_pos:
                continue
            visited_pos.add((nx,ny))
            if grid[ny][nx] == '#':
                continue

            if grid[ny][nx] == 'S':
                return len(path)
            # print(f"Exploring: {pos}, path: {path}, visited_pos: {visited_pos}")
            positions_to_process.append(((nx,ny), path + [(nx,ny)]))
    

def process_grid(grid):
    print()
    robots = find_robots(grid)
    shelters = find_shelters(grid)
    # for the solution it seems they are in order and that they have each separate regions
    tot = 0
    for robot in robots:
        result = find_path(robot,(0,0),grid)
        print(f"{result=}")
        tot += result
    return tot 

tot = 1
for grid in grids:
    tot *= process_grid(grid)

print(tot)