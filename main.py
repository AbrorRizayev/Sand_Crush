import pygame
import random

pygame.init()

# ---------- O'yin o'lchamlari ----------
BOARD_WIDTH = 500
BOARD_HEIGHT = 500
PANEL_HEIGHT = 150
WINDOW_WIDTH = BOARD_WIDTH
WINDOW_HEIGHT = BOARD_HEIGHT + PANEL_HEIGHT

BLOCK_SIZE = 50
COLS = BOARD_WIDTH // BLOCK_SIZE
ROWS = BOARD_HEIGHT // BLOCK_SIZE

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Block Puzzle - Drag & Drop")
clock = pygame.time.Clock()

# ---------- Ranglar ----------
BG = (30, 30, 30)
GRID_COLOR = (60, 60, 60)
BLOCK_COLOR = (200, 110, 50)
PREVIEW_COLOR = (200, 110, 50)
VALID_COLOR = (50, 180, 50, 120)
INVALID_COLOR = (180, 50, 50, 120)
GAME_OVER_COLOR = (255, 255, 0)

# ---------- Shapes ----------
SHAPES = [
    [[1, 1, 1, 1]],             # I
    [[1, 0, 0],[1, 1, 1]],      # L
    [[0, 0, 1],[1, 1, 1]],      # J
    [[1, 1],[1, 1]],            # O
    [[1],[1],[1],[1]],          # Vertical I
    [[1,1,1],[0,1,0]],          # T
    [[0,1,1],[1,1,0]],          # S
    [[1,1,0],[0,1,1]],          # Z
]

# ---------- Board ----------
board = [[0 for _ in range(COLS)] for _ in range(ROWS)]

# ---------- Helper funksiyalar ----------
def draw_grid(surface):
    surface.fill(BG)
    for r in range(ROWS):
        for c in range(COLS):
            x = c * BLOCK_SIZE
            y = r * BLOCK_SIZE
            rect = pygame.Rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
            if board[r][c]:
                pygame.draw.rect(surface, BLOCK_COLOR, rect.inflate(-4, -4))
            pygame.draw.rect(surface, GRID_COLOR, rect, 1)

def draw_shape_cells(surface, shape, top_x, top_y, block_size, color):
    for r, row in enumerate(shape):
        for c, val in enumerate(row):
            if val:
                rect = pygame.Rect(top_x + c*block_size, top_y + r*block_size, block_size, block_size)
                pygame.draw.rect(surface, color, rect.inflate(-2, -2))

