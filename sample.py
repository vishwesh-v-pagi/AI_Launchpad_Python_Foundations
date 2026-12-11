a=int(input("Enter your favorite number: "))


print("""I would like to guess your favorite number \n
press 1 if you want to play or press 0 if you want to exit""")


flag= int(input("Enter your choice: "))
if flag==1:
    print("I will guess your favorite number in 3 tries")
    for i in range(3):
        guess=int(input("Enter your guess: "))
        if guess==a:
            print("You guessed it right!")
            break
        else:
            print("Try again!")
