import tkinter as tk
from games import tic_tac_toe, rng_guesser, chess  # import game modules

# --- Fix chess alias so main menu can call play_gui() ---
# The chess module uses play_pygame(), but the menu expects play_gui()
chess.play_gui = chess.play_pygame  

# Initialize the main Tkinter window
root = tk.Tk()
root.title("TriPlay Suite")
root.geometry("400x450")  # slightly taller to fit all buttons

# --- Functions to launch each game ---
# Each function calls the corresponding game's GUI function
def start_tic_tac_toe():
    tic_tac_toe.play_gui()

def start_rng_guesser():
    rng_guesser.play_gui()

def start_chess():
    chess.play_gui()  

# --- GUI Setup ---
# Main title label
tk.Label(root, text="TriPlay Suite", font=("Arial", 20)).pack(pady=20)

# --- Buttons for the menu ---
# Clicking a button launches the corresponding game
buttons = [
    tk.Button(root, text="Tic Tac Toe", width=20, command=start_tic_tac_toe),
    tk.Button(root, text="Random Number Guesser", width=20, command=start_rng_guesser),
    tk.Button(root, text="Chess", width=20, command=start_chess),
    tk.Button(root, text="Exit", width=20, command=root.destroy)  # closes the app
]

# Pack buttons vertically with spacing
for btn in buttons:
    btn.pack(pady=10)

# --- Keyboard navigation setup ---
# Track which button is currently selected for arrow key navigation
current_index = [0]  

def update_focus():
    # Focus on the currently selected button
    buttons[current_index[0]].focus_set()

def move_up(event):
    # Move selection up; wrap to bottom if at top
    current_index[0] = (current_index[0] - 1) % len(buttons)
    update_focus()

def move_down(event):
    # Move selection down; wrap to top if at bottom
    current_index[0] = (current_index[0] + 1) % len(buttons)
    update_focus()

def press_enter_space(event):
    # Simulate pressing the focused button
    buttons[current_index[0]].invoke()

# Bind arrow keys and Enter/Space to navigation functions
root.bind("<Up>", move_up)
root.bind("<Down>", move_down)
root.bind("<Return>", press_enter_space)
root.bind("<space>", press_enter_space)

# Set initial focus on the first button
update_focus()

# Start the Tkinter main loop
root.mainloop()
