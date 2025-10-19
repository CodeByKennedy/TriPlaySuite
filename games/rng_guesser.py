import tkinter as tk
from tkinter import messagebox
import random

# --- Entry point for RNG Guesser GUI ---
def play_gui():
    # Create a difficulty selection window
    diff_window = tk.Toplevel()
    diff_window.title("Select Difficulty")
    diff_window.geometry("300x200")

    tk.Label(diff_window, text="Choose Difficulty", font=("Arial", 14)).pack(pady=20)

    # Function to start the game with selected max number
    def start_game(max_number):
        diff_window.destroy()  # close the difficulty window
        start_rng_game(max_number)  # open the actual game

    # Buttons for difficulty levels
    tk.Button(diff_window, text="Easy (1-10)", width=20, command=lambda: start_game(10)).pack(pady=5)
    tk.Button(diff_window, text="Medium (1-50)", width=20, command=lambda: start_game(50)).pack(pady=5)
    tk.Button(diff_window, text="Hard (1-100)", width=20, command=lambda: start_game(100)).pack(pady=5)


# --- Main Random Number Guesser Game ---
def start_rng_game(max_number):
    # Create game window
    window = tk.Toplevel()
    window.title("Random Number Guesser")
    window.geometry("350x250")

    # Generate random number and initialize attempts counter
    number = random.randint(1, max_number)
    attempts = [0]  # list so it can be updated inside nested functions

    # Instructions label
    tk.Label(window, text=f"Guess a number between 1 and {max_number}", font=("Arial", 12)).pack(pady=10)

    # Entry field for user guess
    entry = tk.Entry(window)
    entry.pack(pady=5)

    # Score label (optional display)
    score_label = tk.Label(window, text="Score: 0", font=("Arial", 12))
    score_label.pack(pady=5)

    # --- Handle user guesses ---
    def check_guess():
        guess = entry.get()
        try:
            guess = int(guess)  # ensure input is a number
        except ValueError:
            messagebox.showwarning("Invalid input", "Enter a valid number.")
            return

        attempts[0] += 1

        # Check if the guess is correct
        if guess == number:
            # Score calculation: fewer attempts = higher score
            score = max_number - (attempts[0] - 1)
            messagebox.showinfo("Correct!", f"You guessed it in {attempts[0]} tries!\nScore: {score}")
            window.destroy()  # close game window
        elif guess < number:
            messagebox.showinfo("Try Again", "Too low!")
        else:
            messagebox.showinfo("Try Again", "Too high!")

        entry.delete(0, tk.END)  # clear entry after each guess

    # --- Buttons for guessing and quitting ---
    tk.Button(window, text="Guess", command=check_guess).pack(pady=5)
    tk.Button(window, text="Quit", command=window.destroy).pack(pady=5)
