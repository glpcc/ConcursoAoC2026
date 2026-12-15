instructions = [i.strip() for i in open("Day11/input.txt").readlines()]

def parse_instruction(ins: str, acc: int) -> int:
    words = ins.split(' ')
    is_there_conditional = len(words) > 5
    if is_there_conditional:
        symbol = words[7]
        comp = int(words[8])
        if symbol == '>' and comp >= acc:
            return acc
        elif symbol == '<' and comp <= acc:
            return acc
            
    if words[2] == 'acc':
        comp = int(words[4])
        return acc + comp
    else:
        comp = int(words[2])
        return comp - acc

acc = 2026
for ins in instructions:
    acc = parse_instruction(ins,acc)

print(acc)