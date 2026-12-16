"""
Tests the WEAK hypothesis, depth by depth, induction style:

  H(k): for every room type deployed at depth k (depth 0 = the mundane room,
        depth 1 = its recursive map with every sub-room mundane, ...),
        the min number of steps from a door on side a to ANY door on side b
        is the same for every door on side a.

If H(k) holds, a depth-k room can be stored as a 4x4 table (side -> side cost)
and H(k+1) can be checked using only those tables: same cost at every depth.

Two ways of checking:
  - brute:     expand the room fully and BFS from every door (exact, only small depths)
  - induction: assume H(k-1) and use the depth k-1 tables (constant cost per depth)
At depth 1 both must agree, which also checks the induction code.

Note: both methods only allow paths that stay inside the room being crossed.

Usage: python hypothesis_test.py [input file] [max depth] [--middle]
  --middle: test H' instead (only the middle door of each side connects to anything)
"""
import heapq
import os
import sys
from collections import deque

SIDES = ['left', 'down', 'right', 'up']  # same order as sol1.py
INVERSE = [2, 3, 0, 1]
DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]


def parse(path):
    """Returns {name: (recursive_map, mundane_map)}"""
    blocks = open(path).read().strip().split('\n\n')
    rooms = {}
    i = 0
    while i < len(blocks):
        header = blocks[i].strip()
        name = header.split('"')[1]
        recursive_map = blocks[i + 1].strip().split('\n')
        mundane_map = blocks[i + 2].strip().split('\n')
        rooms[name] = (recursive_map, mundane_map)
        i += 3
    return rooms


# ---------- Brute force ----------

def expand(rooms, name, depth, cache={}):
    """Fully expanded mundane grid of a room at a depth"""
    key = (id(rooms), name, depth)
    if key in cache:
        return cache[key]
    recursive_map, mundane_map = rooms[name]
    if depth == 0:
        grid = mundane_map
    else:
        grid = []
        for row in recursive_map:
            sub_grids = [expand(rooms, sub, depth - 1) for sub in row]
            for r in range(len(sub_grids[0])):
                grid.append(''.join(g[r] for g in sub_grids))
    cache[key] = grid
    return grid


def doors(grid, side):
    n = len(grid)
    if side == 0:
        cells = [(0, y) for y in range(n)]
    elif side == 1:
        cells = [(x, n - 1) for x in range(n)]
    elif side == 2:
        cells = [(n - 1, y) for y in range(n)]
    else:
        cells = [(x, 0) for x in range(n)]
    return [(x, y) for x, y in cells if grid[y][x] == '.']


def bfs_all(grid, start):
    n = len(grid)
    dist = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n and grid[ny][nx] == '.' and (nx, ny) not in dist:
                dist[(nx, ny)] = dist[(x, y)] + 1
                queue.append((nx, ny))
    return dist


def brute_costs(rooms, name, depth):
    """costs[a][b] = list, one value per door on side a: min steps to any door on side b"""
    grid = expand(rooms, name, depth)
    side_doors = [doors(grid, s) for s in range(4)]
    costs = [[None] * 4 for _ in range(4)]
    for a in range(4):
        per_door = [bfs_all(grid, d) for d in side_doors[a]]
        for b in range(4):
            if a == b:
                continue
            costs[a][b] = [min((dist[e] for e in side_doors[b] if e in dist), default=None)
                           for dist in per_door]
    return costs


# ---------- Induction (uses only the depth-1 tables) ----------

def induction_costs(rooms, name, prev_tables):
    """Same as brute_costs, but every sub-room is a black box given by prev_tables[sub][a][b]
    (valid only if H(depth-1) holds). Each 'door' is now an edge sub-room."""
    recursive_map = rooms[name][0]
    n = len(recursive_map)
    edge_rooms = [[(0, y) for y in range(n)], [(x, n - 1) for x in range(n)],
                  [(n - 1, y) for y in range(n)], [(x, 0) for x in range(n)]]
    on_side = [lambda x, y: x == 0, lambda x, y: y == n - 1,
               lambda x, y: x == n - 1, lambda x, y: y == 0]

    costs = [[None] * 4 for _ in range(4)]
    for a in range(4):
        results = [[None] * 4 for _ in range(len(edge_rooms[a]))]  # per start door, per exit side
        for door_index, (sx, sy) in enumerate(edge_rooms[a]):
            if prev_tables[recursive_map[sy][sx]] is None:
                continue
            best_exit = [float('inf')] * 4
            smallest = {(sx, sy, a): 0}
            heap = [(0, sx, sy, a)]  # distance, sub-room pos, side we entered it from
            while heap:
                distance, x, y, entry = heapq.heappop(heap)
                if smallest.get((x, y, entry), float('inf')) < distance:
                    continue
                table = prev_tables[recursive_map[y][x]]
                for t in range(4):
                    if t == entry or table[entry][t] is None:
                        continue
                    crossed = distance + table[entry][t]
                    if on_side[t](x, y):  # leaving the big room through side t
                        best_exit[t] = min(best_exit[t], crossed)
                        continue
                    nx, ny = x + DIRECTIONS[t][0], y + DIRECTIONS[t][1]
                    new_entry = INVERSE[t]
                    new_distance = crossed + 1
                    if smallest.get((nx, ny, new_entry), float('inf')) > new_distance:
                        smallest[(nx, ny, new_entry)] = new_distance
                        heapq.heappush(heap, (new_distance, nx, ny, new_entry))
            for b in range(4):
                if b != a and best_exit[b] != float('inf'):
                    results[door_index][b] = best_exit[b]
        for b in range(4):
            if b != a:
                costs[a][b] = [results[d][b] for d in range(len(edge_rooms[a]))]
    return costs


