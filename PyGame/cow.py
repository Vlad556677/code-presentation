import random

def generate_secret_number():
    digits = list("0123456789")
    random.shuffle(digits)
    return "".join(digits[:4])

def check_guess(secret, guess):
    bulls = 0
    cows = 0

    secret_used = [False] * 4
    guess_used = [False] * 4

    for i in range(4):
        if guess[i] == secret[i]:
            bulls +=1
            secret_used[i] = True
            guess_used[i] = True
    for i in range(4):
        if not guess_used[i]:
            for j in range(4):
                if not secret_used[j] and guess[i] == secret[j]:
                    cows += 1
                    secret_used[j] = True
                    break
    return bulls, cows
def play_game():
    print("Я загадал 4-х значное число из неповторяющихся цифр. Попробуй угадать!")
    print("🐂Быки - цифра угадана и стоит на своем месте.") 
    print("🐄Коровы - цифра угадана, но стоит на другом месте. \n")

    secret = generate_secret_number()
    attempts = 0

    while True:
        guess = input("Введите 4-х значное число: ").strip()

        if len(guess) != 4 or not guess.isdigit() or len(set(guess)) != 4:
            print("Ошибка! Введите ровно 4 РАЗЛИЧНЫХ цифры. ")
            continue
        attempts += 1
        bulls, cows = check_guess(secret, guess)

        if bulls == 4:
            print(f"Поздравляю! Вы угадали число {secret} за {attempts} попыток!")
            break
        else:
            print(f"Результат: {bulls}🐂 (быки), {cows} 🐄 (коровы)\n")

if __name__ == "__main__":
    play_game()