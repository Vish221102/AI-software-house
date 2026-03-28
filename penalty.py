import pygame
import random
import math

# ==========================================
# CONFIGURATION (Formerly config.py)
# ==========================================
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Penalty Shootout"

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (50, 205, 50)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
GREY = (150, 150, 150)
DARK_GREEN = (0, 100, 0)

class GameState:
    START_SCREEN = 0
    PLAYER_KICK_INPUT = 1
    BALL_IN_FLIGHT = 2
    AI_DIVE_INPUT = 3
    AI_SHOOTING_BALL_IN_FLIGHT = 4
    OUTCOME_DISPLAY = 5
    GAME_OVER = 6

NUM_ROUNDS = 5
MESSAGE_DISPLAY_DURATION = 2000 

GRAVITY = 9.81 * 100 
BALL_INITIAL_SPEED_WEAK = 200 
BALL_INITIAL_SPEED_NORMAL = 300
BALL_INITIAL_SPEED_STRONG = 400
BALL_AIR_RESISTANCE = 0.99 

BALL_RADIUS = 15
BALL_START_POS = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, 0) 
BALL_MAX_Z = 500 

GOAL_WIDTH = 300
GOAL_HEIGHT = 200
GOAL_POST_THICKNESS = 10
GOAL_X = (SCREEN_WIDTH - GOAL_WIDTH) // 2
GOAL_Y = SCREEN_HEIGHT // 2 - GOAL_HEIGHT // 2
GOAL_RECT = pygame.Rect(GOAL_X, GOAL_Y, GOAL_WIDTH, GOAL_HEIGHT)

GOALKEEPER_WIDTH = 80
GOALKEEPER_HEIGHT = 100
GOALKEEPER_Y = GOAL_Y + GOAL_HEIGHT - GOALKEEPER_HEIGHT 
GOALKEEPER_SPEED = 200 

KICK_DIRECTIONS = ['Left', 'Center', 'Right']
KICK_HEIGHTS = ['Low', 'Mid', 'High']
KICK_POWERS = ['Weak', 'Normal', 'Strong']
DIVE_DIRECTIONS = ['Left', 'Center', 'Right']

FONT_SIZE_SMALL = 24
FONT_SIZE_MEDIUM = 36
FONT_SIZE_LARGE = 48
TEXT_COLOR = WHITE
HIGHLIGHT_COLOR = YELLOW

