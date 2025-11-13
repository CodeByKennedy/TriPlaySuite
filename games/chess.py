import pygame, sys, os, random
from pygame.locals import *

try:
    from . import scores
except ImportError:
    scores = None

BOARD_SIZE = 8
SQUARE_SIZE = 80
MARGIN = 20
STATUS_HEIGHT = 60  # taller bar

WINDOW_WIDTH = BOARD_SIZE * SQUARE_SIZE + MARGIN * 2
WINDOW_HEIGHT = BOARD_SIZE * SQUARE_SIZE + MARGIN * 2 + STATUS_HEIGHT

LIGHT = (240, 217, 181)
DARK = (181, 136, 99)
HIGHLIGHT = (100, 200, 250)
MOVE_COLOR = (142, 227, 143)
LAST_MOVE_COLOR = (250, 250, 120)
TEXT_COLOR = (0, 0, 0)

PIECE_IMAGES = {}
ASSET_PATH = os.path.join(os.path.dirname(__file__), "chess_assets")

if os.path.exists(ASSET_PATH):
    for piece in [
        "wK","wQ","wR","wB","wN","wP",
        "bK","bQ","bR","bB","bN","bP"
    ]:
        path = os.path.join(ASSET_PATH, piece + ".png")
        if os.path.exists(path):
            img = pygame.image.load(path)
            PIECE_IMAGES[piece] = pygame.transform.smoothscale(
                img, (SQUARE_SIZE, SQUARE_SIZE)
            )

PIECE_VALUE = {"K": 0, "Q": 9, "R": 5, "B": 3, "N": 3, "P": 1}


def starting_board():
    return [
        ["bR","bN","bB","bQ","bK","bB","bN","bR"],
        ["bP"]*8,
        [" "]*8,
        [" "]*8,
        [" "]*8,
        [" "]*8,
        ["wP"]*8,
        ["wR","wN","wB","wQ","wK","wB","wN","wR"]
    ]


def piece_moves(board, pos):
    r, c = pos
    p = board[r][c]
    moves = []
    if p == " ":
        return moves
    color = p[0]

    if p[1] == "P":
        direction = -1 if color == "w" else 1
        start_row = 6 if color == "w" else 1
        nr = r + direction
        if 0 <= nr < 8 and board[nr][c] == " ":
            moves.append((nr, c))
        nr2 = r + 2 * direction
        if (
            r == start_row and 0 <= nr2 < 8
            and board[nr][c] == " "
            and board[nr2][c] == " "
        ):
            moves.append((nr2, c))
        for dc in (-1, 1):
            nr, nc = r + direction, c + dc
            if (
                0 <= nr < 8 and 0 <= nc < 8
                and board[nr][nc] != " "
                and board[nr][nc][0] != color
            ):
                moves.append((nr, nc))

    elif p[1] == "N":
        for dr, dc in [
            (-2, -1), (-2, 1),
            (-1, -2), (-1, 2),
            (1, -2), (1, 2),
            (2, -1), (2, 1)
        ]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 8 and 0 <= nc < 8:
                if board[nr][nc] == " " or board[nr][nc][0] != color:
                    moves.append((nr, nc))

    elif p[1] == "K":
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < 8 and 0 <= nc < 8:
                    if board[nr][nc] == " " or board[nr][nc][0] != color:
                        moves.append((nr, nc))

    elif p[1] in "QRB":
        if p[1] == "Q":
            directions = [
                (-1,0),(1,0),(0,-1),(0,1),
                (-1,-1),(1,-1),(-1,1),(1,1)
            ]
        elif p[1] == "R":
            directions = [(-1,0),(1,0),(0,-1),(0,1)]
        else:
            directions = [(-1,-1),(1,-1),(-1,1),(1,1)]
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            while 0 <= nr < 8 and 0 <= nc < 8:
                if board[nr][nc] == " ":
                    moves.append((nr, nc))
                else:
                    if board[nr][nc][0] != color:
                        moves.append((nr, nc))
                    break
                nr += dr
                nc += dc

    return moves


