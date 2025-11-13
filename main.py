import tkinter as tk
from tkinter import simpledialog, messagebox, ttk
from games import tic_tac_toe, rng_guesser, chess, scores

# ------------------------------
# User selection / login system
# ------------------------------

def select_user():
    """Let the player pick an existing user or create a new one."""
    all_scores = scores.get_all_scores()

    # If no users yet, just ask for a new one
    if not all_scores:
        name = simpledialog.askstring("New Player", "Enter your name:")
        if not name:
            return "Guest"
        scores.ensure_user(name)
        return name

    # Otherwise show selection window
    selector = tk.Toplevel(root)
    selector.title("Select Player")
    selector.geometry("320x320")
    selector.resizable(False, False)
    selector.grab_set()

    tk.Label(selector, text="Select Player", font=("Arial", 14)).pack(pady=10)

    lb = tk.Listbox(selector, activestyle="dotbox", height=8)
    users = sorted(all_scores.keys())
    for u in users:
        lb.insert(tk.END, u)
    lb.pack(fill="both", expand=True, padx=10, pady=5)

    if users:
        lb.select_set(0)

    chosen = {"name": None}

    def use_selected():
        sel = lb.curselection()
        if not sel:
            messagebox.showwarning("No selection", "Please select a user or create a new one.", parent=selector)
            return
        chosen["name"] = lb.get(sel[0])
        selector.destroy()

    def create_new():
        name = simpledialog.askstring("New Player", "Enter new player name:", parent=selector)
        if not name:
            return
        scores.ensure_user(name)
        chosen["name"] = name
        selector.destroy()

    btn_frame = tk.Frame(selector)
    btn_frame.pack(pady=8)

    tk.Button(btn_frame, text="Use Selected", width=12, command=use_selected).pack(side="left", padx=5)
    tk.Button(btn_frame, text="New Player", width=12, command=create_new).pack(side="left", padx=5)

    lb.bind("<Double-Button-1>", lambda e: use_selected())
    selector.bind("<Return>", lambda e: use_selected())
    selector.bind("<Escape>", lambda e: selector.destroy())

    selector.wait_window()

    if not chosen["name"]:
        return "Guest"
    return chosen["name"]


# ------------------------------
# Root window
# ------------------------------

root = tk.Tk()
root.title("TriPlay Suite")
root.geometry("420x540")
root.resizable(False, False)

# Login or select existing user
current_user = select_user()
scores.ensure_user(current_user)

# ------------------------------
# Game launch + stats functions
# ------------------------------

def start_tic_tac_toe():
    tic_tac_toe.play_gui(current_user)

def start_rng_guesser():
    rng_guesser.play_gui(current_user)

def start_chess():
    chess.play_gui(current_user)

def view_stats():
    user_stats = scores.get_user_scores(current_user)
    ttt = user_stats["tic_tac_toe"]
    rng_stat = user_stats["rng_guesser"]
    ch = user_stats["chess"]

    text = (
        f"Stats for {current_user}:\n\n"
        f"Tic Tac Toe:\n"
        f"  Games:  {ttt['games_played']}\n"
        f"  Wins:   {ttt['wins']}\n"
        f"  Losses: {ttt['losses']}\n"
        f"  Ties:   {ttt['ties']}\n\n"
        f"Random Number Guesser:\n"
        f"  Games:      {rng_stat['games_played']}\n"
        f"  Best Score: {rng_stat['best_score'] if rng_stat['best_score'] is not None else 'N/A'}\n\n"
        f"Chess (vs AI):\n"
        f"  Games:  {ch['games_played']}\n"
        f"  Wins:   {ch['wins']}\n"
        f"  Losses: {ch['losses']}\n"
    )

    messagebox.showinfo("Player Stats", text)

