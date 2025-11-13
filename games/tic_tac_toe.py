import tkinter as tk
from tkinter import messagebox
import random

try:
    from . import scores
except ImportError:
    scores = None


def play_gui(username):
    import pygame

    pygame.init()
    WIDTH, HEIGHT = 480, 420
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tic Tac Toe - Select Mode")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont(None, 52)
    small_font = pygame.font.SysFont(None, 36)

    options = ["Two Player", "Easy AI", "Medium AI"]
    modes = ["two", "easy_ai", "medium_ai"]
    sel = 0

    def get_rects():
        rects = []
        for i in range(3):
            rect = pygame.Rect(WIDTH // 2 - 180, 140 + i * 90, 360, 70)
            rects.append(rect)
        return rects

    while True:
        screen.fill((230, 230, 230))
        mouse_pos = pygame.mouse.get_pos()

        title = font.render("Select Game Mode", True, (0, 0, 0))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 40))

        rects = get_rects()
        for i, rect in enumerate(rects):
            if rect.collidepoint(mouse_pos):
                sel = i
            color = (120, 200, 240) if sel == i else (200, 200, 200)
            pygame.draw.rect(screen, color, rect, border_radius=16)
            label = small_font.render(options[i], True, (0, 0, 0))
            screen.blit(label, (rect.centerx - label.get_width() // 2,
                                rect.centery - label.get_height() // 2))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    sel = (sel - 1) % 3
                elif event.key == pygame.K_DOWN:
                    sel = (sel + 1) % 3
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    pygame.quit()
                    tic_tac_toe_game(modes[sel], username)
                    return
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(rects):
                    if rect.collidepoint(event.pos):
                        pygame.quit()
                        tic_tac_toe_game(modes[i], username)
                        return


def tic_tac_toe_game(mode, username):
    win = tk.Toplevel()
    win.title("Tic Tac Toe")
    win.geometry("450x600")
    win.resizable(False, False)
    win.after(50, win.focus_force)

    board = [[" "] * 3 for _ in range(3)]
    btns = [[None] * 3 for _ in range(3)]
    turn = [0]
    game_over = [False]

    def check_winner(p):
        for i in range(3):
            if all(board[i][j] == p for j in range(3)):
                return True
            if all(board[j][i] == p for j in range(3)):
                return True
        if all(board[i][i] == p for i in range(3)):
            return True
        if all(board[i][2 - i] == p for i in range(3)):
            return True
        return False

    def board_full():
        return all(board[r][c] != " " for r in range(3) for c in range(3))

    def reset_board():
        for r in range(3):
            for c in range(3):
                board[r][c] = " "
                btns[r][c].config(text=" ")
        turn[0] = 0
        game_over[0] = False

    def ai_move():
        if game_over[0]:
            return
        empty = [(r, c) for r in range(3) for c in range(3) if board[r][c] == " "]
        if not empty:
            return
        if mode == "easy_ai":
            r, c = random.choice(empty)
            board[r][c] = "O"
            btns[r][c].config(text="O")
            return
        for r, c in empty:
            board[r][c] = "O"
            if check_winner("O"):
                btns[r][c].config(text="O")
                return
            board[r][c] = " "
        for r, c in empty:
            board[r][c] = "X"
            if check_winner("X"):
                board[r][c] = "O"
                btns[r][c].config(text="O")
                return
            board[r][c] = " "
        if board[1][1] == " ":
            board[1][1] = "O"
            btns[1][1].config(text="O")
            return
        corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
        open_corners = [(r, c) for r, c in corners if board[r][c] == " "]
        if open_corners:
            r, c = random.choice(open_corners)
            board[r][c] = "O"
            btns[r][c].config(text="O")
            return
        r, c = random.choice(empty)
        board[r][c] = "O"
        btns[r][c].config(text="O")

    def click(r, c):
        if game_over[0]:
            return
        if board[r][c] != " ":
            return
        if mode == "two":
            p = "X" if turn[0] % 2 == 0 else "O"
            board[r][c] = p
            btns[r][c].config(text=p)
            if check_winner(p):
                messagebox.showinfo("Game Over", f"{p} wins!", parent=win)
                game_over[0] = True
                return
            if board_full():
                messagebox.showinfo("Tie", "It's a tie!", parent=win)
                game_over[0] = True
                return
            turn[0] += 1
            return
        board[r][c] = "X"
        btns[r][c].config(text="X")
        if check_winner("X"):
            messagebox.showinfo("Victory", "You win!", parent=win)
            game_over[0] = True
            if scores and username:
                scores.update_tictactoe(username, "win")
            return
        if board_full():
            messagebox.showinfo("Tie", "It's a tie!", parent=win)
            game_over[0] = True
            if scores and username:
                scores.update_tictactoe(username, "tie")
            return
        ai_move()
        if check_winner("O"):
            messagebox.showinfo("Game Over", "AI wins!", parent=win)
            game_over[0] = True
            if scores and username:
                scores.update_tictactoe(username, "loss")
            return
        if board_full():
            messagebox.showinfo("Tie", "It's a tie!", parent=win)
            game_over[0] = True
            if scores and username:
                scores.update_tictactoe(username, "tie")
            return

    board_frame = tk.Frame(win)
    board_frame.pack(pady=40)

    for r in range(3):
        for c in range(3):
            btns[r][c] = tk.Button(
                board_frame,
                text=" ",
                width=4,
                height=2,
                font=("Arial", 32),
                command=lambda rr=r, cc=c: click(rr, cc),
            )
            btns[r][c].grid(row=r, column=c, padx=8, pady=8)

    controls = tk.Frame(win)
    controls.pack(pady=10, fill="x")

    tk.Button(
        controls,
        text="Play Again",
        font=("Arial", 14),
        width=20,
        height=2,
        bd=3,
        relief="raised",
        command=reset_board,
    ).pack(pady=5, fill="x")

    def change_difficulty():
        win.destroy()
        play_gui(username)

    tk.Button(
        controls,
        text="Change Difficulty",
        font=("Arial", 14),
        width=20,
        height=2,
        bd=3,
        relief="raised",
        command=change_difficulty,
    ).pack(pady=5, fill="x")

    tk.Button(
        controls,
        text="Back to Main Menu",
        font=("Arial", 14),
        width=20,
        height=2,
        bd=3,
        relief="raised",
        command=win.destroy,
    ).pack(pady=5, fill="x")

    win.bind("<Escape>", lambda e: win.destroy())
