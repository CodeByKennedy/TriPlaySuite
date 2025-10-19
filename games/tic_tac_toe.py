import tkinter as tk
from tkinter import messagebox
import random


#REUSABLE CODE --- Mode Selection ---
def play_gui():
    # Step 1: Mode Selection Window
    mode_window = tk.Toplevel()
    mode_window.title("Select Mode")
    mode_window.geometry("300x200")
    tk.Label(mode_window, text="Select Game Mode", font=("Arial", 14)).pack(pady=20)

    def start_game(mode):
        mode_window.destroy()
        tic_tac_toe_game(mode)

    tk.Button(mode_window, text="Two Player", width=20, command=lambda: start_game("two")).pack(pady=5)
    tk.Button(mode_window, text="Play vs AI (Easy)", width=20, command=lambda: start_game("easy_ai")).pack(pady=5)
    tk.Button(mode_window, text="Play vs AI (Medium)", width=20, command=lambda: start_game("medium_ai")).pack(pady=5)



#REUSABLE CODE --- Tic Tac Toe Game Function ---
def tic_tac_toe_game(mode):
    window = tk.Toplevel()
    window.title("Tic Tac Toe")
    window.geometry("300x350")

    board = [[" "]*3 for _ in range(3)]
    buttons = [[None]*3 for _ in range(3)]
    turn = [0]  # 0 = X, 1 = O

    def check_winner(player):
        for i in range(3):
            if all([board[i][j]==player for j in range(3)]): return True
            if all([board[j][i]==player for j in range(3)]): return True
        if all([board[i][i]==player for i in range(3)]): return True
        if all([board[i][2-i]==player for i in range(3)]): return True
        return False

    # --- AI Logic ---
    def ai_move():
        if mode == "easy_ai":
            empty = [(r,c) for r in range(3) for c in range(3) if board[r][c]==" "]
            if empty:
                r, c = random.choice(empty)
                board[r][c] = "O"
                buttons[r][c].config(text="O")
        elif mode == "medium_ai":
            # Medium AI: try to win or block
            # 1. Win if possible
            for r in range(3):
                for c in range(3):
                    if board[r][c]==" ":
                        board[r][c] = "O"
                        if check_winner("O"):
                            buttons[r][c].config(text="O")
                            return
                        board[r][c] = " "
            # 2. Block player win
            for r in range(3):
                for c in range(3):
                    if board[r][c]==" ":
                        board[r][c] = "X"
                        if check_winner("X"):
                            board[r][c] = "O"
                            buttons[r][c].config(text="O")
                            return
                        board[r][c] = " "
            # 3. Else random
            empty = [(r,c) for r in range(3) for c in range(3) if board[r][c]==" "]
            if empty:
                r, c = random.choice(empty)
                board[r][c] = "O"
                buttons[r][c].config(text="O")

    # --- Click Handler ---
    def click(row, col):
        if board[row][col] != " ":
            return
        player = "X" if turn[0]%2==0 else "O"

        # Two-player mode
        if mode == "two":
            board[row][col] = player
            buttons[row][col].config(text=player)
            if check_winner(player):
                messagebox.showinfo("Game Over", f"Player {player} wins!")
                window.destroy()
                return
            elif all(board[r][c]!=" " for r in range(3) for c in range(3)):
                messagebox.showinfo("Game Over", "It's a tie!")
                window.destroy()
                return
            turn[0] += 1

        # Player vs AI
        else:
            board[row][col] = "X"
            buttons[row][col].config(text="X")
            if check_winner("X"):
                messagebox.showinfo("Game Over", "You win!")
                window.destroy()
                return
            elif all(board[r][c]!=" " for r in range(3) for c in range(3)):
                messagebox.showinfo("Game Over", "It's a tie!")
                window.destroy()
                return
            turn[0] += 1
            ai_move()
            if check_winner("O"):
                messagebox.showinfo("Game Over", "AI wins!")
                window.destroy()
                return
            elif all(board[r][c]!=" " for r in range(3) for c in range(3)):
                messagebox.showinfo("Game Over", "It's a tie!")
                window.destroy()
                return
            turn[0] += 1

    # Reusable code --- Create Buttons & Grid ---
    for i in range(3):
        for j in range(3):
            buttons[i][j] = tk.Button(window, text=" ", width=5, height=2,
                                      font=("Arial", 24),
                                      command=lambda r=i, c=j: click(r,c))
            buttons[i][j].grid(row=i, column=j)

# Reusable Code --- Quit Button --- 
    tk.Button(window, text="Quit", command=window.destroy).grid(row=3, column=0, columnspan=3, pady=10)
