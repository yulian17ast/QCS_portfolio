# Задание: построить таблицу истинности для выражения F = (A and B) or not C
# Тема: логические основы компьютера

print(" A | B | C | F")
print("---+---+---+---")
for A in (0, 1):
    for B in (0, 1):
        for C in (0, 1):
            F = (A and B) or (not C)
            print(f" {A} | {B} | {C} | {int(F)}")
