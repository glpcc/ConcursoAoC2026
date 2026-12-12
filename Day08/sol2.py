lines = open("Day08/input.txt").readlines()

seed = lines[0].strip().split(' ')[1]
pass_start = int(lines[1].strip().split(' ')[2]) + 100000000000000
pass_length = int(lines[2].strip().split(' ')[2])

current_pass: str = seed
step = 14142136
# total_until_n = len(seed) + (step*(step+1))/2
# while total_until_n < pass_start:
#     step += 1
#     total_until_n = len(seed) + (step*(step+1))/2

print(step)
position_i_want = 2*step - (pass_start - ((step*(step-1))/2)) + len(seed) - pass_length
print(position_i_want)
current_pass: str = seed
step = 1
while len(current_pass) < position_i_want:
    extra_bit = current_pass[step-1:step-1+step]
    extra_bit = extra_bit[::-1]
    current_pass += extra_bit
    step += 1


bit = current_pass[position_i_want+pass_length-1:position_i_want-1:-1]
print(bit)