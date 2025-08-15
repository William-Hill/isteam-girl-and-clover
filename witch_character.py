import pygame
import sys
import os

# Initialize Pygame
pygame.init()

# Screen setup
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Witch Character Preview")

clock = pygame.time.Clock()
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PURPLE = (128, 0, 128)
DARK_GREEN = (0, 100, 0)
LIGHT_BROWN = (205, 133, 63)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
PEARL = (240, 248, 255)
SKIN_WHITE = (255, 228, 196)

def draw_witch_form(surface, x, y):
    """Draw the witch form of the antagonist"""
    
    # Witch hat (black)
    hat_points = [(x, y), (x - 30, y + 20), (x + 30, y + 20)]
    pygame.draw.polygon(surface, BLACK, hat_points)
    pygame.draw.rect(surface, BLACK, (x - 25, y + 20, 50, 10))
    
    # Head (white skin)
    pygame.draw.circle(surface, SKIN_WHITE, (x, y + 35), 25)
    
    # Hair (dark green)
    hair_points = [(x - 25, y + 35), (x - 30, y + 15), (x + 30, y + 15), (x + 25, y + 35)]
    pygame.draw.polygon(surface, DARK_GREEN, hair_points)
    
    # Eyes (black)
    pygame.draw.circle(surface, BLACK, (x - 8, y + 30), 3)
    pygame.draw.circle(surface, BLACK, (x + 8, y + 30), 3)
    
    # Nose (small black triangle)
    nose_points = [(x, y + 35), (x - 3, y + 40), (x + 3, y + 40)]
    pygame.draw.polygon(surface, BLACK, nose_points)
    
    # Mouth (small black line)
    pygame.draw.line(surface, BLACK, (x - 5, y + 45), (x + 5, y + 45), 2)
    
    # Body (purple dress)
    dress_points = [(x - 20, y + 60), (x + 20, y + 60), (x + 25, y + 120), (x - 25, y + 120)]
    pygame.draw.polygon(surface, PURPLE, dress_points)
    
    # Cat picture on dress (black)
    cat_x, cat_y = x, y + 85
    # Cat head
    pygame.draw.circle(surface, BLACK, (cat_x, cat_y), 8)
    # Cat ears
    pygame.draw.polygon(surface, BLACK, [(cat_x - 8, cat_y - 8), (cat_x - 12, cat_y - 15), (cat_x - 4, cat_y - 8)])
    pygame.draw.polygon(surface, BLACK, [(cat_x + 8, cat_y - 8), (cat_x + 12, cat_y - 15), (cat_x + 4, cat_y - 8)])
    # Cat eyes
    pygame.draw.circle(surface, WHITE, (cat_x - 3, cat_y - 2), 2)
    pygame.draw.circle(surface, WHITE, (cat_x + 3, cat_y - 2), 2)
    pygame.draw.circle(surface, BLACK, (cat_x - 3, cat_y - 2), 1)
    pygame.draw.circle(surface, BLACK, (cat_x + 3, cat_y - 2), 1)
    # Cat nose
    pygame.draw.polygon(surface, BLACK, [(cat_x, cat_y), (cat_x - 1, cat_y + 2), (cat_x + 1, cat_y + 2)])
    
    # Arms (purple)
    pygame.draw.rect(surface, PURPLE, (x - 35, y + 70, 15, 30))
    pygame.draw.rect(surface, PURPLE, (x + 20, y + 70, 15, 30))
    
    # Hands (white skin)
    pygame.draw.circle(surface, SKIN_WHITE, (x - 35, y + 100), 8)
    pygame.draw.circle(surface, SKIN_WHITE, (x + 35, y + 100), 8)
    
    # Legs (black)
    pygame.draw.rect(surface, BLACK, (x - 15, y + 120, 10, 40))
    pygame.draw.rect(surface, BLACK, (x + 5, y + 120, 10, 40))
    
    # Shoes (black pointy)
    shoe1_points = [(x - 15, y + 160), (x - 25, y + 160), (x - 20, y + 170)]
    pygame.draw.polygon(surface, BLACK, shoe1_points)
    shoe2_points = [(x + 5, y + 160), (x - 5, y + 160), (x, y + 170)]
    pygame.draw.polygon(surface, BLACK, shoe2_points)

