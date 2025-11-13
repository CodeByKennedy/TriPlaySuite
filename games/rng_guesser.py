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
    pygame.display.set_caption("RNG Guesser - Select Difficulty")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont(None, 52)
    small_font = pygame.font.SysFont(None, 36)

    options = ["Easy (1–10)", "Medium (1–50)", "Hard (1–100)"]
    ranges = [(1, 10), (1, 50), (1, 100)]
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

        title = font.render("Select Difficulty", True, (0, 0, 0))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 40))

        rects = get_rects()
        for i, rect in enumerate(rects):
            if rect.collidepoint(mouse_pos):
                sel = i
            color = (120, 200, 240) if sel == i else (200, 200, 200)
            pygame.draw.rect(screen, color, rect, border_radius=16)

            label = small_font.render(options[i], True, (0, 0, 0))
            screen.blit(
                label,
                (rect.centerx - label.get_width() // 2,
                 rect.centery - label.get_height() // 2),
            )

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
                    start_rng_game(username, ranges[sel])
                    return
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(rects):
                    if rect.collidepoint(event.pos):
                        pygame.quit()
                        start_rng_game(username, ranges[i])
                        return


def start_rng_game(username, num_range):
    low, high = num_range
    secret = random.randint(low, high)

    win = tk.Toplevel()
    win.title("Random Number Guesser")
    win.geometry("420x450")
    win.resizable(False, False)
    win.after(50, win.focus_force)

    attempts = [0]

    tk.Label(
        win,
        text=f"Guess a number between {low} and {high}",
        font=("Arial", 14),
    ).pack(pady=15)

    entry = tk.Entry(win, font=("Arial", 16), justify="center")
    entry.pack(pady=10)
    entry.focus_set()

    result_label = tk.Label(win, text="", font=("Arial", 12))
    result_label.pack(pady=10)

    def submit_guess():
        guess_text = entry.get().strip()
        if not guess_text.isdigit():
            result_label.config(text="Enter a valid number.")
            return
        guess = int(guess_text)
        attempts[0] += 1

        if guess < secret:
            result_label.config(text="Too low.")
        elif guess > secret:
            result_label.config(text="Too high.")
        else:
            result_label.config(text=f"Correct in {attempts[0]} tries!")
            if scores and username:
                scores.update_rng(username, attempts[0])
            messagebox.showinfo(
                "Correct!",
                f"You guessed the number {secret} in {attempts[0]} tries.",
                parent=win,
            )

    entry.bind("<Return>", lambda e: submit_guess())

    tk.Button(
        win,
        text="Submit Guess",
        font=("Arial", 14),
        width=16,
        height=2,
        bd=3,
        relief="raised",
        command=submit_guess,
    ).pack(pady=10)

    controls = tk.Frame(win)
    controls.pack(pady=10, fill="x")

    def play_again():
        win.destroy()
        start_rng_game(username, num_range)

    def change_difficulty():
        win.destroy()
        play_gui(username)

    tk.Button(
        controls,
        text="New Round",
        font=("Arial", 14),
        width=20,
        height=2,
        bd=3,
        relief="raised",
        command=play_again,
    ).pack(pady=5, fill="x")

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