def view_global_scoreboard():
    all_scores = scores.get_all_scores()
    win = tk.Toplevel(root)
    win.title("Global Scoreboard")
    win.geometry("620x520")
    win.resizable(False, False)

    nb = ttk.Notebook(win)
    nb.pack(fill="both", expand=True, padx=10, pady=10)

    def make_tab(name):
        frame = tk.Frame(nb)
        nb.add(frame, text=name)
        label = tk.Label(frame, text="", justify="left", anchor="nw", font=("Courier New", 10))
        label.pack(fill="both", expand=True, padx=10, pady=10)
        return label

    overall_lbl = make_tab("Overall")
    ttt_lbl = make_tab("Tic Tac Toe")
    rng_lbl = make_tab("RNG Guesser")
    chess_lbl = make_tab("Chess")

    # Overall
    lines = []
    lines.append(f"{'User':12} | {'TTT W-L-T':12} | {'RNG Best':8} | {'Chess W-L':10}")
    lines.append("-"*60)
    for user, st in all_scores.items():
        t = st["tic_tac_toe"]
        r = st["rng_guesser"]
        c = st["chess"]
        ttt_str = f"{t['wins']}-{t['losses']}-{t['ties']}"
        rng_best = r["best_score"] if r["best_score"] is not None else "N/A"
        chess_str = f"{c['wins']}-{c['losses']}"
        lines.append(f"{user:12} | {ttt_str:12} | {str(rng_best):8} | {chess_str:10}")
    overall_lbl.config(text="\n".join(lines) if len(lines) > 2 else "No data yet.")

    # Tic Tac Toe leaderboard
    ttt_rows = []
    for user, st in all_scores.items():
        t = st["tic_tac_toe"]
        if t["games_played"] > 0:
            ttt_rows.append((user, t["wins"], t["losses"], t["ties"], t["games_played"]))
    ttt_rows.sort(key=lambda x: (-x[1], x[0]))

    lines = []
    lines.append(f"{'User':12} | {'Wins':4} | {'Losses':6} | {'Ties':4} | {'Games':5}")
    lines.append("-"*55)
    for user, w, l, ti, g in ttt_rows:
        lines.append(f"{user:12} | {w:4} | {l:6} | {ti:4} | {g:5}")
    ttt_lbl.config(text="\n".join(lines) if len(lines) > 2 else "No Tic Tac Toe games yet.")

    # RNG leaderboard
    rng_rows = []
    for user, st in all_scores.items():
        r = st["rng_guesser"]
        if r["games_played"] > 0 and r["best_score"] is not None:
            rng_rows.append((user, r["best_score"], r["games_played"]))
    rng_rows.sort(key=lambda x: (-x[1], x[0]))

    lines = []
    lines.append(f"{'User':12} | {'Best Score':10} | {'Games':5}")
    lines.append("-"*40)
    for user, best, g in rng_rows:
        lines.append(f"{user:12} | {best:10} | {g:5}")
    rng_lbl.config(text="\n".join(lines) if len(lines) > 2 else "No RNG games yet.")

    # Chess leaderboard
    chess_rows = []
    for user, st in all_scores.items():
        c = st["chess"]
        if c["games_played"] > 0:
            chess_rows.append((user, c["wins"], c["losses"], c["games_played"]))
    chess_rows.sort(key=lambda x: (-x[1], x[0]))

    lines = []
    lines.append(f"{'User':12} | {'Wins':4} | {'Losses':6} | {'Games':5}")
    lines.append("-"*45)
    for user, w, l, g in chess_rows:
        lines.append(f"{user:12} | {w:4} | {l:6} | {g:5}")
    chess_lbl.config(text="\n".join(lines) if len(lines) > 2 else "No Chess games yet.")

def change_user():
    global current_user
    new_user = select_user()
    scores.ensure_user(new_user)
    current_user = new_user
    user_label.config(text=f"Current user: {current_user}")

# ------------------------------
# Main menu UI
# ------------------------------

title_lbl = tk.Label(root, text="TriPlay Suite", font=("Arial", 22))
title_lbl.pack(pady=15)

user_label = tk.Label(root, text=f"Current user: {current_user}", font=("Arial", 10))
user_label.pack(pady=5)

buttons = [
    tk.Button(root, text="Tic Tac Toe", width=22, command=start_tic_tac_toe),
    tk.Button(root, text="Random Number Guesser", width=22, command=start_rng_guesser),
    tk.Button(root, text="Chess", width=22, command=start_chess),
    tk.Button(root, text="View My Stats", width=22, command=view_stats),
    tk.Button(root, text="Global Scoreboard", width=22, command=view_global_scoreboard),
    tk.Button(root, text="Change User", width=22, command=change_user),
    tk.Button(root, text="Exit", width=22, command=root.destroy),
]

for btn in buttons:
    btn.pack(pady=5)

# Keyboard + mouse navigation
current_index = [0]

def update_focus():
    try:
        buttons[current_index[0]].focus_set()
    except IndexError:
        pass

def move_up(event):
    current_index[0] = (current_index[0] - 1) % len(buttons)
    update_focus()

def move_down(event):
    current_index[0] = (current_index[0] + 1) % len(buttons)
    update_focus()

def press_enter_space(event):
    buttons[current_index[0]].invoke()

for idx, btn in enumerate(buttons):
    def on_enter(e, i=idx):
        current_index[0] = i
        buttons[i].focus_set()
    btn.bind("<Enter>", on_enter)

root.bind("<Up>", move_up)
root.bind("<Down>", move_down)
root.bind("<Return>", press_enter_space)
root.bind("<space>", press_enter_space)
root.bind("<Escape>", lambda e: root.destroy())

update_focus()
root.mainloop()