# ---------- Checking H ----------

def check(costs):
    """Returns (table, failures). table[a][b] is the common value if H holds for (a,b)."""
    table = [[None] * 4 for _ in range(4)]
    failures = []
    for a in range(4):
        for b in range(4):
            if a == b:
                continue
            values = costs[a][b]
            if len(set(values)) == 1:
                table[a][b] = values[0]
            else:
                failures.append((a, b, values))
    return table, failures


def describe(name, failures, limit=3):
    lines = []
    for a, b, values in failures[:limit]:
        reachable = [v for v in values if v is not None]
        spread = f"min {min(reachable)}, max {max(reachable)}" if reachable else "none reachable"
        lines.append(f"    room {name!r} {SIDES[a]}->{SIDES[b]}: {spread}, per door: {values}")
    if len(failures) > limit:
        lines.append(f"    ... and {len(failures) - limit} more side pairs")
    return lines


# ---------- H'(k): only the middle door of each side connects to anything ----------
#
# H'(k): in every room at depth k, a door that is not the middle one of its side
#        can't reach ANY other door of the room (staying inside it).
# If H'(k) holds, a depth-k room behaves like a mundane room: one usable door per side,
# with a 4x4 table of middle-door -> middle-door costs (None = no path).
#
# Note on non-middle doors between two sub-rooms: under H'(k-1) both sides are dead
# pockets that only reach each other, so they can never be part of a crossing.

