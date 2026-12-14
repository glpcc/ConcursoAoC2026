import math

instructions = open("Day5/input.txt").readline().split(" ")

print(instructions)

instruct_functions = []

for text in instructions:
    if text[1].isdigit():
        if text[2] == ']':
            fnc = lambda x,b=text[1]: x*10 + int(b)
        else:
            # -> case
            fnc = lambda x,b=text[1],c=text[4]: int(str(x).replace(b,c))
    elif text[1] == '*':
        fnc = lambda x,b=text[2]: x*int(b)
    elif text[1] == '/':
        fnc = lambda x,b=text[2]: math.floor(x/int(b))
    elif text[1] == 'o':
        fnc = lambda x: int(oct(x)[2:])
    else:
        fnc = lambda x: math.floor(x/10)
    instruct_functions.append(fnc)

possible_nums = set([0])
depth = 3
current_nums = set([0])

for i in range(depth):
    new_nums = set()
    print(current_nums)
    for num in current_nums:
        for ins in instruct_functions:
            result = ins(num)
            #print(f"{result=}")
            new_nums.add(result)

    possible_nums = possible_nums.union(new_nums)
    current_nums = new_nums

tot = 0
print(sorted(list(possible_nums)))
for n in possible_nums:
    tot += n

print(tot)