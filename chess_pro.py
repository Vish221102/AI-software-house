import pygame
import chess

# Initialize Pygame
pygame.init()

# Constants (screen dimensions, square size, colors)
WIDTH, HEIGHT = 512, 512
SQUARE_SIZE = WIDTH // 8
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess Game")

# Colors
LIGHT_SQUARE_COLOR = (238, 238, 210)
DARK_SQUARE_COLOR = (118, 150, 86)
HIGHLIGHT_COLOR = (255, 255, 0, 100) # Yellow with some transparency

# Global mapping for piece types to image keys
PIECE_TO_IMG_KEY = {
    (chess.PAWN, chess.WHITE): 'wp',
    (chess.KNIGHT, chess.WHITE): 'wn',
    (chess.BISHOP, chess.WHITE): 'wb',
    (chess.ROOK, chess.WHITE): 'wr',
    (chess.QUEEN, chess.WHITE): 'wq',
    (chess.KING, chess.WHITE): 'wk',
    (chess.PAWN, chess.BLACK): 'bp',
    (chess.KNIGHT, chess.BLACK): 'bn',
    (chess.BISHOP, chess.BLACK): 'bb',
    (chess.ROOK, chess.BLACK): 'br',
    (chess.QUEEN, chess.BLACK): 'bq',
    (chess.KING, chess.BLACK): 'bk',
}

# Load piece images
PIECES = {}
def load_pieces():
    for (piece_type, color), img_key in PIECE_TO_IMG_KEY.items():
        filename = f'pieces/{img_key}.png'
        try:
            image = pygame.image.load(filename).convert_alpha() # .convert_alpha() for transparency
            PIECES[img_key] = pygame.transform.scale(image, (SQUARE_SIZE, SQUARE_SIZE))
        except pygame.error as e:
            print(f"Error loading image {filename}: {e}")
            # In a real game, you might want to exit or use a placeholder if an image is missing.

# Call load_pieces once at the start
load_pieces()

# Game board
board = chess.Board()

# Game variables
selected_piece_square = None # Stores the chess.Square of the selected piece

# --- Drawing Functions ---
def draw_board():
    """Draws the 8x8 checkered board."""
    for row in range(8):
        for col in range(8):
            color = LIGHT_SQUARE_COLOR if (row + col) % 2 == 0 else DARK_SQUARE_COLOR
            pygame.draw.rect(SCREEN, color, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

def draw_pieces():
    """Draws all pieces on the board based on the current chess.Board state."""
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece:
            img_key = PIECE_TO_IMG_KEY.get((piece.piece_type, piece.color))
            if img_key and img_key in PIECES:
                col = chess.square_file(square)
                row = 7 - chess.square_rank(square) # Invert rank for Pygame display (0-7 top to bottom)
                SCREEN.blit(PIECES[img_key], (col * SQUARE_SIZE, row * SQUARE_SIZE))

def highlight_selected_square():
    """Highlights the currently selected square."""
    if selected_piece_square is not None:
        col = chess.square_file(selected_piece_square)
        row = 7 - chess.square_rank(selected_piece_square) # Invert rank for Pygame display
        s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA) # Create a transparent surface
        s.fill(HIGHLIGHT_COLOR)
        SCREEN.blit(s, (col * SQUARE_SIZE, row * SQUARE_SIZE))

# Main game loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = event.pos
            col = mouse_x // SQUARE_SIZE
            row = mouse_y // SQUARE_SIZE
            clicked_square = chess.square(col, 7 - row) # Convert Pygame row (top=0) to chess rank (bottom=0)

            if selected_piece_square is None:
                # First click: select a piece
                piece = board.piece_at(clicked_square)
                if piece and piece.color == board.turn:
                    selected_piece_square = clicked_square
            else:
                # Second click: attempt a move
                if clicked_square == selected_piece_square:
                    # Deselect if clicking the same square again
                    selected_piece_square = None
                else:
                    # Construct the move
                    move = chess.Move(selected_piece_square, clicked_square)

                    # Handle pawn promotion: assume queen for simplicity
                    # The chess library will validate if promotion is actually needed/possible
                    if board.piece_type_at(selected_piece_square) == chess.PAWN:
                        if board.turn == chess.WHITE and chess.square_rank(clicked_square) == 7:
                            move.promotion = chess.QUEEN
                        elif board.turn == chess.BLACK and chess.square_rank(clicked_square) == 0:
                            move.promotion = chess.QUEEN

                    if board.is_legal(move):
                        board.push(move)
                        selected_piece_square = None # Clear selection after a legal move
                        if board.is_game_over():
                            print("Game Over!")
                            if board.is_checkmate():
                                print("Checkmate!")
                            elif board.is_stalemate():
                                print("Stalemate!")
                            # Add more game over conditions if desired
                            # For simplicity, game continues displaying the final board.
                    else:
                        # Invalid move, deselect the piece to try again
                        selected_piece_square = None

    # Drawing
    draw_board()
    draw_pieces()
    highlight_selected_square() # Draw highlight AFTER pieces so it's on top

    pygame.display.flip()

pygame.quit()