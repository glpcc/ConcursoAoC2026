instructions = [i.strip() for i in open("Day11/input.txt").readlines()]

INF = float('inf')

# every interval is (lo, hi, ways): all the acc values from lo to hi (both included)
# can be reached in "ways" different ways from the inputs

def split_by_condition(ins: str, lo, hi):
    # returns (part that does the operation, part that stays the same), None if empty
    words = ins.split(' ')
    is_there_conditional = len(words) > 5
    if not is_there_conditional:
        return (lo, hi), None
    symbol = words[7]
    comp = int(words[8])
    if symbol == '>':
        applies = (max(lo, comp + 1), hi)
        stays = (lo, min(hi, comp))
    else:
        applies = (lo, min(hi, comp - 1))
        stays = (max(lo, comp), hi)
    if applies[0] > applies[1]:
        applies = None
    if stays[0] > stays[1]:
        stays = None
    return applies, stays

def apply_operation(ins: str, lo, hi):
    words = ins.split(' ')
    if words[2] == 'acc':
        comp = int(words[4])
        return lo + comp, hi + comp
    else:
        comp = int(words[2])
        # comp - acc flips the interval, so the old hi becomes the new lo
        return comp - hi, comp - lo

def merge_intervals(pieces):
    # each piece adds its ways at lo and removes them after hi,
    # so where pieces overlap their ways get summed
    changes = {}
    for lo, hi, ways in pieces:
        changes[lo] = changes.get(lo, 0) + ways
        changes[hi + 1] = changes.get(hi + 1, 0) - ways
    points = sorted(changes)
    intervals = []
    ways = 0
    for i in range(len(points) - 1):
        ways += changes[points[i]]
        if ways > 0:
            intervals.append((points[i], points[i + 1] - 1, ways))
    return intervals

intervals = [(-INF, INF, 1)]
for ins in instructions:
    pieces = []
    for lo, hi, ways in intervals:
        applies, stays = split_by_condition(ins, lo, hi)
        if applies:
            new_lo, new_hi = apply_operation(ins, applies[0], applies[1])
            pieces.append((new_lo, new_hi, ways))
        if stays:
            pieces.append((stays[0], stays[1], ways))
    intervals = merge_intervals(pieces)

for lo, hi, ways in intervals:
    if lo <= 2026 <= hi:
        print(ways)