def draw_shapeshifted_form(surface, x, y):
    """Draw the shapeshifted form of the antagonist"""
    
    # Head (lighter brown skin)
    pygame.draw.circle(surface, LIGHT_BROWN, (x, y + 35), 25)
    
    # Hair in two low buns (dark green)
    # Left bun
    pygame.draw.circle(surface, DARK_GREEN, (x - 15, y + 25), 8)
    # Right bun
    pygame.draw.circle(surface, DARK_GREEN, (x + 15, y + 25), 8)
    # Hair connecting to buns
    pygame.draw.rect(surface, DARK_GREEN, (x - 20, y + 20, 40, 10))
    
    # Eyes (black)
    pygame.draw.circle(surface, BLACK, (x - 8, y + 30), 3)
    pygame.draw.circle(surface, BLACK, (x + 8, y + 30), 3)
    
    # Nose (small)
    pygame.draw.circle(surface, BLACK, (x, y + 38), 2)
    
    # Mouth (small smile)
    pygame.draw.arc(surface, BLACK, (x - 5, y + 40, 10, 8), 0, 3.14, 2)
    
    # Pearl earrings
    pygame.draw.circle(surface, PEARL, (x - 25, y + 25), 3)
    pygame.draw.circle(surface, PEARL, (x + 25, y + 25), 3)
    
    # Red top
    top_points = [(x - 20, y + 60), (x + 20, y + 60), (x + 25, y + 100), (x - 25, y + 100)]
    pygame.draw.polygon(surface, RED, top_points)
    
    # Arms (red)
    pygame.draw.rect(surface, RED, (x - 35, y + 70, 15, 30))
    pygame.draw.rect(surface, RED, (x + 20, y + 70, 15, 30))
    
    # Hands (lighter brown skin)
    pygame.draw.circle(surface, LIGHT_BROWN, (x - 35, y + 100), 8)
    pygame.draw.circle(surface, LIGHT_BROWN, (x + 35, y + 100), 8)
    
    # Blue short pants
    pants_points = [(x - 25, y + 100), (x + 25, y + 100), (x + 30, y + 130), (x - 30, y + 130)]
    pygame.draw.polygon(surface, BLUE, pants_points)
    
    # Legs (lighter brown skin)
    pygame.draw.rect(surface, LIGHT_BROWN, (x - 15, y + 130, 10, 30))
    pygame.draw.rect(surface, LIGHT_BROWN, (x + 5, y + 130, 10, 30))
    
    # White sneakers
    pygame.draw.ellipse(surface, WHITE, (x - 20, y + 160, 15, 8))
    pygame.draw.ellipse(surface, WHITE, (x + 5, y + 160, 15, 8))
    # Shoe details
    pygame.draw.line(surface, BLACK, (x - 12, y + 164), (x - 8, y + 164), 1)
    pygame.draw.line(surface, BLACK, (x + 13, y + 164), (x + 17, y + 164), 1)

def main():
    """Main function to display both character forms"""
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
        
        # Clear screen
        screen.fill((200, 200, 200))  # Light gray background
        
        # Draw title
        font = pygame.font.Font(None, 36)
        title = font.render("Witch Antagonist Character Preview", True, BLACK)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 20))
        
        # Draw witch form on the left
        witch_label = font.render("Witch Form", True, BLACK)
        screen.blit(witch_label, (WIDTH//4 - witch_label.get_width()//2, 60))
        draw_witch_form(screen, WIDTH//4, 100)
        
        # Draw shapeshifted form on the right
        shapeshift_label = font.render("Shapeshifted Form", True, BLACK)
        screen.blit(shapeshift_label, (3*WIDTH//4 - shapeshift_label.get_width()//2, 60))
        draw_shapeshifted_form(screen, 3*WIDTH//4, 100)
        
        # Instructions
        instruction_font = pygame.font.Font(None, 24)
        instruction = instruction_font.render("Press ESC to exit", True, BLACK)
        screen.blit(instruction, (WIDTH//2 - instruction.get_width()//2, HEIGHT - 40))
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
