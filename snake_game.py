import pygame
import random

# --- 1. Game Constants ---
WIDTH, HEIGHT = 600, 400
GRID_SIZE = 20
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255) # Not used in this version, but good to have

# Directions
UP = (0, -GRID_SIZE)
DOWN = (0, GRID_SIZE)
LEFT = (-GRID_SIZE, 0)
RIGHT = (GRID_SIZE, 0)

# --- 2. Snake Class ---
class Snake:
    def __init__(self):
        self.body = [pygame.Rect(WIDTH // 2, HEIGHT // 2, GRID_SIZE, GRID_SIZE)]
        self.direction = RIGHT
        self.grow_pending = False # Flag to control growth

    def move(self):
        head_x, head_y = self.body[0].x, self.body[0].y
        new_head = pygame.Rect(head_x + self.direction[0], head_y + self.direction[1], GRID_SIZE, GRID_SIZE)
        self.body.insert(0, new_head)

        if not self.grow_pending:
            self.body.pop()
        else:
            self.grow_pending = False

    def change_direction(self, new_dir):
        # Prevent immediate reversal
        # If new_dir is opposite to current_dir, don't change
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.direction = new_dir

    def grow(self):
        self.grow_pending = True

    def draw(self, screen):
        for segment in self.body:
            pygame.draw.rect(screen, GREEN, segment)

    def get_head(self):
        return self.body[0]

    def check_collision_self(self):
        # Check if the head collides with any part of the body except itself
        return self.get_head().collidelist(self.body[1:]) != -1

    def reset(self):
        self.body = [pygame.Rect(WIDTH // 2, HEIGHT // 2, GRID_SIZE, GRID_SIZE)]
        self.direction = RIGHT
        self.grow_pending = False

# --- 3. Food Class ---
class Food:
    def __init__(self):
        self.position = pygame.Rect(0, 0, GRID_SIZE, GRID_SIZE)
        self.randomize_position() # Initial call

    def randomize_position(self, snake_body=None):
        while True:
            x = random.randrange(0, GRID_WIDTH) * GRID_SIZE
            y = random.randrange(0, GRID_HEIGHT) * GRID_SIZE
            new_pos = pygame.Rect(x, y, GRID_SIZE, GRID_SIZE)
            
            # Ensure food doesn't spawn on snake's body
            if snake_body:
                if new_pos.collidelist(snake_body) == -1: # -1 means no collision
                    self.position = new_pos
                    break
            else: # If no snake body provided (e.g., initial spawn before snake exists)
                self.position = new_pos
                break

    def draw(self, screen):
        pygame.draw.rect(screen, RED, self.position)

# --- 4. Game Loop ---
def game_loop():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake Game")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36) # Default font, size 36

    snake = Snake()
    food = Food()
    food.randomize_position(snake.body) # Initial food placement, ensuring it's not on the starting snake
    
    score = 0
    game_over = False
    game_active = True # Controls whether game logic updates (movement, collisions)
    
    # Game Speed
    snake_speed = 7 # Initial speed in frames per second

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    snake.change_direction(UP)
                elif event.key == pygame.K_DOWN:
                    snake.change_direction(DOWN)
                elif event.key == pygame.K_LEFT:
                    snake.change_direction(LEFT)
                elif event.key == pygame.K_RIGHT:
                    snake.change_direction(RIGHT)
                
                # Restart game if 'R' is pressed and game is over
                if game_over and event.key == pygame.K_r:
                    snake.reset()
                    food.randomize_position(snake.body)
                    score = 0
                    game_over = False
                    game_active = True
                    snake_speed = 10 # Reset speed to initial

        if game_active:
            snake.move()

            # Collision with Food
            if snake.get_head().colliderect(food.position):
                snake.grow()
                food.randomize_position(snake.body) # Randomize new food position, avoiding snake
                score += 1
                snake_speed += 0.5 # Increase speed slightly for challenge

            # Collision with Walls
            head = snake.get_head()
            if head.left < 0 or head.right > WIDTH or head.top < 0 or head.bottom > HEIGHT:
                game_over = True
                game_active = False

            # Collision with Self
            if snake.check_collision_self():
                game_over = True
                game_active = False

        # --- Drawing ---
        screen.fill(BLACK) # Clear screen

        snake.draw(screen)
        food.draw(screen)

        # Display Score
        score_text = font.render(f"Score: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        # Game Over Message
        if game_over:
            game_over_text = font.render("Game Over!", True, WHITE)
            restart_text = font.render("Press 'R' to Restart", True, WHITE)
            
            # Center the messages
            game_over_rect = game_over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
            restart_rect = restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20))
            
            screen.blit(game_over_text, game_over_rect)
            screen.blit(restart_text, restart_rect)

        pygame.display.flip() # Update the full display Surface to the screen
        clock.tick(snake_speed) # Control the frame rate

    pygame.quit()

if __name__ == "__main__":
    game_loop()