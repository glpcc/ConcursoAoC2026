lines = [i.strip() for i in open('DAY4/input.txt').readlines()]

possibilities = 'roygbv'
total = 0
lines = [str.join('',lines)]
for barcode in lines:
    min_ins = 0
    possible = False
    while min_ins < len(barcode) and not possible:
        array_of_possibilities = []
        possible = True
        min_ins += 1
        for color in barcode[:min_ins]:
            if color == '?':
                array_of_possibilities.append(set(list(possibilities)))
            else:
                array_of_possibilities.append(set([color]))

        for i in range(0,len(barcode),min_ins):
            for j in range(min_ins):
                if i+j >= len(barcode): break
                color = barcode[i+j]
                if color != '?':
                    if color in array_of_possibilities[j]:
                        array_of_possibilities[j] = set([color])
                    else:
                        possible = False
                        break
            if not possible:
                break

    if possible:
        #print(f"{min_ins=}")
        total += min_ins

print(f"{total=}")