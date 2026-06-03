import pygame
import random
from enum import Enum

# Initialize Pygame
pygame.init()

# Game Constants (settings we use throughout the game)
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 20  # Size of each square the snake moves in
FPS = 10  # Game speed (frames per second)

# Colors (RGB format: Red, Green, Blue)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
GRAY = (128, 128, 128)

# Direction Enum - helps us track which way the snake is moving
class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class Snake:
    """The Snake class - handles snake logic and drawing"""
    
    def __init__(self):
        """Initialize the snake at the center of the screen"""
        # Start with a snake of length 3
        self.body = [
            (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2),
            (SCREEN_WIDTH // 2 + GRID_SIZE, SCREEN_HEIGHT // 2),
            (SCREEN_WIDTH // 2 + GRID_SIZE * 2, SCREEN_HEIGHT // 2)
        ]
        self.direction = Direction.LEFT  # Snake starts moving left
        self.grow_pending = False  # Flag to grow when eating food
    
    def move(self):
        """Move the snake in its current direction"""
        # Get the current direction's movement values
        dx, dy = self.direction.value
        
        # Calculate new head position
        head_x, head_y = self.body[0]
        new_head = (head_x + dx * GRID_SIZE, head_y + dy * GRID_SIZE)
        
        # Add new head to the front of the body
        self.body.insert(0, new_head)
        
        # Remove the tail (unless we're growing from eating food)
        if not self.grow_pending:
            self.body.pop()
        else:
            self.grow_pending = False
    
    def set_direction(self, new_direction):
        """Change the snake's direction (prevent reversing into itself)"""
        # Don't allow the snake to reverse into itself
        dx_current, dy_current = self.direction.value
        dx_new, dy_new = new_direction.value
        
        # If moving right, can't go left, etc.
        if (dx_current, dy_current) != (-dx_new, -dy_new):
            self.direction = new_direction
    
    def grow(self):
        """Make the snake grow on the next move"""
        self.grow_pending = True
    
    def check_collision_with_self(self):
        """Check if the snake hit itself"""
        head = self.body[0]
        # Check if head position is in the rest of the body
        return head in self.body[1:]
    
    def check_collision_with_walls(self):
        """Check if the snake hit the walls"""
        head_x, head_y = self.body[0]
        
        # Check if head is outside the screen boundaries
        if head_x < 0 or head_x >= SCREEN_WIDTH or head_y < 0 or head_y >= SCREEN_HEIGHT:
            return True
        return False
    
    def draw(self, screen):
        """Draw the snake on the screen"""
        for i, segment in enumerate(self.body):
            # Make the head slightly brighter than the body
            if i == 0:
                color = (0, 200, 0)  # Brighter green for head
            else:
                color = GREEN
            
            # Draw a rectangle for each segment
            pygame.draw.rect(screen, color, 
                           (segment[0], segment[1], GRID_SIZE, GRID_SIZE))
            # Draw a border around each segment
            pygame.draw.rect(screen, WHITE, 
                           (segment[0], segment[1], GRID_SIZE, GRID_SIZE), 1)


class Food:
    """The Food class - handles food logic and drawing"""
    
    def __init__(self):
        """Create food at a random location"""
        self.respawn()
    
    def respawn(self):
        """Place food at a random grid position"""
        # Calculate valid grid positions and pick a random one
        self.x = random.randint(0, (SCREEN_WIDTH - GRID_SIZE) // GRID_SIZE) * GRID_SIZE
        self.y = random.randint(0, (SCREEN_HEIGHT - GRID_SIZE) // GRID_SIZE) * GRID_SIZE
    
    def check_collision_with_snake(self, snake):
        """Check if the snake's head hit the food"""
        head_x, head_y = snake.body[0]
        return head_x == self.x and head_y == self.y
    
    def draw(self, screen):
        """Draw the food on the screen"""
        pygame.draw.rect(screen, RED, (self.x, self.y, GRID_SIZE, GRID_SIZE))
        # Draw a border
        pygame.draw.rect(screen, WHITE, (self.x, self.y, GRID_SIZE, GRID_SIZE), 1)


class Game:
    """Main Game class - controls the overall game flow"""
    
    def __init__(self):
        """Initialize the game"""
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake Game 🐍")
        
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)  # Font for displaying score
        
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.running = True
    
    def handle_events(self):
        """Handle keyboard input and window events"""
        for event in pygame.event.get():
            # Check if user closed the window
            if event.type == pygame.QUIT:
                self.running = False
            
            # Check for keyboard input
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                
                # Arrow keys or WASD to change direction
                elif event.key in (pygame.K_UP, pygame.K_w):
                    self.snake.set_direction(Direction.UP)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.snake.set_direction(Direction.DOWN)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    self.snake.set_direction(Direction.LEFT)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.snake.set_direction(Direction.RIGHT)
    
    def update(self):
        """Update game state"""
        # Move the snake
        self.snake.move()
        
        # Check if snake hit food
        if self.food.check_collision_with_snake(self.snake):
            self.snake.grow()
            self.food.respawn()
            self.score += 10
        
        # Check if snake hit itself or walls
        if self.snake.check_collision_with_self() or self.snake.check_collision_with_walls():
            self.running = False
    
    def draw(self):
        """Draw everything on the screen"""
        # Fill screen with black background
        self.screen.fill(BLACK)
        
        # Draw game objects
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        
        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # Update display
        pygame.display.flip()
    
    def game_over_screen(self):
        """Display game over message"""
        self.screen.fill(BLACK)
        
        # Draw game over text
        game_over_font = pygame.font.Font(None, 72)
        game_over_text = game_over_font.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        self.screen.blit(game_over_text, game_over_rect)
        
        # Draw final score
        final_score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        final_score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(final_score_text, final_score_rect)
        
        # Draw restart instructions
        restart_text = self.font.render("Close window to exit", True, GRAY)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(restart_text, restart_rect)
        
        pygame.display.flip()
        
        # Wait for player to close the window
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    waiting = False
    
    def run(self):
        """Main game loop"""
        while self.running:
            # Handle player input
            self.handle_events()
            
            # Update game state
            self.update()
            
            # Draw everything
            self.draw()
            
            # Control game speed
            self.clock.tick(FPS)
        
        # Show game over screen
        self.game_over_screen()


# Main program entry point
if __name__ == "__main__":
    game = Game()
    game.run()
    pygame.quit()
