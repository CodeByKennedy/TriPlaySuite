import tkinter as tk
from tkinter import messagebox
import random

# Reusable Code --- Difficulty Selection Window --- 
def play_gui():
    # Difficulty selection
    diff_window = tk.Toplevel()
    diff_window.title("Select Difficulty")
    diff_window.geometry("300x200")

    tk.Label(diff_window, text="Choose Difficulty", font=("Arial", 14)).pack(pady=20)

    def start_game(max_number):
        diff_window.destroy()
        start_rng_game(max_number)

    tk.Button(diff_window, text="Easy (1-10)", width=20, command=lambda: start_game(10)).pack(pady=5)
    tk.Button(diff_window, text="Medium (1-50)", width=20, command=lambda: start_game(50)).pack(pady=5)
    tk.Button(diff_window, text="Hard (1-100)", width=20, command=lambda: start_game(100)).pack(pady=5)

def start_rng_game(max_number):
    window = tk.Toplevel()
    window.title("Random Number Guesser")
    window.geometry("350x250")

# Reusable Code --- RNG & Game Logic --- 
    number = random.randint(1, max_number)
    attempts = [0]

    tk.Label(window, text=f"Guess a number between 1 and {max_number}", font=("Arial", 12)).pack(pady=10)
    entry = tk.Entry(window)
    entry.pack(pady=5)

    score_label = tk.Label(window, text="Score: 0", font=("Arial", 12))
    score_label.pack(pady=5)

# Reusable Code --- Input Validation --- 
    def check_guess():
        guess = entry.get()
        try:
            guess = int(guess)
        except ValueError:
            messagebox.showwarning("Invalid input", "Enter a valid number.")
            return

        attempts[0] += 1

        if guess == number:
            # Calculate score: higher score for fewer attempts
            score = max_number - (attempts[0] - 1)  # example: subtract attempts
            messagebox.showinfo("Correct!", f"You guessed it in {attempts[0]} tries!\nScore: {score}")
            window.destroy()
        elif guess < number:
            messagebox.showinfo("Try Again", "Too low!")
        else:
            messagebox.showinfo("Try Again", "Too high!")

        entry.delete(0, tk.END)

# Reusable Code --- Quit Button --- 
    tk.Button(window, text="Guess", command=check_guess).pack(pady=5)
    tk.Button(window, text="Quit", command=window.destroy).pack(pady=5)
