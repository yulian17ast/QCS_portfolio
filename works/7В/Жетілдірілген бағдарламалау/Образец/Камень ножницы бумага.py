# Задание: игра «Камень, ножницы, бумага» против компьютера (3 раунда)
# Тема: условия, циклы, случайные числа

import random

options = ["камень", "ножницы", "бумага"]
wins = {"камень": "ножницы", "ножницы": "бумага", "бумага": "камень"}
score = 0

for round_number in range(1, 4):
    player = input(f"Раунд {round_number}. Камень, ножницы или бумага? ").lower()
    computer = random.choice(options)
    print("Компьютер выбрал:", computer)
    if player == computer:
        print("Ничья!")
    elif wins.get(player) == computer:
        print("Ты выиграл раунд!")
        score += 1
    else:
        print("Компьютер выиграл раунд.")

print("Твои победы:", score, "из 3")
