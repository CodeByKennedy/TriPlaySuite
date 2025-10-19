import pygame, sys, os, random
from pygame.locals import *

# --- Board Settings ---
BOARD_SIZE = 8
SQUARE_SIZE = 80
MARGIN = 20
STATUS_HEIGHT = 40

WINDOW_WIDTH = BOARD_SIZE * SQUARE_SIZE + MARGIN * 2
WINDOW_HEIGHT = BOARD_SIZE * SQUARE_SIZE + MARGIN * 2 + STATUS_HEIGHT

# --- Colors ---
LIGHT = (240, 217, 181)       # Light square
DARK = (181, 136, 99)         # Dark square
HIGHLIGHT = (100, 200, 250)   # Highlight selected piece
MOVE_COLOR = (142, 227, 143)  # Highlight legal moves
TEXT_COLOR = (0, 0, 0)

# --- Load piece images ---
PIECE_IMAGES = {}
ASSET_PATH = os.path.join(os.path.dirname(__file__), "chess_assets")

# Chess piece images from Green Chess: https://greenchess.net/info.php?item=downloads
for piece in ["wK","wQ","wR","wB","wN","wP","bK","bQ","bR","bB","bN","bP"]:
    img = pygame.image.load(os.path.join(ASSET_PATH, piece + ".png"))
    PIECE_IMAGES[piece] = pygame.transform.smoothscale(img, (SQUARE_SIZE, SQUARE_SIZE))

# --- Piece values used by AI ---
PIECE_VALUE = {"K":0,"Q":9,"R":5,"B":3,"N":3,"P":1}

# --- Initialize the starting board ---
def starting_board():
    """Return a 2D list representing the initial chess board."""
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

# --- Generate legal moves for a piece ---
def piece_moves(board,pos):
    """Return a list of legal moves for the piece at position `pos`."""
    r, c = pos
    p = board[r][c]
    moves = []
    if p == " ":
        return moves

    color = p[0]

    # Pawn moves
    if p[1] == "P":
        dir = -1 if color == "w" else 1
        start_row = 6 if color=="w" else 1
        # forward 1
        if 0 <= r+dir < 8 and board[r+dir][c] == " ":
            moves.append((r+dir,c))
        # forward 2 from starting row
        if r == start_row and board[r+dir][c] == " " and board[r+dir*2][c] == " ":
            moves.append((r+dir*2,c))
        # diagonal captures
        for dc in [-1,1]:
            if 0 <= c+dc < 8 and 0 <= r+dir < 8 and board[r+dir][c+dc] != " " and board[r+dir][c+dc][0] != color:
                moves.append((r+dir,c+dc))

    # Knight moves
    elif p[1] == "N":
        for dr, dc in [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 8 and 0 <= nc < 8 and (board[nr][nc] == " " or board[nr][nc][0] != color):
                moves.append((nr,nc))

    # King moves
    elif p[1] == "K":
        for dr in [-1,0,1]:
            for dc in [-1,0,1]:
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r+dr, c+dc
                if 0 <= nr < 8 and 0 <= nc < 8 and (board[nr][nc] == " " or board[nr][nc][0] != color):
                    moves.append((nr,nc))

    # Rook, Bishop, Queen moves
    elif p[1] in "QRB":
        directions = []
        if p[1] == "Q": directions = [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,-1),(-1,1),(1,1)]
        elif p[1] == "R": directions = [(-1,0),(1,0),(0,-1),(0,1)]
        elif p[1] == "B": directions = [(-1,-1),(1,-1),(-1,1),(1,1)]
        for dr, dc in directions:
            nr, nc = r+dr, c+dc
            while 0 <= nr < 8 and 0 <= nc < 8:
                if board[nr][nc] == " ":
                    moves.append((nr,nc))
                elif board[nr][nc][0] != color:
                    moves.append((nr,nc))
                    break
                else:
                    break
                nr += dr
                nc += dc

    return moves

# --- Get all legal moves for current player ---
def all_legal_moves(board, turn):
    moves = []
    for r in range(8):
        for c in range(8):
            p = board[r][c]
            if p != " " and p[0] == turn:
                for dest in piece_moves(board, (r,c)):
                    moves.append(((r,c), dest))
    return moves

# --- Apply a move to the board ---
def make_move(board, from_pos, to_pos):
    fr, fc = from_pos
    tr, tc = to_pos
    board[tr][tc] = board[fr][fc]
    board[fr][fc] = " "
    # Pawn promotion
    if board[tr][tc][1] == "P" and (tr == 0 or tr == 7):
        board[tr][tc] = board[tr][tc][0] + "Q"

# --- Check game status ---
def check_for_winner(board, turn):
    moves = all_legal_moves(board, turn)
    kings = [p for row in board for p in row if "K" in p]
    if len(kings) < 2:
        winner = "w" if any("wK" in row for row in board) else "b"
        return "", True, winner  # empty status message
    if not moves:
        return "Stalemate!", True, None
    return ("White to move" if turn=="w" else "Black to move"), False, None

