# Задание: найти все простые числа от 2 до 50
# Тема: вложенные циклы, break, for ... else

for n in range(2, 51):
    for d in range(2, n):
        if n % d == 0:
            break           # нашли делитель — число не простое
    else:
        print(n, end=" ")   # цикл прошёл без break — число простое
print()
