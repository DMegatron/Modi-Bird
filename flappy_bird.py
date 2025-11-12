import pygame
import random
import sys
import os

# Initialize Pygame
pygame.init()

# Get the correct path for assets (works both in development and when frozen with PyInstaller)
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    application_path = sys._MEIPASS
else:
    # Running as script
    application_path = os.path.dirname(os.path.abspath(__file__))

def get_asset_path(filename):
    return os.path.join(application_path, 'assets', filename)

# Constants
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (135, 206, 235)
GREEN = (0, 200, 0)
YELLOW = (255, 255, 0)

# Game variables
GRAVITY = 0.5
JUMP_STRENGTH = -10
PIPE_SPEED = 3
PIPE_GAP = 200
PIPE_FREQUENCY = 1500  # milliseconds

class Bird:
    def __init__(self):
        self.x = 100
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        # Load Modi image and get actual dimensions
        self.image = pygame.image.load(get_asset_path('modi_g.png'))
        target_height = 60
        aspect_ratio = self.image.get_width() / self.image.get_height()
        target_width = int(target_height * aspect_ratio)
        self.image = pygame.transform.scale(self.image, (target_width, target_height))
        self.width = target_width
        self.height = target_height
        
    def jump(self):
        self.velocity = JUMP_STRENGTH
        
    def update(self):
        self.velocity += GRAVITY
        self.y += self.velocity
        
    def draw(self, screen):
        # Draw Modi image
        screen.blit(self.image, (int(self.x - self.width // 2), int(self.y - self.height // 2)))
        
    def get_rect(self):
        # Add 10 pixel slack on all sides
        slack = 10
        return pygame.Rect(self.x - self.width // 2 + slack, self.y - self.height // 2 + slack, 
                          self.width - slack * 2, self.height - slack * 2)

class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = 70
        self.gap_y = random.randint(150, SCREEN_HEIGHT - 150 - PIPE_GAP)
        self.scored = False
        # Load Rahul image
        self.image = pygame.image.load(get_asset_path('rahul_g.png'))
        
    def update(self):
        self.x -= PIPE_SPEED
        
    def draw(self, screen):
        ORANGE = (255, 140, 0)
        
        # Top pipe - draw orange background then tile Rahul images
        pygame.draw.rect(screen, ORANGE, (self.x, 0, self.width, self.gap_y))
        y_pos = 0
        while y_pos < self.gap_y:
            img_height = min(self.image.get_height(), self.gap_y - y_pos)
            scaled_img = pygame.transform.scale(self.image, (self.width, img_height))
            screen.blit(scaled_img, (self.x, y_pos))
            y_pos += img_height
        
        # Bottom pipe - draw orange background then tile Rahul images
        pygame.draw.rect(screen, ORANGE, (self.x, self.gap_y + PIPE_GAP, self.width, SCREEN_HEIGHT - self.gap_y - PIPE_GAP))
        y_pos = self.gap_y + PIPE_GAP
        while y_pos < SCREEN_HEIGHT:
            img_height = min(self.image.get_height(), SCREEN_HEIGHT - y_pos)
            scaled_img = pygame.transform.scale(self.image, (self.width, img_height))
            screen.blit(scaled_img, (self.x, y_pos))
            y_pos += img_height
        
    def collides(self, bird):
        bird_rect = bird.get_rect()
        top_pipe = pygame.Rect(self.x, 0, self.width, self.gap_y)
        bottom_pipe = pygame.Rect(self.x, self.gap_y + PIPE_GAP, 
                                 self.width, SCREEN_HEIGHT - self.gap_y - PIPE_GAP)
        return bird_rect.colliderect(top_pipe) or bird_rect.colliderect(bottom_pipe)
    
    def off_screen(self):
        return self.x < -self.width

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Modi Bird")
        # Set game icon
        icon = pygame.image.load(get_asset_path('modi_ji_head.ico'))
        pygame.display.set_icon(icon)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 50)
        self.small_font = pygame.font.Font(None, 30)
        self.title_font = pygame.font.Font(None, 70)
        self.fullscreen = False
        self.game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        # Load game over image
        self.game_over_image = pygame.image.load(get_asset_path('mulla_modi_g.png'))
        self.game_over_image = pygame.transform.scale(self.game_over_image, (300, 300))
        # Load and play background music
        pygame.mixer.music.load(get_asset_path('modi_g_song.mp3'))
        pygame.mixer.music.play(-1)  # -1 means loop indefinitely
        self.start_screen = True
        self.selected_option = 0  # 0 = New Game, 1 = Exit
        self.game_over_option = 0  # 0 = Restart, 1 = Exit
        self.reset()
        
    def reset(self):
        self.bird = Bird()
        self.pipes = [Pipe(SCREEN_WIDTH + 200)]
        self.score = 0
        self.game_over = False
        self.last_pipe_time = pygame.time.get_ticks()
        # Restart music from beginning
        pygame.mixer.music.stop()
        pygame.mixer.music.play(-1)
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if self.start_screen:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.selected_option = 0
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.selected_option = 1
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        if self.selected_option == 0:
                            self.start_screen = False
                        else:
                            return False
                elif self.game_over:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.game_over_option = 0
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.game_over_option = 1
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        if self.game_over_option == 0:
                            self.reset()
                        else:
                            return False
                elif event.key == pygame.K_SPACE:
                    self.bird.jump()
                elif event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                elif event.key == pygame.K_ESCAPE:
                    if self.fullscreen:
                        self.toggle_fullscreen()
                    else:
                        return False
        return True
        
    def update(self):
        if self.start_screen or self.game_over:
            return
            
        # Update bird
        self.bird.update()
        
        # Check if bird hits ground or ceiling
        if self.bird.y > SCREEN_HEIGHT - self.bird.height // 2 or self.bird.y < self.bird.height // 2:
            self.game_over = True
            # Stop music and play game over sound
            pygame.mixer.music.stop()
            game_over_sound = pygame.mixer.Sound(get_asset_path('lavde_na_bhojyam.mp3'))
            game_over_sound.play()
            
        # Add new pipes
        current_time = pygame.time.get_ticks()
        if current_time - self.last_pipe_time > PIPE_FREQUENCY:
            self.pipes.append(Pipe(SCREEN_WIDTH))
            self.last_pipe_time = current_time
            
        # Update pipes
        for pipe in self.pipes[:]:
            pipe.update()
            
            # Check collision
            if pipe.collides(self.bird):
                self.game_over = True
                # Stop music and play game over sound
                pygame.mixer.music.stop()
                game_over_sound = pygame.mixer.Sound(get_asset_path('lavde_na_bhojyam.mp3'))
                game_over_sound.play()
                
            # Check score
            if not pipe.scored and pipe.x + pipe.width < self.bird.x:
                pipe.scored = True
                self.score += 1
                
            # Remove off-screen pipes
            if pipe.off_screen():
                self.pipes.remove(pipe)
                
    def draw(self):
        # Get current screen dimensions
        screen_width, screen_height = self.screen.get_size()
        
        # Draw start screen
        if self.start_screen:
            self.game_surface.fill(BLUE)
            
            # Draw title
            title_text = self.title_font.render("MODI BIRD", True, WHITE)
            title_shadow = self.title_font.render("MODI BIRD", True, BLACK)
            self.game_surface.blit(title_shadow, (SCREEN_WIDTH // 2 - title_text.get_width() // 2 + 3, 103))
            self.game_surface.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 100))
            
            # Draw menu options
            new_game_color = YELLOW if self.selected_option == 0 else WHITE
            exit_color = YELLOW if self.selected_option == 1 else WHITE
            
            new_game_text = self.font.render("New Game", True, new_game_color)
            exit_text = self.font.render("Exit", True, exit_color)
            
            self.game_surface.blit(new_game_text, (SCREEN_WIDTH // 2 - new_game_text.get_width() // 2, 250))
            self.game_surface.blit(exit_text, (SCREEN_WIDTH // 2 - exit_text.get_width() // 2, 320))
            
            # Draw instructions with dynamic font sizing
            instruction_text1_str = "UP/DOWN or W/S to select"
            instruction_text2_str = "SPACE/ENTER to confirm"
            
            # Try to fit text, reduce font size if needed
            font_size = 30
            instruction_font = pygame.font.Font(None, font_size)
            instruction_text = instruction_font.render(instruction_text1_str, True, WHITE)
            instruction_text2 = instruction_font.render(instruction_text2_str, True, WHITE)
            
            # Reduce font size if text is too wide
            while (instruction_text.get_width() > SCREEN_WIDTH - 20 or 
                   instruction_text2.get_width() > SCREEN_WIDTH - 20) and font_size > 15:
                font_size -= 2
                instruction_font = pygame.font.Font(None, font_size)
                instruction_text = instruction_font.render(instruction_text1_str, True, WHITE)
                instruction_text2 = instruction_font.render(instruction_text2_str, True, WHITE)
            
            self.game_surface.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, 450))
            self.game_surface.blit(instruction_text2, (SCREEN_WIDTH // 2 - instruction_text2.get_width() // 2, 480))
            
            # Scale and center the game surface on the screen
            scaled_surface = pygame.transform.scale(self.game_surface, (screen_width, screen_height))
            self.screen.blit(scaled_surface, (0, 0))
            pygame.display.flip()
            return
        
        # Draw background
        self.game_surface.fill(BLUE)
        
        # Draw pipes
        for pipe in self.pipes:
            pipe.draw(self.game_surface)
            
        # Draw bird
        self.bird.draw(self.game_surface)
        
        # Draw score
        score_text = self.font.render(str(self.score), True, WHITE)
        score_shadow = self.font.render(str(self.score), True, BLACK)
        self.game_surface.blit(score_shadow, (SCREEN_WIDTH // 2 - score_text.get_width() // 2 + 2, 52))
        self.game_surface.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 50))
        
        # Draw game over screen
        if self.game_over:
            # Black background overlay
            self.game_surface.fill(BLACK)
            
            # Draw mulla modi image
            img_x = SCREEN_WIDTH // 2 - self.game_over_image.get_width() // 2
            img_y = SCREEN_HEIGHT // 2 - self.game_over_image.get_height() // 2 - 80
            self.game_surface.blit(self.game_over_image, (img_x, img_y))
            
            # Draw score
            score_text = self.font.render(f"Score: {self.score}", True, WHITE)
            self.game_surface.blit(score_text, 
                           (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 
                            img_y + self.game_over_image.get_height() + 10))
            
            # Draw menu options
            restart_color = YELLOW if self.game_over_option == 0 else WHITE
            exit_color = YELLOW if self.game_over_option == 1 else WHITE
            
            restart_text = self.font.render("Restart", True, restart_color)
            exit_text = self.font.render("Exit", True, exit_color)
            
            self.game_surface.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT - 150))
            self.game_surface.blit(exit_text, (SCREEN_WIDTH // 2 - exit_text.get_width() // 2, SCREEN_HEIGHT - 100))
            
            # Draw instruction with dynamic font sizing
            instruction_str = "UP/DOWN - SPACE/ENTER"
            font_size = 30
            instruction_font = pygame.font.Font(None, font_size)
            instruction_text = instruction_font.render(instruction_str, True, WHITE)
            
            # Reduce font size if text is too wide
            while instruction_text.get_width() > SCREEN_WIDTH - 20 and font_size > 15:
                font_size -= 2
                instruction_font = pygame.font.Font(None, font_size)
                instruction_text = instruction_font.render(instruction_str, True, WHITE)
            
            self.game_surface.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, SCREEN_HEIGHT - 40))
        
        # Scale and center the game surface on the screen
        if screen_width / screen_height > SCREEN_WIDTH / SCREEN_HEIGHT:
            # Screen is wider - fit to height
            scale_factor = screen_height / SCREEN_HEIGHT
            new_width = int(SCREEN_WIDTH * scale_factor)
            new_height = screen_height
            offset_x = (screen_width - new_width) // 2
            offset_y = 0
        else:
            # Screen is taller - fit to width
            scale_factor = screen_width / SCREEN_WIDTH
            new_width = screen_width
            new_height = int(SCREEN_HEIGHT * scale_factor)
            offset_x = 0
            offset_y = (screen_height - new_height) // 2
        
        # Fill screen with black and blit scaled game surface
        self.screen.fill(BLACK)
        scaled_surface = pygame.transform.scale(self.game_surface, (new_width, new_height))
        self.screen.blit(scaled_surface, (offset_x, offset_y))
        pygame.display.flip()
    
    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
        
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