# --- Simple AI move logic ---
def ai_do_move(board, mode):
    moves = all_legal_moves(board, "b")
    if not moves: return
    if mode == "easy":
        mv = random.choice(moves)
    else:
        # Medium AI: capture highest value piece
        best_score = -1
        best_move = None
        for f, t in moves:
            piece_val = PIECE_VALUE.get(board[t[0]][t[1]][1],0) if board[t[0]][t[1]] != " " else 0
            if piece_val > best_score:
                best_score = piece_val
                best_move = (f,t)
        mv = best_move if best_move else random.choice(moves)
    make_move(board, *mv)

# --- Draw the board and pieces ---
def draw_board(screen, board, selected, legal, font, status_msg, winner):
    screen.fill((100,100,100))
    for r in range(8):
        for c in range(8):
            rect = pygame.Rect(c*SQUARE_SIZE + MARGIN, r*SQUARE_SIZE + MARGIN, SQUARE_SIZE, SQUARE_SIZE)
            color = LIGHT if (r+c)%2==0 else DARK
            pygame.draw.rect(screen, color, rect)
            if selected and (r,c) == selected:
                pygame.draw.rect(screen, HIGHLIGHT, rect, 4)
            if (r,c) in legal:
                pygame.draw.rect(screen, MOVE_COLOR, rect, 4)
            p = board[r][c]
            if p != " ":
                screen.blit(PIECE_IMAGES[p], rect.topleft)

    # Draw status bar
    pygame.draw.rect(screen, (200,200,200), (0,WINDOW_HEIGHT-STATUS_HEIGHT,WINDOW_WIDTH,STATUS_HEIGHT))
    status_surf = font.render(status_msg, True, TEXT_COLOR)
    screen.blit(status_surf, (10, WINDOW_HEIGHT-30))
    if winner:
        win_surf = font.render(("White wins!" if winner=="w" else "Black wins!"), True, (200,0,0))
        screen.blit(win_surf, (WINDOW_WIDTH//2-80, WINDOW_HEIGHT-30))

# --- Main game loop ---
def play_pygame():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Chess")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 40)

    board = starting_board()
    selected = None
    legal = []
    turn = "w"
    status_msg, status_end, winner = check_for_winner(board, turn)

    # --- Mode selection ---
    mode = "two"
    choosing = True
    options = ["Two Player", "Easy AI", "Hard AI"]
    sel = 0
    small_font = pygame.font.SysFont(None, 45)

    while choosing:
        screen.fill((220,220,220))
        title_surf = small_font.render("Select Game Mode", True, TEXT_COLOR)
        screen.blit(title_surf, (WINDOW_WIDTH//2 - title_surf.get_width()//2, 50))
        for i, opt in enumerate(options):
            rect = pygame.Rect(WINDOW_WIDTH//2 - 150, 150 + i*100, 300, 60)
            color = (100,200,250) if i==sel else (200,200,200)
            pygame.draw.rect(screen,color,rect,border_radius=10)
            text_surf = small_font.render(opt, True, TEXT_COLOR)
            screen.blit(text_surf,(WINDOW_WIDTH//2 - text_surf.get_width()//2, 160 + i*100))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == QUIT: pygame.quit(); sys.exit()
            if event.type == KEYDOWN:
                if event.key == K_UP: sel = (sel-1)%len(options)
                if event.key == K_DOWN: sel = (sel+1)%len(options)
                if event.key in (K_RETURN,K_SPACE):
                    mode = ["two","easy","hard"][sel]
                    choosing = False

    # --- Main gameplay loop ---
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == QUIT: running = False
            if event.type == MOUSEBUTTONDOWN and (mode=="two" or turn=="w") and not status_end:
                mx, my = event.pos
                c = (mx - MARGIN) // SQUARE_SIZE
                r = (my - MARGIN) // SQUARE_SIZE
                if 0<=r<8 and 0<=c<8:
                    if selected is None:
                        if board[r][c] != " " and board[r][c][0] == turn:
                            selected = (r,c)
                            legal = piece_moves(board, (r,c))
                    else:
                        if (r,c) in legal:
                            make_move(board, selected, (r,c))
                            selected = None
                            legal = []
                            turn = "b" if turn=="w" else "w"
                        elif board[r][c] != " " and board[r][c][0] == turn:
                            selected = (r,c)
                            legal = piece_moves(board, (r,c))
                        else:
                            selected = None
                            legal = []

        # AI turn
        if turn=="b" and mode in ("easy","hard") and not status_end:
            pygame.time.delay(200)
            ai_do_move(board, mode)
            turn = "w"

        status_msg, status_end, winner = check_for_winner(board, turn)
        draw_board(screen, board, selected, legal, font, status_msg, winner)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

# --- Alias for main.py ---
def play_gui():
    play_pygame()
