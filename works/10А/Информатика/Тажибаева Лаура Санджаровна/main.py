def sum_to(n):
    if n == 0:
        return 0
    return n + sum_to(n-1)

print(sum_to(4))


def print_numbers(n):
    if n == 0:
        return 0
    print (n)
    print_numbers(n-1)

print(print_numbers(5))