def brute_middle(rooms, name, depth):
    """Exact check of H' on the fully expanded room. Returns (bad_doors, table)."""
    grid = expand(rooms, name, depth)
    side_doors = [doors(grid, s) for s in range(4)]
    all_doors = [d for s in side_doors for d in s]
    bad_doors = []
    table = [[None] * 4 for _ in range(4)]
    for a in range(4):
        middle = len(side_doors[a]) // 2
        for i, d in enumerate(side_doors[a]):
            dist = bfs_all(grid, d)
            connects = any(e in dist and e != d for e in all_doors)
            if connects and i != middle:
                bad_doors.append((a, i))
            if i == middle:
                for b in range(4):
                    if b != a:
                        mb = side_doors[b][len(side_doors[b]) // 2]
                        table[a][b] = dist.get(mb)
    return bad_doors, table


def induction_middle(rooms, name, prev_tables):
    """Check of H' assuming H'(depth-1): every sub-room is a box given by prev_tables.
    The candidate doors on a side are the middle doors of the edge sub-rooms."""
    recursive_map = rooms[name][0]
    n = len(recursive_map)
    edge_rooms = [[(0, y) for y in range(n)], [(x, n - 1) for x in range(n)],
                  [(n - 1, y) for y in range(n)], [(x, 0) for x in range(n)]]
    on_side = [lambda x, y: x == 0, lambda x, y: y == n - 1,
               lambda x, y: x == n - 1, lambda x, y: y == 0]
    middle = n // 2
    bad_doors = []
    table = [[None] * 4 for _ in range(4)]

    for a in range(4):
        for i, (sx, sy) in enumerate(edge_rooms[a]):
            best_exit = [float('inf')] * 4  # min cost to any OTHER door, per side
            smallest = {(sx, sy, a): 0}
            heap = [(0, sx, sy, a)]
            while heap:
                distance, x, y, entry = heapq.heappop(heap)
                if smallest.get((x, y, entry), float('inf')) < distance:
                    continue
                sub_table = prev_tables[recursive_map[y][x]]
                for t in range(4):
                    if t == entry or sub_table[entry][t] is None:
                        continue
                    crossed = distance + sub_table[entry][t]
                    if on_side[t](x, y):
                        if not ((x, y) == (sx, sy) and t == a):  # back out the start door doesn't count
                            best_exit[t] = min(best_exit[t], crossed)
                        continue
                    nx, ny = x + DIRECTIONS[t][0], y + DIRECTIONS[t][1]
                    new_entry = INVERSE[t]
                    new_distance = crossed + 1
                    if smallest.get((nx, ny, new_entry), float('inf')) > new_distance:
                        smallest[(nx, ny, new_entry)] = new_distance
                        heapq.heappush(heap, (new_distance, nx, ny, new_entry))

            connects = any(v != float('inf') for v in best_exit)
            if connects and i != middle:
                bad_doors.append((a, i))
            if i == middle:
                for b in range(4):
                    if b != a and best_exit[b] != float('inf'):
                        # exits on side b can only be the middle one if H' holds, but make sure
                        table[a][b] = best_exit[b]
    return bad_doors, table


def main_middle(rooms, max_depth):
    print("Testing H'(k): only the middle door of each side connects to anything\n")
    tables = {}
    for name in rooms:
        _, tables[name] = brute_middle(rooms, name, 0)  # mundane rooms: one door per side

    for depth in range(1, max_depth + 1):
        new_tables = {}
        failures = []
        for name in rooms:
            bad, table = induction_middle(rooms, name, tables)
            new_tables[name] = table
            if bad:
                failures.append((name, bad))

        side = len(expand(rooms, next(iter(rooms)), 0)) * len(next(iter(rooms.values()))[0]) ** depth
        if side <= 700:
            mismatches = []
            for name in rooms:
                bad, table = brute_middle(rooms, name, depth)
                if (bad, table) != ([], new_tables[name]) and not failures:
                    mismatches.append(name)
            status = "OK" if not mismatches else f"MISMATCH in rooms {mismatches}"
            print(f"depth {depth}: brute force cross-check ({side}x{side}): {status}")
        else:
            print(f"depth {depth}: ({side}x{side}, too big for brute force, induction only)")

        if failures:
            print(f"depth {depth}: H' FAILS in {len(failures)}/{len(rooms)} rooms")
            for name, bad in failures[:5]:
                print(f"    room {name!r}: non-middle doors that connect (side, index): "
                      f"{[(SIDES[a], i) for a, i in bad]}")
            return
        connected = sum(1 for t in new_tables.values() for a in range(4) for b in range(4) if t[a][b] is not None)
        print(f"depth {depth}: H' holds for all rooms "
              f"({connected}/{len(rooms) * 12} middle->middle pairs connected)")
        tables = new_tables


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    path = args[0] if len(args) > 0 else os.path.join(here, 'input.txt')
    max_depth = int(args[1]) if len(args) > 1 else 8
    rooms = parse(path)
    if '--middle' in sys.argv:
        main_middle(rooms, max_depth)
        return
    print(f"{len(rooms)} rooms, {len(next(iter(rooms.values()))[0])}x{len(next(iter(rooms.values()))[0])} each\n")

    # Depth 0: mundane rooms have one door per side, so H(0) holds trivially
    tables = {}
    for name in rooms:
        tables[name], _ = check(brute_costs(rooms, name, 0))

    for depth in range(1, max_depth + 1):
        new_tables = {}
        all_failures = []
        for name in rooms:
            costs = induction_costs(rooms, name, tables)
            table, failures = check(costs)
            new_tables[name] = table
            if failures:
                all_failures.append((name, failures))

        # Cross-check the induction against brute force where the grid is small enough
        side = len(expand(rooms, next(iter(rooms)), 0)) * len(next(iter(rooms.values()))[0]) ** depth
        if side <= 700:
            mismatches = [name for name in rooms
                          if brute_costs(rooms, name, depth) != induction_costs(rooms, name, tables)]
            status = "OK" if not mismatches else f"MISMATCH in rooms {mismatches}"
            print(f"depth {depth}: brute force cross-check ({side}x{side}): {status}")

        if all_failures:
            print(f"depth {depth}: H FAILS in {len(all_failures)}/{len(rooms)} rooms")
            for name, failures in all_failures[:3]:
                print('\n'.join(describe(name, failures)))
            print("\nStopping: H(k+1) can't be checked with tables once H(k) fails.")
            return
        print(f"depth {depth}: H holds for all rooms")
        tables = new_tables

    print(f"\nH holds up to depth {max_depth}")


if __name__ == '__main__':
    main()