# ==========================================
# UI COMPONENTS
# ==========================================
class InputHandler:
    def __init__(self):
        self.kick_direction_idx = 1
        self.kick_height_idx = 1
        self.kick_power_idx = 1

    def reset_kick_input(self):
        self.kick_direction_idx = 1
        self.kick_height_idx = 1
        self.kick_power_idx = 1

    def get_menu_input(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return "start"
                if event.key == pygame.K_r:
                    return "restart"
        return None

    def get_player_kick_input(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a:
                    self.kick_direction_idx = max(0, self.kick_direction_idx - 1)
                elif event.key == pygame.K_d:
                    self.kick_direction_idx = min(len(KICK_DIRECTIONS) - 1, self.kick_direction_idx + 1)
                elif event.key == pygame.K_w:
                    self.kick_height_idx = min(len(KICK_HEIGHTS) - 1, self.kick_height_idx + 1)
                elif event.key == pygame.K_s:
                    self.kick_height_idx = max(0, self.kick_height_idx - 1)
                elif event.key == pygame.K_q:
                    self.kick_power_idx = max(0, self.kick_power_idx - 1)
                elif event.key == pygame.K_e:
                    self.kick_power_idx = min(len(KICK_POWERS) - 1, self.kick_power_idx + 1)
                elif event.key == pygame.K_SPACE:
                    return {
                        'direction': KICK_DIRECTIONS[self.kick_direction_idx],
                        'height': KICK_HEIGHTS[self.kick_height_idx],
                        'power': KICK_POWERS[self.kick_power_idx]
                    }
        return None

    def get_player_dive_input(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    return 'Left'
                elif event.key == pygame.K_RIGHT:
                    return 'Right'
                elif event.key == pygame.K_UP:
                    return 'Center'
        return None

    def get_current_kick_selection(self):
        return {
            'direction': KICK_DIRECTIONS[self.kick_direction_idx],
            'height': KICK_HEIGHTS[self.kick_height_idx],
            'power': KICK_POWERS[self.kick_power_idx]
        }

class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.font_small = pygame.font.Font(None, FONT_SIZE_SMALL)
        self.font_medium = pygame.font.Font(None, FONT_SIZE_MEDIUM)
        self.font_large = pygame.font.Font(None, FONT_SIZE_LARGE)
        self.message_text = ""
        self.message_timer = 0

    def draw_background(self):
        self.screen.fill(GREEN)
        pygame.draw.rect(self.screen, WHITE, (0, SCREEN_HEIGHT - 150, SCREEN_WIDTH, 5), 0)
        pygame.draw.circle(self.screen, WHITE, (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100), 50, 2)

    def draw_goal(self, goal):
        pygame.draw.rect(self.screen, WHITE, (goal.x, goal.y, goal.post_thickness, goal.height))
        pygame.draw.rect(self.screen, WHITE, (goal.x + goal.width - goal.post_thickness, goal.y, goal.post_thickness, goal.height))
        pygame.draw.rect(self.screen, WHITE, (goal.x, goal.y, goal.width, goal.post_thickness))
        pygame.draw.rect(self.screen, GREY, (goal.x + goal.post_thickness, goal.y + goal.post_thickness,
                                              goal.width - 2 * goal.post_thickness, goal.height - goal.post_thickness), 1)

    def draw_ball(self, ball):
        screen_x, screen_y, screen_radius = ball.get_screen_position()
        pygame.draw.circle(self.screen, WHITE, (int(screen_x), int(screen_y)), int(screen_radius))
        pygame.draw.circle(self.screen, BLACK, (int(screen_x), int(screen_y)), int(screen_radius), 1)

    def draw_goalkeeper(self, goalkeeper):
        gk_rect = goalkeeper.get_rect()
        pygame.draw.rect(self.screen, BLUE, gk_rect)
        pygame.draw.rect(self.screen, BLACK, gk_rect, 2)

    def draw_scoreboard(self, player_score, ai_score, current_round, total_rounds):
        score_text = self.font_medium.render(f"Player: {player_score}  AI: {ai_score}", True, TEXT_COLOR)
        round_text = self.font_medium.render(f"Round: {current_round}/{total_rounds}", True, TEXT_COLOR)
        self.screen.blit(score_text, (20, 20))
        self.screen.blit(round_text, (SCREEN_WIDTH - round_text.get_width() - 20, 20))

    def set_message(self, text):
        self.message_text = text
        self.message_timer = pygame.time.get_ticks()

    def draw_message(self):
        if self.message_text and (pygame.time.get_ticks() - self.message_timer < MESSAGE_DISPLAY_DURATION):
            text_surface = self.font_large.render(self.message_text, True, RED)
            text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(text_surface, text_rect)
        else:
            self.message_text = ""

    def draw_input_prompts(self, game_state, current_selection=None):
        if game_state == GameState.PLAYER_KICK_INPUT:
            self._draw_kick_input_prompts(current_selection)
        elif game_state == GameState.AI_DIVE_INPUT:
            self._draw_dive_input_prompts()

    def _draw_kick_input_prompts(self, current_selection):
        y_offset = SCREEN_HEIGHT - 150
        dir_text = self.font_small.render("Direction (A/D):", True, TEXT_COLOR)
        self.screen.blit(dir_text, (20, y_offset))
        for i, dir_opt in enumerate(KICK_DIRECTIONS):
            color = HIGHLIGHT_COLOR if current_selection['direction'] == dir_opt else TEXT_COLOR
            text = self.font_small.render(dir_opt, True, color)
            self.screen.blit(text, (20 + dir_text.get_width() + 10 + i * 70, y_offset))

        y_offset += 30
        height_text = self.font_small.render("Height (W/S):", True, TEXT_COLOR)
        self.screen.blit(height_text, (20, y_offset))
        for i, height_opt in enumerate(KICK_HEIGHTS):
            color = HIGHLIGHT_COLOR if current_selection['height'] == height_opt else TEXT_COLOR
            text = self.font_small.render(height_opt, True, color)
            self.screen.blit(text, (20 + height_text.get_width() + 10 + i * 70, y_offset))

        y_offset += 30
        power_text = self.font_small.render("Power (Q/E):", True, TEXT_COLOR)
        self.screen.blit(power_text, (20, y_offset))
        for i, power_opt in enumerate(KICK_POWERS):
            color = HIGHLIGHT_COLOR if current_selection['power'] == power_opt else TEXT_COLOR
            text = self.font_small.render(power_opt, True, color)
            self.screen.blit(text, (20 + power_text.get_width() + 10 + i * 70, y_offset))
        
        shoot_text = self.font_medium.render("Press SPACE to Shoot!", True, YELLOW)
        self.screen.blit(shoot_text, (SCREEN_WIDTH // 2 - shoot_text.get_width() // 2, SCREEN_HEIGHT - 50))

    def _draw_dive_input_prompts(self):
        dive_text = self.font_medium.render("AI is shooting! Press LEFT/UP/RIGHT to Dive!", True, YELLOW)
        self.screen.blit(dive_text, (SCREEN_WIDTH // 2 - dive_text.get_width() // 2, SCREEN_HEIGHT - 50))

    def draw_start_screen(self):
        self.screen.fill(DARK_GREEN)
        title = self.font_large.render(SCREEN_TITLE, True, YELLOW)
        prompt = self.font_medium.render("Press SPACE to Start", True, WHITE)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(prompt, (SCREEN_WIDTH // 2 - prompt.get_width() // 2, SCREEN_HEIGHT // 2 + 20))

    def draw_game_over_screen(self, player_score, ai_score):
        self.screen.fill(DARK_GREEN)
        if player_score > ai_score:
            result_text = "YOU WIN!"
            result_color = YELLOW
        elif ai_score > player_score:
            result_text = "AI WINS!"
            result_color = RED
        else:
            result_text = "IT'S A TIE!"
            result_color = WHITE

        final_score_text = self.font_large.render(result_text, True, result_color)
        scores_text = self.font_medium.render(f"Final Score: Player {player_score} - {ai_score} AI", True, WHITE)
        restart_prompt = self.font_medium.render("Press R to Play Again", True, WHITE)

        self.screen.blit(final_score_text, (SCREEN_WIDTH // 2 - final_score_text.get_width() // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(scores_text, (SCREEN_WIDTH // 2 - scores_text.get_width() // 2, SCREEN_HEIGHT // 2 - 20))
        self.screen.blit(restart_prompt, (SCREEN_WIDTH // 2 - restart_prompt.get_width() // 2, SCREEN_HEIGHT // 2 + 50))

# ==========================================
# ENTITIES & AI
# ==========================================
class Ball:
    def __init__(self):
        self.original_pos = BALL_START_POS
        self.reset()

    def reset(self):
        self.x, self.y, self.z = self.original_pos
        self.vx, self.vy, self.vz = 0, 0, 0
        self.radius = BALL_RADIUS
        self.active = False 

    def set_initial_velocity(self, direction, height, power):
        self.active = True
        
        if power == 'Weak':
            base_speed = BALL_INITIAL_SPEED_WEAK
        elif power == 'Normal':
            base_speed = BALL_INITIAL_SPEED_NORMAL
        else: 
            base_speed = BALL_INITIAL_SPEED_STRONG

        if direction == 'Left':
            self.vx = -base_speed * 0.5
        elif direction == 'Right':
            self.vx = base_speed * 0.5
        else: 
            self.vx = 0

        if height == 'Low':
            self.vy = -base_speed * 0.3 
            self.vz = base_speed * 0.5 
        elif height == 'Mid':
            self.vy = -base_speed * 0.6
            self.vz = base_speed * 0.7
        else: 
            self.vy = -base_speed * 0.9
            self.vz = base_speed * 0.9

    def update(self, dt):
        if not self.active: return
        self.vy += GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.z += self.vz * dt
        self.vx *= BALL_AIR_RESISTANCE ** dt
        self.vy *= BALL_AIR_RESISTANCE ** dt
        self.vz *= BALL_AIR_RESISTANCE ** dt

        if self.y >= SCREEN_HEIGHT - self.radius:
            self.y = SCREEN_HEIGHT - self.radius
            self.vy, self.vx, self.vz = 0, 0, 0
            self.active = False
        if self.z >= BALL_MAX_Z:
            self.z = BALL_MAX_Z
            self.vx, self.vy, self.vz = 0, 0, 0
            self.active = False
        if abs(self.vx) < 5 and abs(self.vy) < 5 and abs(self.vz) < 5 and self.y == SCREEN_HEIGHT - self.radius:
            self.active = False

    def get_screen_position(self):
        target_x = GOAL_RECT.centerx
        target_y = GOAL_RECT.centery
        t = self.z / BALL_MAX_Z 
        screen_x = self.x + (target_x - self.x) * t
        screen_y = self.y + (target_y - self.y) * t
        screen_radius = max(5, self.radius * (1 - t * 0.7)) 
        return screen_x, screen_y, screen_radius

    def is_moving(self):
        return self.active

class Goal:
    def __init__(self):
        self.x = GOAL_RECT.x
        self.y = GOAL_RECT.y
        self.width = GOAL_RECT.width
        self.height = GOAL_RECT.height
        self.post_thickness = GOAL_POST_THICKNESS 
        self.goal_mouth_rect = pygame.Rect(
            self.x + self.post_thickness,
            self.y + self.post_thickness,
            self.width - 2 * self.post_thickness,
            self.height - self.post_thickness 
        )
        self.left_post_rect = pygame.Rect(self.x, self.y, self.post_thickness, self.height)
        self.right_post_rect = pygame.Rect(self.x + self.width - self.post_thickness, self.y, self.post_thickness, self.height)
        self.crossbar_rect = pygame.Rect(self.x, self.y, self.width, self.post_thickness)

    def is_inside(self, ball_pos_2d, ball_radius):
        ball_x, ball_y = ball_pos_2d
        ball_rect = pygame.Rect(ball_x - ball_radius, ball_y - ball_radius, ball_radius * 2, ball_radius * 2)
        return self.goal_mouth_rect.colliderect(ball_rect)

    def collides_with_post(self, ball_pos_2d, ball_radius):
        ball_x, ball_y = ball_pos_2d
        ball_rect = pygame.Rect(ball_x - ball_radius, ball_y - ball_radius, ball_radius * 2, ball_radius * 2)
        return (self.left_post_rect.colliderect(ball_rect) or
                self.right_post_rect.colliderect(ball_rect) or
                self.crossbar_rect.colliderect(ball_rect))

class Goalkeeper:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = SCREEN_WIDTH // 2 - GOALKEEPER_WIDTH // 2
        self.y = GOALKEEPER_Y
        self.width = GOALKEEPER_WIDTH
        self.height = GOALKEEPER_HEIGHT
        self.target_x = self.x
        self.current_dive_direction = 'Center' 

    def set_dive_target(self, direction):
        self.current_dive_direction = direction
        if direction == 'Left':
            self.target_x = GOAL_X + self.width // 2 
        elif direction == 'Right':
            self.target_x = GOAL_X + GOAL_WIDTH - self.width * 1.5 
        else: 
            self.target_x = SCREEN_WIDTH // 2 - self.width // 2

    def update(self, dt):
        if self.x < self.target_x:
            self.x += GOALKEEPER_SPEED * dt
            if self.x > self.target_x: self.x = self.target_x
        elif self.x > self.target_x:
            self.x -= GOALKEEPER_SPEED * dt
            if self.x < self.target_x: self.x = self.target_x
        self.x = max(GOAL_X, min(self.x, GOAL_X + GOAL_WIDTH - self.width))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Player:
    def __init__(self):
        self.score = 0
    def add_score(self):
        self.score += 1

class GoalkeeperAI:
    def decide_save_direction(self, ball_trajectory_hint=None):
        return random.choice(KICK_DIRECTIONS)

class ShooterAI:
    def decide_kick_parameters(self):
        return {
            'direction': random.choice(KICK_DIRECTIONS),
            'height': random.choice(KICK_HEIGHTS),
            'power': random.choice(KICK_POWERS)
        }

# ==========================================
# GAME MANAGER & MAIN LOOP
# ==========================================
class GameManager:
    def __init__(self, renderer, input_handler):
        self.renderer = renderer
        self.input_handler = input_handler
        self.player = Player()
        self.ai_player = Player() 
        self.ball = Ball()
        self.goal = Goal()
        self.goalkeeper = Goalkeeper()
        self.goalkeeper_ai = GoalkeeperAI()
        self.shooter_ai = ShooterAI()
        self.current_round = 0
        self.current_state = GameState.START_SCREEN
        self.last_state_change_time = 0
        self.outcome_message = ""

    def reset_game(self):
        self.player.score = 0
        self.ai_player.score = 0
        self.current_round = 0
        self.current_state = GameState.START_SCREEN
        self.ball.reset()
        self.goalkeeper.reset()
        self.input_handler.reset_kick_input()
        self.outcome_message = ""

    def start_new_game(self):
        self.current_round = 1
        self.current_state = GameState.PLAYER_KICK_INPUT
        self.last_state_change_time = pygame.time.get_ticks()
        self.ball.reset()
        self.goalkeeper.reset()
        self.input_handler.reset_kick_input()
        self.outcome_message = ""

    def update(self, dt, events):
        current_time = pygame.time.get_ticks()

        if self.current_state == GameState.START_SCREEN:
            action = self.input_handler.get_menu_input(events)
            if action == "start": self.start_new_game()

        elif self.current_state == GameState.PLAYER_KICK_INPUT:
            kick_params = self.input_handler.get_player_kick_input(events)
            if kick_params:
                self.ball.set_initial_velocity(kick_params['direction'], kick_params['height'], kick_params['power'])
                self.goalkeeper.set_dive_target(self.goalkeeper_ai.decide_save_direction())
                self.current_state = GameState.BALL_IN_FLIGHT
                self.last_state_change_time = current_time

        elif self.current_state == GameState.BALL_IN_FLIGHT:
            self.ball.update(dt)
            self.goalkeeper.update(dt)
            if not self.ball.is_moving():
                self._determine_outcome(is_player_shooting=True)
                self.current_state = GameState.OUTCOME_DISPLAY
                self.last_state_change_time = current_time

        elif self.current_state == GameState.AI_DIVE_INPUT:
            dive_direction = self.input_handler.get_player_dive_input(events)
            if dive_direction:
                self.goalkeeper.set_dive_target(dive_direction)
                ai_kick_params = self.shooter_ai.decide_kick_parameters()
                self.ball.set_initial_velocity(ai_kick_params['direction'], ai_kick_params['height'], ai_kick_params['power'])
                self.current_state = GameState.AI_SHOOTING_BALL_IN_FLIGHT
                self.last_state_change_time = current_time

        elif self.current_state == GameState.AI_SHOOTING_BALL_IN_FLIGHT:
            self.ball.update(dt)
            self.goalkeeper.update(dt) 
            if not self.ball.is_moving():
                self._determine_outcome(is_player_shooting=False)
                self.current_state = GameState.OUTCOME_DISPLAY
                self.last_state_change_time = current_time

        elif self.current_state == GameState.OUTCOME_DISPLAY:
            if current_time - self.last_state_change_time > MESSAGE_DISPLAY_DURATION:
                self._end_round_phase()

        elif self.current_state == GameState.GAME_OVER:
            action = self.input_handler.get_menu_input(events)
            if action == "restart":
                self.reset_game()
                self.start_new_game()

    def _determine_outcome(self, is_player_shooting):
        ball_screen_x, ball_screen_y, ball_screen_radius = self.ball.get_screen_position()
        ball_pos_2d = (ball_screen_x, ball_screen_y)

        goal_scored = False
        saved = False
        missed = False

        gk_rect = self.goalkeeper.get_rect()
        ball_rect = pygame.Rect(ball_screen_x - ball_screen_radius, ball_screen_y - ball_screen_radius,
                                ball_screen_radius * 2, ball_screen_radius * 2)

        if gk_rect.colliderect(ball_rect): saved = True

        if not saved:
            if self.goal.is_inside(ball_pos_2d, ball_screen_radius): goal_scored = True
            elif self.goal.collides_with_post(ball_pos_2d, ball_screen_radius): missed = True 
            elif ball_screen_y < GOAL_RECT.y or ball_screen_y > SCREEN_HEIGHT or \
                 ball_screen_x < 0 or ball_screen_x > SCREEN_WIDTH: missed = True 
            elif self.ball.z >= GOAL_RECT.x + GOAL_RECT.width / 2: missed = True 
            if not goal_scored and not missed and not self.ball.is_moving(): missed = True

        if goal_scored:
            self.outcome_message = "GOAL!"
            if is_player_shooting: self.player.add_score()
            else: self.ai_player.add_score()
        elif saved:
            self.outcome_message = "SAVED!"
        else: 
            self.outcome_message = "MISSED!"
        
        self.renderer.set_message(self.outcome_message)

    def _end_round_phase(self):
        self.ball.reset()
        self.goalkeeper.reset()
        self.input_handler.reset_kick_input()

        if self.current_round <= NUM_ROUNDS:
            if self.current_round % 1 == 0 and self.current_state != GameState.AI_SHOOTING_BALL_IN_FLIGHT: 
                self.current_state = GameState.AI_DIVE_INPUT
            else: 
                self.current_round += 1
                if self.current_round > NUM_ROUNDS: self.current_state = GameState.GAME_OVER
                else: self.current_state = GameState.PLAYER_KICK_INPUT
        else:
            self.current_state = GameState.GAME_OVER

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(SCREEN_TITLE)
    clock = pygame.time.Clock()

    renderer = Renderer(screen)
    input_handler = InputHandler()
    game_manager = GameManager(renderer, input_handler)

    running = True
    while running:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False

        dt = clock.tick(60) / 1000.0 
        game_manager.update(dt, events)

        renderer.draw_background()
        renderer.draw_goal(game_manager.goal)
        renderer.draw_ball(game_manager.ball)
        renderer.draw_goalkeeper(game_manager.goalkeeper)

        if game_manager.current_state == GameState.START_SCREEN:
            renderer.draw_start_screen()
        elif game_manager.current_state == GameState.GAME_OVER:
            renderer.draw_game_over_screen(game_manager.player.score, game_manager.ai_player.score)
        else:
            renderer.draw_scoreboard(game_manager.player.score, game_manager.ai_player.score,
                                     game_manager.current_round, NUM_ROUNDS)
            if game_manager.current_state == GameState.PLAYER_KICK_INPUT:
                renderer.draw_input_prompts(GameState.PLAYER_KICK_INPUT, input_handler.get_current_kick_selection())
            elif game_manager.current_state == GameState.AI_DIVE_INPUT:
                renderer.draw_input_prompts(GameState.AI_DIVE_INPUT)
            
            renderer.draw_message() 

        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()