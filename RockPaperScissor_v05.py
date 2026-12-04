import random
ROCK = "r"
PAPER = "p"
SCISSOR = "s"

emojis = {ROCK:"🪨", PAPER:"📃",SCISSOR:"✂️"}
choices = (tuple(emojis.keys()))

def getUserChoice():
    while True:
        userChose = input("Rock, Paper or Scissor? (r/p/s): ").lower()
        if userChose in choices:
            return userChose
        else:
            print("Invalid chose!")

def determineTheWinner(userChose, computerChose):
    if computerChose == userChose:
            result = "Draw"
    elif(
        (computerChose == ROCK and userChose == SCISSOR) or
        (computerChose == SCISSOR and userChose == PAPER) or
        (computerChose == PAPER and userChose == ROCK)):
         result = "Lose"
    elif\
        computerChose == ROCK and userChose == PAPER or\
        computerChose == SCISSOR and userChose == ROCK or\
        computerChose == PAPER and userChose == SCISSOR:
        result = "Win"
    return result

def displayChoice(userChose,computerChose,result):
    print(f"You chose {emojis[userChose]}.\nComputer chose {emojis[computerChose]}.\nYou {result}!")

def continuePlaying():
    while True:
        continuePlaying = input("Continue? (y/n): ").lower()
        if continuePlaying == "n":
            exit()
        else:
            break
def playGame():
    while True:
        try:
            userChose = getUserChoice()
            computerChose = random.choice(choices)
            result = determineTheWinner(userChose, computerChose)
            displayChoice(userChose,computerChose,result)
            continuePlaying()
        except Exception:
            print("Something went wrong!")

playGame()