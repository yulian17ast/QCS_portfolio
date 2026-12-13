print('Вводите числа, 0 - конец')
num = int(input('Число:'))
total = 0
while num != 0:
      total +=num
      num = int(input('Еще число: '))
print('Сумма:',total)