def all_legal_moves(board, turn):
    moves = []
    for r in range(8):
        for c in range(8):
            p = board[r][c]
            if p != " " and p[0] == turn:
                for dest in piece_moves(board, (r, c)):
                    moves.append(((r, c), dest))
    return moves


def make_move(board, from_pos, to_pos):
    fr, fc = from_pos
    tr, tc = to_pos
    board[tr][tc] = board[fr][fc]
    board[fr][fc] = " "
    if board[tr][tc][1] == "P" and (tr == 0 or tr == 7):
        board[tr][tc] = board[tr][tc][0] + "Q"


def check_for_winner(board, turn):
    moves = all_legal_moves(board, turn)
    kings = [p for row in board for p in row if p.endswith("K")]
    if len(kings) < 2:
        if any("wK" in row for row in board):
            return "", True, "w"
        elif any("bK" in row for row in board):
            return "", True, "b"
        else:
            return "No kings left", True, None
    if not moves:
        return "Stalemate!", True, None
    return ("White to move" if turn == "w" else "Black to move"), False, None


def ai_do_move(board, mode):
    moves = all_legal_moves(board, "b")
    if not moves:
        return None
    if mode == "easy":
        mv = random.choice(moves)
    else:
        best_score = -1
        best_move = None
        for f, t in moves:
            target = board[t[0]][t[1]]
            score = PIECE_VALUE.get(target[1], 0) if target != " " else 0
            if score > best_score:
                best_score = score
                best_move = (f, t)
        mv = best_move if best_move else random.choice(moves)
    make_move(board, *mv)
    return mv


def draw_board(screen, board, selected, legal, last_move, status_msg, winner):
    screen.fill((100, 100, 100))
    last_from = last_to = None
    if last_move:
        last_from, last_to = last_move

    for r in range(8):
        for c in range(8):
            rect = pygame.Rect(
                c * SQUARE_SIZE + MARGIN,
                r * SQUARE_SIZE + MARGIN,
                SQUARE_SIZE,
                SQUARE_SIZE
            )
            color = LIGHT if (r + c) % 2 == 0 else DARK
            pygame.draw.rect(screen, color, rect)

            if last_from and (r, c) in (last_from, last_to):
                pygame.draw.rect(screen, LAST_MOVE_COLOR, rect, 4)
            if selected and (r, c) == selected:
                pygame.draw.rect(screen, HIGHLIGHT, rect, 4)
            if (r, c) in legal:
                pygame.draw.rect(screen, MOVE_COLOR, rect, 4)

            piece = board[r][c]
            if piece in PIECE_IMAGES:
                screen.blit(PIECE_IMAGES[piece], rect.topleft)

    pygame.draw.rect(
        screen,
        (230, 230, 230),
        (0, WINDOW_HEIGHT - STATUS_HEIGHT, WINDOW_WIDTH, STATUS_HEIGHT)
    )

    main_font = pygame.font.SysFont(None, 28)
    small_font = pygame.font.SysFont(None, 22)

    status_text = main_font.render(status_msg, True, (0, 0, 0))
    commands_text = small_font.render(
        "[R] Play Again   [D] Change Mode   [Esc] Main Menu",
        True,
        (0, 0, 0),
    )

    status_y = WINDOW_HEIGHT - STATUS_HEIGHT + 6
    commands_y = status_y + 24

    screen.blit(status_text, (10, status_y))
    screen.blit(commands_text, (10, commands_y))

    if winner:
        winner_label = "White wins!" if winner == "w" else "Black wins!"
        win_surf = main_font.render(winner_label, True, (220, 0, 0))
        screen.blit(
            win_surf,
            (WINDOW_WIDTH - win_surf.get_width() - 10, status_y),
        )


