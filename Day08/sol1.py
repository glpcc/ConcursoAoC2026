lines = open("Day08/input.txt").readlines()

seed = lines[0].strip().split(' ')[1]
pass_start = int(lines[1].strip().split(' ')[2])
pass_length = int(lines[2].strip().split(' ')[2])

current_pass: str = seed
step = 1
while len(current_pass) < pass_start + pass_length:
    extra_bit = current_pass[step-1:step-1+step]
    extra_bit = extra_bit[::-1]
    current_pass += extra_bit
    step += 1
    print(len(current_pass))
    print(step)

print(current_pass[pass_start-1:pass_start-1+pass_length])