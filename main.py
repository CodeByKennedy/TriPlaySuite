import tkinter as tk
from games import tic_tac_toe, rng_guesser, chess  # added chess

# --- Fix chess alias so play_gui exists ---
chess.play_gui = chess.play_pygame  # This ensures main menu can call chess.play_gui()

root = tk.Tk()
root.title("TriPlay Suite")
root.geometry("400x450")  # slightly taller for extra button

# --- Functions to start each game ---
#REUSABLE CODE START --- Game Launcher Settings ---
def start_tic_tac_toe():
    tic_tac_toe.play_gui()

def start_rng_guesser():
    rng_guesser.play_gui()

def start_chess():
    chess.play_gui()  

# --- GUI Setup ---
tk.Label(root, text="TriPlay Suite", font=("Arial", 20)).pack(pady=20)

#REUSUABLE CODE --- Button & Menu System ---
buttons = [
    tk.Button(root, text="Tic Tac Toe", width=20, command=start_tic_tac_toe),
    tk.Button(root, text="Random Number Guesser", width=20, command=start_rng_guesser),
    tk.Button(root, text="Chess", width=20, command=start_chess),  # added chess button
    tk.Button(root, text="Exit", width=20, command=root.destroy)
]

for btn in buttons:
    btn.pack(pady=10)

#REUSUABLE CODE  --- Keyboard Navigation ---
current_index = [0]  # track selected button

def update_focus():
    buttons[current_index[0]].focus_set()

def move_up(event):
    current_index[0] = (current_index[0] - 1) % len(buttons)
    update_focus()

def move_down(event):
    current_index[0] = (current_index[0] + 1) % len(buttons)
    update_focus()

def press_enter_space(event):
    buttons[current_index[0]].invoke()  # simulate button press

#REUSABLE CODE --- Event Binding System ---
root.bind("<Up>", move_up)
root.bind("<Down>", move_down)
root.bind("<Return>", press_enter_space)
root.bind("<space>", press_enter_space)

# Set initial focus
update_focus()

root.mainloop()
