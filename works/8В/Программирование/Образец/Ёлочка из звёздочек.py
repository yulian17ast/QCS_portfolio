# Задание: нарисовать ёлочку из звёздочек с помощью вложенных циклов
# Тема: циклы for, вложенные циклы

height = 5

for i in range(1, height + 1):
    # внутренний цикл 1: пробелы слева
    for j in range(height - i):
        print(" ", end="")
    # внутренний цикл 2: звёздочки
    for j in range(2 * i - 1):
        print("*", end="")
    print()

# ствол ёлочки
for i in range(2):
    print(" " * (height - 1) + "|")
