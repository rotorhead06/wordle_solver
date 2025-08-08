import argparse
import sys
from colorama import Fore, Back, init
from collections import Counter, defaultdict

init(autoreset=True)
correct = Back.GREEN + Fore.YELLOW
place = Back.YELLOW + Fore.BLACK
incorrect = Back.BLACK + Fore.LIGHTRED_EX
space= Back.BLACK + " "

FILE_5LETTER_WORDS = 'list_5letters.txt'
FILE_6LETTER_WORDS = 'list_6letters.txt'
MAX_TRIES = 5

CORRECT_PLACE = "G"
WRONG_PLACE = "Y"
WRONG_LETTER = "B"

def getListOfWords( fileName ):

    with open( fileName ) as f:
        lines = f.readlines()
        wordList = [line.strip() for line in lines]

    return wordList

def analyzeWordList( wordList ):
    letters = {}
    # cycle through the words in the list and get the frequency each letter appears
    for word in wordList:
        x = Counter(word)
        for ch in x:
            letters[ch] = x[ch] + letters.get(ch,0)

    # sort the letters from lowest to highest frequency
    rankedLetters = [ key for key, _ in sorted(letters.items(), key=lambda item: item[1]) ]

    wordScores = {}

    # assign a word score to each word with the most used letter having a score of 26 and the least used letter having a score of 0
    for word in wordList:
        score = 0
        for ch in word:
            score += rankedLetters.index(ch)
        wordScores[word] = score
    
    # return a list of the words sorted by score with the highest scores first
    return [ key for key, _ in sorted(wordScores.items(), key=lambda item: item[1], reverse = True)]

def getTopSuggestions( wordList, quantity ):
    suggestions = []
    # if the quantity looking for is more than we, let's adjust our expectations
    if quantity > len(wordList):
        quantity = len(wordList)

    # suggest by finding the first words that have most number of unique letters (eliminate as many letters as possible)
    for l in range(len(wordList[0]), 0, -1):
        for word in wordList:
            if len(set(word)) == l:
                suggestions.append(word)
            if len(suggestions) == quantity:
                return suggestions
    
    return suggestions

       

def testGuess( guess, actual ):
    result = []
    for i in range(len(guess)):
        if guess[i] in actual:
            if guess[i] == actual[i]:
                result[i] = correct + guess[i].upper()
            else:
                result[i] = place + guess[i].upper()
        else:
            result[i] = incorrect + guess[i].lower()
    return result

def playWordle( wordList, actual ):

    if len(actual) > 5:
        print("Actual word is too long")
        sys.exit(1)

    if len(actual) < 5:
        print("Actual word is too short")
        sys.exit(1)

    if actual not in wordList:
        print(f"Word \'{actual}\' is not in list.")
        sys.exit(1)

    i = 0
    while i < MAX_TRIES:
        guess = input(f"Enter Guess {i+1}:")
        if guess not in wordList:
            print("Guess is not in list of words.")
        elif guess == actual:
            print("Correct!!")
            break
        else:
            result = testGuess( guess, actual)
            print(f"{result[0]}{space}{result[1]}{space}{result[2]}{space}{result[3]}{space}{result[4]}")
            i += 1
    if i == MAX_TRIES:
        print("Better luck next time!")

def analyzeGuess( guess, response ):
    greens = {}
    yellows = {}
    greys = []
    letterFeedback = defaultdict(list)

    for i, (ch, r) in enumerate(zip(guess, response )):
        letterFeedback[ch].append(r)
        if r == CORRECT_PLACE:
            greens[i] = ch
        elif r == WRONG_PLACE:
            yellows[i] = ch
        else:
            greys.append(i)

    requiredCounts = {}
    forbiddenCounts = {}

    for ch, results in letterFeedback.items():
        numRequired = results.count(2) + results.count(1)
        if numRequired > 0:
            requiredCounts[ch] = numRequired
        if results.count(0) > 0:
            forbiddenCounts[ch] = len(results)

    return greens, yellows, greys, requiredCounts, forbiddenCounts


def refineWordList( words, guess, response ):
    greens, yellows, greys, requiredCounts, forbiddenCounts = analyzeGuess( guess, response )

    filtered = []

    for word in words:
        # look through green letters, skip this word if greens aren't all matching
        if any( word[i] != ch for i, ch in greens.items()):
            continue

        # look through yellow letters, skip words with yellow letters in same spot or don't have the yellow letters
        if any( word[i] == ch or ch not in word for i, ch in yellows.items()):
            continue

        # count the letters in the word
        wordLetterCounts = Counter(word)

        # if there's not enough of a letter, skip the word
        if any(wordLetterCounts.get(ch,0) < requiredCounts[ch] for ch in requiredCounts):
            continue

        # greys are stored by location, not character
        for i in greys:
            ch = guess[i]
            # if this character is not required
            if ch not in requiredCounts:
                if ch in word:
                    break
            else:
                if wordLetterCounts[ch] > requiredCounts[ch]:
                    break
        else:
            filtered.append(word)

    return filtered


def processGuesses( wordList, guess ):
    validSet = {WRONG_LETTER,WRONG_PLACE,CORRECT_PLACE}
    winningSet = {CORRECT_PLACE}
    invalid_response = True
    # keep prompting for a valid response for guesses
    while invalid_response:
        print(f"Input response ({WRONG_LETTER} - Wrong, {WRONG_PLACE} - Place, {CORRECT_PLACE} - Correct) for each letter:")
        response=input("Response:")
        if len(response) == len(guess) and validSet.issuperset(response):
                invalid_response = False
        else:
            print("Invalid response. Try again.")
        
    if len(set(response)) == 1:
        if set(response).issubset(winningSet):
            return 0, 0
    subset = refineWordList( wordList, guess, response )
    topSuggestions = getTopSuggestions( subset, 10)
    return subset, topSuggestions

def submitAttempt( wordList, guess ):
    
    if guess not in wordList:
        print("Try another word.")
        return -1, wordList
    else:
        wordList, suggestions = processGuesses( wordList, guess )
        if wordList == 0:
            return 1, wordList
        print(f"Try one of these: {suggestions}")
        return 0, wordList

def solveGame( wordList, startWord ):
    print(f"Trying: {startWord}")
    i = 0
    attemptResult, wordList = submitAttempt( wordList, startWord )
    while i < MAX_TRIES:
        if attemptResult == 0:
            i += 1
        elif attemptResult == 1:
            print("You won!")
            return
        guess=input("Word Attempted:")
        attemptResult, wordList = submitAttempt( wordList, guess )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Wordle Solver")
    parser.add_argument("-f", "--file", help="list of words")
    parser.add_argument("-w", "--word", help="Play the game and give the word being solved for")
    parser.add_argument("-s", "--start", help="Starting word for solving an online game.")
 
    args = parser.parse_args()
    actual = args.word
    startWord = args.start
    wordLength = 5
    if actual is not None:
        wordLength = len(actual)
    elif startWord is not None:
        wordLength = len(startWord)
    else:
        print("No -s or -w supplied... exiting.")
        sys.exit(1)

    print("Getting list of words...")
    if args.file is not None:
        wordFile = args.file
    elif wordLength == 6:
        wordFile = FILE_6LETTER_WORDS
    elif wordLength == 5:
        wordFile = FILE_5LETTER_WORDS
    else:
        print(f"No list available for word length: {wordLength}")
        sys.exit(1)

    wordList = getListOfWords( wordFile )
    ordered = analyzeWordList( wordList )

    if actual is not None:
        print("Let's play Wordle")
        playWordle( ordered, actual )
    else:
        print("Let's solve Wordle")
        solveGame( ordered, startWord )
