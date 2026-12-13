'''def sum_to(n):
    if n==0:
        return 0
    return n+sum_to(n-1)

print(sum_to(4))


def print_numbers(n):
    if n==0:
        return 0
    print(n)
    print_numbers(n-1)

print(print_numbers(5))'''


def power_of(a,n):
    if n==0:
        return 1 
    return a * power_of(a,n-1)

print(power_of(2,5))