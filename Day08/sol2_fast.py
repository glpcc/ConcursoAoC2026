from math import isqrt

lines = open("Day08/input.txt").readlines()

seed = lines[0].strip().split(' ')[1]
pass_start = int(lines[1].strip().split(' ')[2]) + 100000000000000
pass_length = int(lines[2].strip().split(' ')[2])

# How the string grows (indexes are 0-based):
#   seed, then block 1, block 2, block 3, ...
#   block k has k chars and is current_pass[k-1 : 2k-1] reversed.
# So block k starts at index len(seed) + k*(k-1)//2


def find_block(position):
    # Returns (k, offset): position is char number `offset` inside block k.
    # Optimization 1: no loop, solve the inequality directly.
    # Blocks fully before `position` = biggest j with j*(j+1)//2 <= m
    #   j*(j+1)/2 <= m   <=>   (2j+1)^2 <= 8m+1   <=>   2j+1 <= isqrt(8m+1)
    m = position - len(seed)
    j = (isqrt(8 * m + 1) - 1) // 2
    k = j + 1
    offset = m - j * (j + 1) // 2
    return k, offset


def source(position):
    # Where was this char copied from?
    # Block k is current_pass[k-1 : 2k-1] reversed, so char `offset` of the block
    # comes from index (k-1) + (k-1-offset)
    k, offset = find_block(position)
    return (k - 1) + (k - 1 - offset)


def char_at(position):
    # Optimization 2: keep reducing until we land inside the seed.
    # Each step makes the position roughly its square root, so it takes ~6 steps.
    while position >= len(seed):
        position = source(position)
    return seed[position]


password = ""
for i in range(pass_length):
    position = pass_start - 1 + i  # pass_start is 1-based
    password += char_at(position)

print(password)
