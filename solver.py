import argparse
import sys
from colorama import Fore, Back, init
from collections import Counter, defaultdict
from wordfreq import word_frequency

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

def get_list_of_words( file_name ):

    with open( file_name ) as f:
        lines = f.readlines()
        word_list = [line.strip() for line in lines]

    return word_list

def analyze_word_list( word_list ):
    letters = {}
    # cycle through the words in the list and get the frequency each letter appears
    for word in word_list:
        x = Counter(word)
        for ch in x:
            letters[ch] = x[ch] + letters.get(ch,0)

    # sort the letters from lowest to highest frequency
    ranked_letters = [ key for key, _ in sorted(letters.items(), key=lambda item: item[1]) ]

    word_scores = {}

    # assign a word score to each word with the most used letter having a score of 26 and the least used letter having a score of 0
    for word in word_list:
        score = 0
        for ch in word:
            score += ranked_letters.index(ch)
        word_scores[word] = score
    
    # return a list of the words sorted by score with the highest scores first
    return [ key for key, _ in sorted(word_scores.items(), key=lambda item: item[1], reverse = True)]

def get_top_suggestions( word_list, quantity ):
    suggestions = []
    # if the quantity looking for is more than we, let's adjust our expectations
    if quantity > len(word_list):
        quantity = len(word_list)

    # suggest by finding the first words that have most number of unique letters (eliminate as many letters as possible)
    for l in range(len(word_list[0]), 0, -1):
        for word in word_list:
            if len(set(word)) == l:
                suggestions.append(word)
            if len(suggestions) == quantity:
                return suggestions
    
    return suggestions

def rank_words_by_commonness(words):
    return sorted(words, key=lambda w: word_frequency(w, 'en'), reverse=True)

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

def playWordle( word_list, actual ):

    if len(actual) > 5:
        print("Actual word is too long")
        sys.exit(1)

    if len(actual) < 5:
        print("Actual word is too short")
        sys.exit(1)

    if actual not in word_list:
        print(f"Word \'{actual}\' is not in list.")
        sys.exit(1)

    i = 0
    while i < MAX_TRIES:
        guess = input(f"Enter Guess {i+1}:")
        if guess not in word_list:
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

def analyze_guess( guess, response ):
    greens = {}
    yellows = {}
    greys = []
    letter_feedback = defaultdict(list)

    for i, (ch, r) in enumerate(zip(guess, response )):
        letter_feedback[ch].append(r)
        if r == CORRECT_PLACE:
            greens[i] = ch
        elif r == WRONG_PLACE:
            yellows[i] = ch
        else:
            greys.append(i)

    required_counts = {}
    forbidden_counts = {}

    for ch, results in letter_feedback.items():
        numRequired = results.count(CORRECT_PLACE) + results.count(WRONG_PLACE)
        if numRequired > 0:
            required_counts[ch] = numRequired
        if results.count(WRONG_LETTER) > 0:
            forbidden_counts[ch] = len(results)

    return greens, yellows, greys, required_counts

def violates_gray_rules(word, guess, greys, required_counts, word_letter_counts):
    # Return True if a word violates any grey letter rules
    for idx in greys:
        ch = guess[idx]
        if ch not in required_counts:
            if ch in word:
                return True
        elif word_letter_counts[ch] > required_counts[ch]:
            return True
    return False

def refine_word_list( words, guess, response ):
    greens, yellows, greys, required_counts = analyze_guess( guess, response )

    filtered = []

    for word in words:
        # look through green letters, skip this word if greens aren't all matching
        if any( word[i] != ch for i, ch in greens.items()):
            continue

        # look through yellow letters, skip words with yellow letters in same spot or don't have the yellow letters
        if any( word[i] == ch or ch not in word for i, ch in yellows.items()):
            continue

        # count the letters in the word
        word_letter_counts = Counter(word)

        # if there's not enough of a letter, skip the word
        if any(word_letter_counts.get(ch,0) < required_counts[ch] for ch in required_counts):
            continue

        # Check greys
        if violates_gray_rules(word, guess, greys, required_counts, word_letter_counts):
            continue

        filtered.append(word)

    return filtered


def get_game_response( guess ):
    valid_set = {WRONG_LETTER,WRONG_PLACE,CORRECT_PLACE}
    invalid_response = True
    # keep prompting for a valid response for guesses
    while invalid_response:
        print(f"Input response ({WRONG_LETTER} - Wrong, {WRONG_PLACE} - Place, {CORRECT_PLACE} - Correct) for each letter:")
        response=input("Response:")
        response=response.upper()
        if len(response) == len(guess) and valid_set.issuperset(response):
                invalid_response = False
        else:
            print("Invalid response. Try again.")
    
    return response
     

def get_subset_and_suggestions ( word_list, guess, response):
    valid_response = True
    # refine the word list
    subset = refine_word_list( word_list, guess, response )
    if (len(subset) == 0):
        print("Ran out of suggestions, re-try last guess and suggestions")
        subset = word_list
        valid_response = False
    # get the top suggestions
    top_suggestions = get_top_suggestions( subset, 10 )
    ranked_suggestions = rank_words_by_commonness( top_suggestions )
    return subset, ranked_suggestions, valid_response

def validate_guess( word_list, guess ):
    # if guess isn't in the list, return False to try again
    if guess not in word_list:
        print("Try another word.")
        return False
    else:
        return True

def solve_game( word_list, guess ):
    winning_set = {CORRECT_PLACE}

    print(f"Trying: {guess}")
    
    for attempt in range(MAX_TRIES):
        # wait for a valid guess, then keep going
        while not validate_guess( word_list, guess ):
            guess = input("Word Attempted:")
        
        response = get_game_response( guess )
        # if the responses only character is the winning set:
        if set(response).issubset(winning_set):
            print("You won!!")
            return
        
        # if the guess isn't a winner, get suggestions for the next attampt
        word_list, suggestions, valid_response = get_subset_and_suggestions ( word_list, guess, response)
        if valid_response:
            attempt += 1
        print(f"Try one of these: {','.join(suggestions)}")
        guess=input("Word Attempted:")
        
    #last try:
    response = get_game_response( guess )
    # if the responses only character is the winning set:
    if set(response).issubset(winning_set):
        print("You won!!")
    else:
        print("You ran out of tries! Better luck next time!")        
        
        


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Wordle Solver")
    parser.add_argument("-f", "--file", help="list of words")
    parser.add_argument("-w", "--word", help="Play the game and give the word being solved for")
    parser.add_argument("-s", "--start", help="Starting word for solving an online game.")
 
    args = parser.parse_args()
    actual = args.word
    start_word = args.start
    word_length = 5
    if actual is not None:
        word_length = len(actual)
    elif start_word is not None:
        word_length = len(start_word)
    else:
        print("No -s or -w supplied... exiting.")
        sys.exit(1)

    print("Getting list of words...")
    if args.file is not None:
        word_file = args.file
    elif word_length == 6:
        word_file = FILE_6LETTER_WORDS
    elif word_length == 5:
        word_file = FILE_5LETTER_WORDS
    else:
        print(f"No list available for word length: {word_length}")
        sys.exit(1)

    word_list = get_list_of_words( word_file )
    ordered = analyze_word_list( word_list )

    if actual is not None:
        print("Let's play Wordle")
        playWordle( ordered, actual )
    else:
        print("Let's solve Wordle")
        solve_game( ordered, start_word )
