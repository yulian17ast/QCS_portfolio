import random
num1 = random.randint(1, 10)
num2 = random.randint(1, 10)
answer = int(input(f'{num1} * {num2} = '))

while answer != num1 * num2:
    print('doldaeb tupoi suka')
    answer = int(input(f'{num1} * {num2} = '))

print('verno!')