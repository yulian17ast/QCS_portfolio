# Задание: написать рекурсивные функции факториала и чисел Фибоначчи
# Тема: функции, рекурсия


def factorial(n):
    if n <= 1:          # базовый случай
        return 1
    return n * factorial(n - 1)   # рекурсивный вызов


def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


for k in range(1, 8):
    print(f"{k}! = {factorial(k)}")

print("Первые 10 чисел Фибоначчи:", [fib(k) for k in range(10)])
