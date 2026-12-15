from collections import deque
import time
import heapq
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

def calculate_heuristic(robots,shelters):
    # manhattan distance in order
    max_distance = float('-inf')
    for rob,sh in zip(robots,shelters):
        max_distance = max(max_distance,abs(sh[0]-rob[0]) + abs(sh[1]-rob[1]))
    return max_distance 

def calculate_robot_pos(robots, dx, dy, grid):
    new_robots = []
    for rob in robots:
        nx,ny = rob[0] + dx, rob[1] + dy
        if grid[ny][nx] == "#":
            new_robots.append(rob)
        else:
            new_robots.append((nx,ny))
    return tuple(new_robots)

def is_solution(robots, grid):
    result = True
    for rob in robots:
        result = result and grid[rob[1]][rob[0]] == 'S'
    return result

def find_path(robots,shelters, grid):
    # A*
    positions_to_process = [(calculate_heuristic(robots,shelters), 0 ,tuple(robots))]
    best_num_steps = {
        tuple(robots): 0
    }
    directions = [(0,1),(0,-1),(1,0),(-1,0)]

    while len(positions_to_process) > 0:
        f, steps, robots = heapq.heappop(positions_to_process)
        if steps > best_num_steps[robots]:
            continue
        #print(f"Exploring: {pos}, path: {path}, visited_pos: {visited_pos}")
        #time.sleep(1)
        for dx, dy in directions:
            new_robots = calculate_robot_pos(robots,dx,dy,grid)
            if best_num_steps.get(new_robots,float('inf')) <= steps + 1:
                continue
            
            if is_solution(new_robots,grid):
                return steps+1
            
            best_num_steps[new_robots] = steps + 1
            new_h = calculate_heuristic(new_robots,shelters)
            # print(f"Exploring: {pos}, path: {path}, visited_pos: {visited_pos}")
            heapq.heappush(positions_to_process,(steps+1+new_h,steps+1,new_robots))
    

def process_grid(grid):
    print()
    robots = find_robots(grid)
    shelters = find_shelters(grid)
    # for the solution it seems they are in order and that they have each separate regions
    tot = find_path(robots,shelters,grid)
    print(tot)
    return tot 

tot = 1
for grid in grids:
    tot *= process_grid(grid)

print(tot)