def generate_preview_positions():
    preview_block = BLOCK_SIZE // 2
    gap = 40
    rects = []
    total_width = 3 * (preview_block * 4) + 2 * gap
    start_x = max(20, (WINDOW_WIDTH - total_width)//2)
    start_y = BOARD_HEIGHT + 20
    x = start_x
    for i in range(3):
        rect = pygame.Rect(x, start_y, preview_block*4, preview_block*4)
        rects.append(rect)
        x += rect.width + gap
    return rects, preview_block

def draw_preview_shapes(surface, shapes):
    rects, preview_block = generate_preview_positions()
    for i, shape in enumerate(shapes):
        rect = rects[i]
        pygame.draw.rect(surface, GRID_COLOR, rect, 1)
        shape_w = len(shape[0])
        shape_h = len(shape)
        top_x = rect.x + (rect.width - shape_w*preview_block)//2
        top_y = rect.y + (rect.height - shape_h*preview_block)//2
        draw_shape_cells(surface, shape, top_x, top_y, preview_block, PREVIEW_COLOR)

def can_place(shape, row, col):
    for r, row_vals in enumerate(shape):
        for c, val in enumerate(row_vals):
            if val:
                rr = row + r
                cc = col + c
                if rr<0 or cc<0 or rr>=ROWS or cc>=COLS or board[rr][cc]==1:
                    return False
    return True

def place_shape(shape, row, col):
    for r, row_vals in enumerate(shape):
        for c, val in enumerate(row_vals):
            if val:
                board[row+r][col+c] = 1

def clear_full_lines():
    rows_to_clear = [r for r in range(ROWS) if all(board[r][c]==1 for c in range(COLS))]
    cols_to_clear = [c for c in range(COLS) if all(board[r][c]==1 for r in range(ROWS))]
    for r in rows_to_clear:
        for c in range(COLS):
            board[r][c] = 0
    for c in cols_to_clear:
        for r in range(ROWS):
            board[r][c] = 0

# ---------- Game Over tekshirish ----------
def is_game_over(shapes):
    for shape in shapes:
        for r in range(ROWS - len(shape) + 1):
            for c in range(COLS - len(shape[0]) + 1):
                if can_place(shape, r, c):
                    return False
    return True

# ---------- O'yin holati ----------
available_shapes = [random.choice(SHAPES) for _ in range(3)]
dragging = False
drag_shape = None
drag_preview_index = None
anchor_cell_x = 0
anchor_cell_y = 0
overlay_surf = pygame.Surface((BLOCK_SIZE, BLOCK_SIZE), pygame.SRCALPHA)
game_over = False

# ---------- Main loop ----------
running = True
while running:
    mx, my = pygame.mouse.get_pos()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif not game_over:
            if event.type == pygame.MOUSEBUTTONDOWN:
                rects, preview_block = generate_preview_positions()
                for idx, rect in enumerate(rects):
                    if rect.collidepoint(mx, my):
                        drag_shape = available_shapes[idx]
                        drag_preview_index = idx
                        dragging = True
                        shape_w = len(drag_shape[0])
                        shape_h = len(drag_shape)
                        top_x = rect.x + (rect.width - shape_w*preview_block)//2
                        top_y = rect.y + (rect.height - shape_h*preview_block)//2
                        rel_x = mx - top_x
                        rel_y = my - top_y
                        anchor_cell_x = max(0, rel_x//preview_block)
                        anchor_cell_y = max(0, rel_y//preview_block)
                        break
            elif event.type == pygame.MOUSEBUTTONUP:
                if dragging and drag_shape is not None:
                    if my < BOARD_HEIGHT:
                        drop_col = mx//BLOCK_SIZE - anchor_cell_x
                        drop_row = my//BLOCK_SIZE - anchor_cell_y
                        if can_place(drag_shape, drop_row, drop_col):
                            place_shape(drag_shape, drop_row, drop_col)
                            clear_full_lines()
                            available_shapes[drag_preview_index] = random.choice(SHAPES)
                    dragging = False
                    drag_shape = None
                    drag_preview_index = None

    # ---------- Game Over tekshirish har frame ----------
    if not game_over:
        game_over = is_game_over(available_shapes)

    # chizish
    draw_grid(screen)
    draw_preview_shapes(screen, available_shapes)

    # drag ko'rsatish
    if dragging and drag_shape is not None:
        hover_col = mx//BLOCK_SIZE - anchor_cell_x
        hover_row = my//BLOCK_SIZE - anchor_cell_y
        draw_x = mx - anchor_cell_x*BLOCK_SIZE
        draw_y = my - anchor_cell_y*BLOCK_SIZE
        temp = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        draw_shape_cells(temp, drag_shape, draw_x, draw_y, BLOCK_SIZE, PREVIEW_COLOR)
        valid = False
        if my<BOARD_HEIGHT and can_place(drag_shape, hover_row, hover_col):
            valid = True
            for r,row_vals in enumerate(drag_shape):
                for c,val in enumerate(row_vals):
                    if val:
                        rr = hover_row + r
                        cc = hover_col + c
                        if 0<=rr<ROWS and 0<=cc<COLS:
                            rect = pygame.Rect(cc*BLOCK_SIZE, rr*BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE)
                            overlay = pygame.Surface((BLOCK_SIZE,BLOCK_SIZE), pygame.SRCALPHA)
                            overlay.fill(VALID_COLOR)
                            temp.blit(overlay, rect.topleft)
        else:
            for r,row_vals in enumerate(drag_shape):
                for c,val in enumerate(row_vals):
                    if val:
                        rr = hover_row + r
                        cc = hover_col + c
                        if 0<=rr<ROWS and 0<=cc<COLS:
                            rect = pygame.Rect(cc*BLOCK_SIZE, rr*BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE)
                            overlay = pygame.Surface((BLOCK_SIZE,BLOCK_SIZE), pygame.SRCALPHA)
                            overlay.fill(INVALID_COLOR)
                            temp.blit(overlay, rect.topleft)
        screen.blit(temp, (0,0))

    # ---------- Game Over ekrani ----------
    if game_over:
        font = pygame.font.SysFont(None, 72)
        text = font.render("GAME OVER", True, GAME_OVER_COLOR)
        text_rect = text.get_rect(center=(WINDOW_WIDTH//2, BOARD_HEIGHT//2))
        screen.blit(text, text_rect)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
