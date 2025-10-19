import tkinter as tk
from tkinter import messagebox
import random

# --- Entry point for the Tic Tac Toe GUI ---
def play_gui():
    # Mode Selection Window
    mode_window = tk.Toplevel()
    mode_window.title("Select Mode")
    mode_window.geometry("300x200")
    tk.Label(mode_window, text="Select Game Mode", font=("Arial", 14)).pack(pady=20)

    # Function to start the game in the chosen mode
    def start_game(mode):
        mode_window.destroy()  # close mode selection
        tic_tac_toe_game(mode)  # launch game window

    # Buttons for different game modes
    tk.Button(mode_window, text="Two Player", width=20, command=lambda: start_game("two")).pack(pady=5)
    tk.Button(mode_window, text="Play vs AI (Easy)", width=20, command=lambda: start_game("easy_ai")).pack(pady=5)
    tk.Button(mode_window, text="Play vs AI (Medium)", width=20, command=lambda: start_game("medium_ai")).pack(pady=5)


# --- Main Tic Tac Toe Game Function ---
def tic_tac_toe_game(mode):
    # Create game window
    window = tk.Toplevel()
    window.title("Tic Tac Toe")
    window.geometry("300x350")

    # Initialize empty board and button references
    board = [[" "]*3 for _ in range(3)]
    buttons = [[None]*3 for _ in range(3)]
    turn = [0]  # Track turns: 0 = X, 1 = O

    # Check if a player has won
    def check_winner(player):
        for i in range(3):
            # Check rows and columns
            if all([board[i][j] == player for j in range(3)]): return True
            if all([board[j][i] == player for j in range(3)]): return True
        # Check diagonals
        if all([board[i][i] == player for i in range(3)]): return True
        if all([board[i][2-i] == player for i in range(3)]): return True
        return False

    # --- AI Move Logic ---
    def ai_move():
        empty = [(r, c) for r in range(3) for c in range(3) if board[r][c] == " "]

        if mode == "easy_ai":
            # Easy AI: just pick a random empty spot
            if empty:
                r, c = random.choice(empty)
                board[r][c] = "O"
                buttons[r][c].config(text="O")

        elif mode == "medium_ai":
            # Medium AI: try to win, then block, otherwise random
            # 1. Win if possible
            for r in range(3):
                for c in range(3):
                    if board[r][c] == " ":
                        board[r][c] = "O"
                        if check_winner("O"):
                            buttons[r][c].config(text="O")
                            return
                        board[r][c] = " "
            # 2. Block player win
            for r in range(3):
                for c in range(3):
                    if board[r][c] == " ":
                        board[r][c] = "X"
                        if check_winner("X"):
                            board[r][c] = "O"
                            buttons[r][c].config(text="O")
                            return
                        board[r][c] = " "
            # 3. Random move if no immediate win or block
            if empty:
                r, c = random.choice(empty)
                board[r][c] = "O"
                buttons[r][c].config(text="O")

    # --- Handle a cell click ---
    def click(row, col):
        if board[row][col] != " ":
            return  # ignore clicks on filled cells

        # Determine current player
        player = "X" if turn[0] % 2 == 0 else "O"

        # --- Two-player mode ---
        if mode == "two":
            board[row][col] = player
            buttons[row][col].config(text=player)

            if check_winner(player):
                messagebox.showinfo("Game Over", f"Player {player} wins!")
                window.destroy()
                return
            elif all(board[r][c] != " " for r in range(3) for c in range(3)):
                messagebox.showinfo("Game Over", "It's a tie!")
                window.destroy()
                return

            turn[0] += 1

        # --- Player vs AI mode ---
        else:
            # Player move
            board[row][col] = "X"
            buttons[row][col].config(text="X")

            if check_winner("X"):
                messagebox.showinfo("Game Over", "You win!")
                window.destroy()
                return
            elif all(board[r][c] != " " for r in range(3) for c in range(3)):
                messagebox.showinfo("Game Over", "It's a tie!")
                window.destroy()
                return

            turn[0] += 1

            # AI move
            ai_move()

            if check_winner("O"):
                messagebox.showinfo("Game Over", "AI wins!")
                window.destroy()
                return
            elif all(board[r][c] != " " for r in range(3) for c in range(3)):
                messagebox.showinfo("Game Over", "It's a tie!")
                window.destroy()
                return

            turn[0] += 1

    # --- Create the 3x3 button grid ---
    for i in range(3):
        for j in range(3):
            buttons[i][j] = tk.Button(
                window, text=" ", width=5, height=2, font=("Arial", 24),
                command=lambda r=i, c=j: click(r, c)
            )
            buttons[i][j].grid(row=i, column=j)

    # --- Quit button ---
    tk.Button(window, text="Quit", command=window.destroy).grid(row=3, column=0, columnspan=3, pady=10)