def play_pygame(username=None):
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Chess")
    clock = pygame.time.Clock()

    def reset_state():
        board = starting_board()
        selected = None
        legal = []
        last_move = None
        turn = "w"
        msg, end, winner = check_for_winner(board, turn)
        return board, selected, legal, last_move, turn, msg, end, winner

    while True:
        board, selected, legal, last_move, turn, status_msg, status_end, winner = reset_state()

        mode = "two"
        choosing = True
        options = ["Two Player", "Easy AI", "Hard AI"]
        mode_ids = ["two", "easy", "hard"]
        sel = 0
        menu_font = pygame.font.SysFont(None, 48)

        def get_option_rects():
            rects = []
            for i in range(3):
                rect = pygame.Rect(
                    WINDOW_WIDTH // 2 - 150,
                    150 + i * 90,
                    300,
                    70
                )
                rects.append(rect)
            return rects

        while choosing:
            screen.fill((220, 220, 220))
            mouse = pygame.mouse.get_pos()

            title = menu_font.render("Select Game Mode", True, TEXT_COLOR)
            screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 50))

            rects = get_option_rects()
            for i, rect in enumerate(rects):
                if rect.collidepoint(mouse):
                    sel = i
                color = (120, 200, 240) if sel == i else (200, 200, 200)
                pygame.draw.rect(screen, color, rect, border_radius=16)

                label = menu_font.render(options[i], True, TEXT_COLOR)
                screen.blit(
                    label,
                    (
                        rect.centerx - label.get_width() // 2,
                        rect.centery - label.get_height() // 2,
                    ),
                )

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    return
                if event.type == KEYDOWN:
                    if event.key == K_UP:
                        sel = (sel - 1) % 3
                    elif event.key == K_DOWN:
                        sel = (sel + 1) % 3
                    elif event.key in (K_RETURN, K_SPACE):
                        mode = mode_ids[sel]
                        choosing = False
                    elif event.key == K_ESCAPE:
                        pygame.quit()
                        return
                if event.type == MOUSEBUTTONDOWN and event.button == 1:
                    for i, rect in enumerate(rects):
                        if rect.collidepoint(event.pos):
                            mode = mode_ids[i]
                            choosing = False
                            break

        running = True
        game_recorded = False
        stats_enabled = (scores is not None and username)

        while running:
            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    return
                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:
                        pygame.display.quit()
                        return
                    if event.key == K_r:
                        board, selected, legal, last_move, turn, status_msg, status_end, winner = reset_state()
                        game_recorded = False
                    if event.key == K_d:
                        running = False
                if (
                    event.type == MOUSEBUTTONDOWN
                    and (mode == "two" or turn == "w")
                    and not status_end
                    and event.button == 1
                ):
                    mx, my = event.pos
                    c = (mx - MARGIN) // SQUARE_SIZE
                    r = (my - MARGIN) // SQUARE_SIZE
                    if 0 <= r < 8 and 0 <= c < 8:
                        if selected is None:
                            if board[r][c] != " " and board[r][c][0] == turn:
                                selected = (r, c)
                                legal = piece_moves(board, (r, c))
                        else:
                            if (r, c) in legal:
                                make_move(board, selected, (r, c))
                                last_move = (selected, (r, c))
                                selected = None
                                legal = []
                                turn = "b" if turn == "w" else "w"
                            elif board[r][c] != " " and board[r][c][0] == turn:
                                selected = (r, c)
                                legal = piece_moves(board, (r, c))
                            else:
                                selected = None
                                legal = []

            if turn == "b" and mode in ("easy", "hard") and not status_end:
                pygame.time.delay(200)
                mv = ai_do_move(board, mode)
                if mv:
                    last_move = mv
                turn = "w"

            status_msg, status_end, winner = check_for_winner(board, turn)

            if status_end and not game_recorded and mode in ("easy", "hard") and stats_enabled:
                if winner == "w":
                    scores.update_chess(username, "win")
                elif winner == "b":
                    scores.update_chess(username, "loss")
                game_recorded = True

            draw_board(screen, board, selected, legal, last_move, status_msg, winner)
            pygame.display.flip()
            clock.tick(60)


def play_gui(username=None):
    play_pygame(username)
