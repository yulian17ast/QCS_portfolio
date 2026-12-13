# Задание: решить головоломку «Ханойская башня» рекурсией
# Тема: рекурсия


def hanoi(n, start, finish, middle):
    if n == 0:
        return
    hanoi(n - 1, start, middle, finish)
    print(f"Диск {n}: {start} → {finish}")
    hanoi(n - 1, middle, finish, start)


hanoi(3, "A", "C", "B")
print("Ходов для 3 дисков:", 2 ** 3 - 1)
