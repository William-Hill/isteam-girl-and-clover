import pygame
import sys
import glob
import os
import math

pygame.init()
pygame.mixer.init()

# Screen setup
WIDTH, HEIGHT = 800, 480
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Girl & Clover")

clock = pygame.time.Clock()
FPS = 60

# Colors
BROWN = (101, 67, 33)
EARTHY_GREEN = (65, 105, 45)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BUTTON_HOVER = (130, 90, 45)
GREEN = (0, 200, 0)
HIGHLIGHT = (200, 200, 60)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

# Fonts
font_large = pygame.font.Font(None, 50)
font_medium = pygame.font.Font(None, 32)
font_small = pygame.font.Font(None, 28)
font_dialog = pygame.font.Font(None, 24)

# ------------------
# Base Scene class
# ------------------
class SceneBase:
    def __init__(self):
        self.next_scene = self

    def process_input(self, events):
        pass

    def update(self):
        pass

    def render(self):
        pass

    def switch_to_scene(self, next_scene):
        self.next_scene = next_scene

# ------------------
# Menu Scene
# ------------------
class MenuScene(SceneBase):
    def __init__(self):
        super().__init__()
        try:
            self.bg = pygame.image.load("assets/menu_bg.png").convert()
            self.bg = pygame.transform.scale(self.bg, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill((30, 30, 30))

        # Buttons on the right side
        self.buttons = {
            "Play": pygame.Rect(WIDTH - 220, HEIGHT//2 - 90, 180, 60),
            "Quit": pygame.Rect(WIDTH - 220, HEIGHT//2 + 50, 180, 60),
        }

        try:
            pygame.mixer.music.load("assets/menu_music.mp3")
            pygame.mixer.music.play(-1)
        except:
            pass

        self.hovered_button = None

    def process_input(self, events):
        mouse_pos = pygame.mouse.get_pos()
        self.hovered_button = None
        for text, rect in self.buttons.items():
            if rect.collidepoint(mouse_pos):
                self.hovered_button = text
                break

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.hovered_button == "Play":
                    pygame.mixer.music.stop()
                    self.switch_to_scene(CutsceneScene())
                elif self.hovered_button == "Quit":
                    pygame.quit()
                    sys.exit()

    def update(self):
        pass

    def render(self):
        screen.blit(self.bg, (0, 0))
        for text, rect in self.buttons.items():
            color = BUTTON_HOVER if text == self.hovered_button else BROWN
            pygame.draw.rect(screen, color, rect, border_radius=6)
            label = font_large.render(text, True, EARTHY_GREEN)
            label_rect = label.get_rect(center=rect.center)
            screen.blit(label, label_rect)

# ------------------
# Cutscene Scene
# ------------------
class CutsceneScene(SceneBase):
    def __init__(self):
        super().__init__()
        try:
            self.bg = pygame.image.load("assets/cutscene_bg.png").convert()
            self.bg = pygame.transform.scale(self.bg, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill(BLACK)

        try:
            pygame.mixer.music.load("assets/cutscene_music.mp3")
            pygame.mixer.music.play(-1)
        except:
            pass

        # Narrated story, two sentences per chunk
        self.sentences = [
            "There once was a girl who played games endlessly, always chasing victory.",
            "She would grind for hours, doing anything to win, but soon grew tired and bored.",
            "So she joined forces with a friend to create a new game — something fresh and exciting.",
            "But as she dove into this new world, she was suddenly pulled inside the game itself.",
            "Unaware that her friend had designed this world as a test,",
            "she now faced a challenge beyond winning — one of patience, growth, and selflessness.",
            "Would she overcome this trial and find her way out, or be trapped forever within the game?"
        ]
        self.index = 0
        self.char_index = 0
        self.text_speed = 2  # characters per frame
        self.display_text = ""
        self.finished_current = False

    def process_input(self, events):
        for e in events:
            if (e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN) or (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1):
                if self.finished_current:
                    self.index += 2
                    if self.index >= len(self.sentences):
                        pygame.mixer.music.stop()
                        self.switch_to_scene(FallingScene())
                    else:
                        self.char_index = 0
                        self.finished_current = False

            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

    def update(self):
        if not self.finished_current:
            self.char_index += self.text_speed
            current_text = " ".join(self.sentences[self.index:self.index+2])
            if self.char_index > len(current_text):
                self.char_index = len(current_text)
                self.finished_current = True
            self.display_text = current_text[:self.char_index]

    def render(self):
        screen.blit(self.bg, (0, 0))
        # Draw dialogue box
        pygame.draw.rect(screen, BLACK, (0, HEIGHT - 140, WIDTH, 140))
        pygame.draw.rect(screen, WHITE, (0, HEIGHT - 140, WIDTH, 140), 3)

        # Simple word wrap
        wrapped_lines = []
        words = self.display_text.split(' ')
        line = ""
        for word in words:
            test_line = line + word + " "
            if font_small.size(test_line)[0] < WIDTH - 40:
                line = test_line
            else:
                wrapped_lines.append(line)
                line = word + " "
        wrapped_lines.append(line)

        y = HEIGHT - 120
        for wrapped_line in wrapped_lines:
            txt = font_small.render(wrapped_line.strip(), True, WHITE)
            screen.blit(txt, (20, y))
            y += 30

        prompt = font_small.render("[Press Enter or Left Click]", True, GREEN)
        screen.blit(prompt, (WIDTH - 280, HEIGHT - 40))

# ------------------
# Falling Scene (girl falls from sky into forest)
# ------------------
class FallingScene(SceneBase):
    def __init__(self):
        super().__init__()
        self.bg_color = (135, 206, 235)  # Sky blue
        self.elapsed = 0
        self.duration = 240  # 4 seconds at 60 FPS
        
        # Girl falling position
        self.girl_x = WIDTH // 2
        self.girl_y = -100  # Start above screen
        self.fall_speed = 3
        
        # Screen shake effect
        self.shake_intensity = 0
        self.shake_timer = 0
        self.shake_duration = 60  # 1 second of shake
        self.shake_offset_x = 0
        self.shake_offset_y = 0
        
        # Load cutscene background for falling scene
        try:
            self.bg = pygame.image.load("assets/cutscene_bg.png").convert()
            self.bg = pygame.transform.scale(self.bg, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill(BLACK)
        
        # Load girl falling sprite (use idle as fallback)
        try:
            self.girl_fall = pygame.image.load("assets/girl_idle.png").convert_alpha()
            self.girl_fall = pygame.transform.scale(self.girl_fall, (int(HEIGHT * 0.25), int(HEIGHT * 0.25)))
        except:
            self.girl_fall = pygame.Surface((80, 120))
            self.girl_fall.fill((255, 0, 0))
        
        # Text that appears after landing (all in dialogue boxes)
        self.text_lines = [
            "Ouch! That hurt...",
            "Where am I?",
            "This looks like a forest..."
        ]
        self.text_index = 0
        self.text_timer = 0
        self.show_text = False
        self.landed = False
        
        # Walking sequence after "Ouch! That hurt..."
        self.walking_after_ouch = False
        self.walking_timer = 0
        self.walking_duration = 180  # 3 seconds of walking
        
        # Mysterious voice sequence
        self.mysterious_voice_sequence = False
        self.voice_text = "Welcome Maya, you are trapped in a world of challenges and secrets, you must complete each trial if you want to escape. Every choice matters and only the cleverest will find their way out."
        self.voice_char_index = 0
        self.voice_display_text = ""
        self.voice_finished = False
        
        # Load walking animation
        try:
            self.girl_walk = []
            for filename in sorted(glob.glob("assets/girl_walk*.png"), key=lambda x: int(''.join(filter(str.isdigit, os.path.basename(x))) or 0)):
                img = pygame.image.load(filename).convert_alpha()
                img = pygame.transform.scale(img, (int(HEIGHT * 0.25), int(HEIGHT * 0.25)))
                self.girl_walk.append(img)
            if not self.girl_walk:
                self.girl_walk = [self.girl_fall]
            self.walk_frame = 0
        except:
            self.girl_walk = [self.girl_fall]
            self.walk_frame = 0
        
        # Load mysterious sound
        try:
            self.mysterious_sound = pygame.mixer.Sound("assets/Text 1.wav")  # Using Text sound as placeholder
        except:
            self.mysterious_sound = None

    def process_input(self, events):
        for e in events:
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

    def update(self):
        self.elapsed += 1
        
        # Girl falling animation
        if not self.landed:
            self.girl_y += self.fall_speed
            
            # Land on ground - trigger explosion effect
            if self.girl_y >= HEIGHT - 200:
                self.girl_y = HEIGHT - 200
                self.landed = True
                self.text_timer = 0
                self.show_text = True
                # Start screen shake effect
                self.shake_intensity = 15
                self.shake_timer = 0
        
        # Update screen shake
        if self.shake_intensity > 0:
            self.shake_timer += 1
            # Calculate shake offset with random-like pattern
            self.shake_offset_x = int(math.sin(self.shake_timer * 0.5) * self.shake_intensity)
            self.shake_offset_y = int(math.cos(self.shake_timer * 0.3) * self.shake_intensity)
            
            # Gradually reduce shake intensity
            if self.shake_timer > 30:  # After 0.5 seconds
                self.shake_intensity = max(0, self.shake_intensity - 0.5)
            
            # Stop shake after duration
            if self.shake_timer >= self.shake_duration:
                self.shake_intensity = 0
                self.shake_offset_x = 0
                self.shake_offset_y = 0
        
        # Show text after landing
        if self.show_text and not self.mysterious_voice_sequence:
            self.text_timer += 1
            
            # Change text every 2 seconds
            if self.text_timer > 120:  # 2 seconds
                self.text_timer = 0
                self.text_index += 1
                
                # After "Ouch! That hurt...", start walking sequence
                if self.text_index == 1:  # "Where am I?"
                    self.walking_after_ouch = True
                    self.walking_timer = 0
                
                # After "This looks like a forest...", start mysterious voice sequence
                if self.text_index == 2:  # "This looks like a forest..."
                    self.mysterious_voice_sequence = True
                    self.voice_char_index = 0
                    self.voice_finished = False
                    self.voice_display_text = ""
                    # Play mysterious sound
                    if self.mysterious_sound:
                        self.mysterious_sound.play()
            
            # Check if we've shown all text (but don't transition yet)
            if self.text_index >= len(self.text_lines):
                self.show_text = False
        
        # Walking sequence after "Ouch! That hurt..."
        if self.walking_after_ouch:
            self.walking_timer += 1
            self.walk_frame += 0.2
            if self.walk_frame >= len(self.girl_walk):
                self.walk_frame = 0
            
            # Move Maya across the screen as she walks
            self.girl_x += 2  # Move right as she walks
            
            # Stop walking after duration
            if self.walking_timer >= self.walking_duration:
                self.walking_after_ouch = False
        
        # Mysterious voice sequence
        if self.mysterious_voice_sequence:
            if not self.voice_finished:
                self.voice_char_index += 2  # Text speed
                if self.voice_char_index > len(self.voice_text):
                    self.voice_char_index = len(self.voice_text)
                    self.voice_finished = True
                self.voice_display_text = self.voice_text[:self.voice_char_index]
            else:
                self.text_timer += 1
                if self.text_timer > 180:  # 3 seconds pause after mysterious voice
                    # End mysterious voice sequence, transition to clover intro
                    self.switch_to_scene(CloverIntroScene())
                    return

    def render(self):
        # Create a temporary surface to apply shake effect
        temp_surface = pygame.Surface((WIDTH, HEIGHT))
        
        # Draw cutscene background
        temp_surface.blit(self.bg, (0, 0))
        
        # Draw falling girl or walking girl
        if self.walking_after_ouch:
            # Draw walking girl
            temp_surface.blit(self.girl_walk[int(self.walk_frame)], (self.girl_x - self.girl_walk[int(self.walk_frame)].get_width()//2, self.girl_y))
        else:
            # Draw falling girl
            temp_surface.blit(self.girl_fall, (self.girl_x - self.girl_fall.get_width()//2, self.girl_y))
        
        # Draw text after landing (all in dialogue boxes)
        if self.show_text and self.text_index < len(self.text_lines):
            # Draw dialogue box banner (positioned lower to not cover Maya)
            pygame.draw.rect(temp_surface, BLACK, (0, HEIGHT - 100, WIDTH, 100))
            pygame.draw.rect(temp_surface, WHITE, (0, HEIGHT - 100, WIDTH, 100), 3)
            
            # Draw current text
            text_surface = font_small.render(self.text_lines[self.text_index], True, WHITE)
            text_rect = text_surface.get_rect(center=(WIDTH // 2, HEIGHT - 50))
            temp_surface.blit(text_surface, text_rect)
        
        # Draw mysterious voice dialogue with banner (same style as intro cutscene)
        if self.mysterious_voice_sequence:
            # Draw dialogue box banner (positioned lower to not cover Maya)
            pygame.draw.rect(temp_surface, BLACK, (0, HEIGHT - 100, WIDTH, 100))
            pygame.draw.rect(temp_surface, WHITE, (0, HEIGHT - 100, WIDTH, 100), 3)
            
            # Simple word wrap for mysterious voice text
            wrapped_lines = []
            words = self.voice_display_text.split(' ')
            line = ""
            for word in words:
                test_line = line + word + " "
                if font_small.size(test_line)[0] < WIDTH - 40:
                    line = test_line
                else:
                    wrapped_lines.append(line)
                    line = word + " "
            wrapped_lines.append(line)
            
            y = HEIGHT - 80
            for wrapped_line in wrapped_lines:
                txt = font_small.render(wrapped_line.strip(), True, WHITE)
                temp_surface.blit(txt, (20, y))
                y += 25
        
        # Apply shake effect by drawing with offset
        screen.blit(temp_surface, (self.shake_offset_x, self.shake_offset_y))

# ------------------
# Clover Intro Scene (clover enters from left, follows Maya, she tells it to go away)
# ------------------
class CloverIntroScene(SceneBase):
    def __init__(self):
        super().__init__()
        self.elapsed = 0
        self.duration = 600  # 10 seconds at 60 FPS
        
        # Load cutscene background
        try:
            self.bg = pygame.image.load("assets/cutscene_bg.png").convert()
            self.bg = pygame.transform.scale(self.bg, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill(BLACK)
        
        # Load Maya (girl) animations
        try:
            self.maya_idle = pygame.image.load("assets/girl_idle.png").convert_alpha()
            self.maya_idle = pygame.transform.scale(self.maya_idle, (int(HEIGHT * 0.25), int(HEIGHT * 0.25)))
            self.maya_walk = []
            for filename in sorted(glob.glob("assets/girl_walk*.png"), key=lambda x: int(''.join(filter(str.isdigit, os.path.basename(x))) or 0)):
                img = pygame.image.load(filename).convert_alpha()
                img = pygame.transform.scale(img, (int(img.get_width()*0.6), int(img.get_height()*0.6)))
                self.maya_walk.append(img)
            if not self.maya_walk:
                self.maya_walk = [self.maya_idle]
            self.maya_frame = 0
        except:
            self.maya_idle = pygame.Surface((80, 120))
            self.maya_idle.fill((255, 0, 0))
            self.maya_walk = [self.maya_idle]
            self.maya_frame = 0
        
        # Load clover animations
        try:
            self.clover_idle = pygame.image.load("assets/clover_idle.png").convert_alpha()
            self.clover_idle = pygame.transform.scale(self.clover_idle, (int(HEIGHT * 0.2), int(HEIGHT * 0.2)))
            self.clover_walk = []
            for filename in sorted(glob.glob("assets/clover_walk*.png"), key=lambda x: int(''.join(filter(str.isdigit, os.path.basename(x))) or 0)):
                img = pygame.image.load(filename).convert_alpha()
                img = pygame.transform.scale(img, (int(img.get_width()*0.6), int(img.get_height()*0.6)))
                self.clover_walk.append(img)
            if not self.clover_walk:
                self.clover_walk = [self.clover_idle]
            self.clover_frame = 0
        except:
            self.clover_idle = pygame.Surface((60, 100))
            self.clover_idle.fill((0, 255, 0))
            self.clover_walk = [self.clover_idle]
            self.clover_frame = 0
        
        # Maya starts in center, will walk right
        self.maya_x = WIDTH // 2
        self.maya_y = HEIGHT - self.maya_idle.get_height() - 30
        self.maya_walking = False
        
        # Clover starts off screen left, will follow Maya
        self.clover_x = -100
        self.clover_y = HEIGHT - self.clover_idle.get_height() - 30
        self.clover_visible = False
        self.clover_following = False
        
        # Dialogue phases
        self.phase = 0  # 0: Maya alone, 1: Maya speaks, 2: Clover appears, 3: Clover speaks, 4: Maya reacts, 5: Clover explains, 6: Maya responds, 7: Clover lifts Maya
        self.phase_timer = 0
        
        # Text display
        self.dialogue_text = ""
        self.show_dialogue = False
        self.dialogue_timer = 0
        
        # Dialogue sequence
        self.dialogue_sequence = [
            "Hello?! Where am I? What is this place?",
            "Hey there!",
            "Whoa! Who or what are you?!",
            "Don't worry you're safe... for now. But to get out you will have to play my game. Are you ready for the first challenge.",
            "Do I really have a choice",
            "Ahhhhh!"
        ]
        self.dialogue_index = 0
        self.maya_lifted = False
        self.lift_timer = 0
        
        # Load portraits for dialogue boxes
        try:
            self.maya_portrait = pygame.image.load("assets/girl_idle.png").convert_alpha()
            self.maya_portrait = pygame.transform.scale(self.maya_portrait, (80, 80))
            self.clover_portrait = pygame.image.load("assets/clover_idle.png").convert_alpha()
            self.clover_portrait = pygame.transform.scale(self.clover_portrait, (80, 80))
        except:
            # Create placeholder portraits if images not found
            self.maya_portrait = pygame.Surface((80, 80))
            self.maya_portrait.fill((255, 0, 0))
            self.clover_portrait = pygame.Surface((80, 80))
            self.clover_portrait.fill((0, 255, 0))
        
        # Load cutscene background for looping
        try:
            self.cutscene_bg = pygame.image.load("assets/cutscene_bg.png").convert()
            self.cutscene_bg = pygame.transform.scale(self.cutscene_bg, (WIDTH, HEIGHT))
        except:
            self.cutscene_bg = pygame.Surface((WIDTH, HEIGHT))
            self.cutscene_bg.fill((100, 150, 100))
        
        # Background scroll variables
        self.bg_offset = 0
        self.bg_scroll_speed = 2

    def process_input(self, events):
        for e in events:
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            # Handle Enter key for dialogue progression
            if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN:
                if self.show_dialogue:
                    # Move to next phase
                    if self.phase == 1:  # Maya's first dialogue
                        self.phase = 2
                        self.phase_timer = 0
                        self.clover_visible = True
                        self.show_dialogue = True
                        self.dialogue_text = self.dialogue_sequence[1]
                        self.dialogue_timer = 0
                    elif self.phase == 2:  # Clover's greeting
                        self.phase = 3
                        self.phase_timer = 0
                        self.show_dialogue = True
                        self.dialogue_text = self.dialogue_sequence[2]
                        self.dialogue_timer = 0
                    elif self.phase == 3:  # Maya's reaction
                        self.phase = 4
                        self.phase_timer = 0
                        self.show_dialogue = True
                        self.dialogue_text = self.dialogue_sequence[3]
                        self.dialogue_timer = 0
                    elif self.phase == 4:  # Clover's explanation
                        self.phase = 5
                        self.phase_timer = 0
                        self.show_dialogue = True
                        self.dialogue_text = self.dialogue_sequence[4]
                        self.dialogue_timer = 0
                    elif self.phase == 5:  # Maya's response
                        self.phase = 6
                        self.phase_timer = 0
                        self.maya_lifted = True
                        self.lift_timer = 0
                        self.show_dialogue = True
                        self.dialogue_text = self.dialogue_sequence[5]
                        self.dialogue_timer = 0
                    elif self.phase == 6:  # Maya's scream
                        # Start the lifting sequence and hide dialogue box
                        self.lift_timer = 0
                        self.show_dialogue = False

    def update(self):
        self.elapsed += 1
        self.phase_timer += 1
        
        # Safety check - if we've been in this scene too long, force transition
        if self.elapsed > 1800:  # 30 seconds at 60 FPS
            self.switch_to_scene(GameplayScene())
            return
        
        # Phase 0: Maya appears and starts dialogue
        if self.phase == 0 and self.phase_timer > 60:  # 1 second delay
            self.phase = 1
            self.phase_timer = 0
            self.show_dialogue = True
            self.dialogue_text = self.dialogue_sequence[0]
            self.dialogue_timer = 0
        
        # Phase 1: Maya speaks, wait for Enter
        elif self.phase == 1:
            # Wait for Enter key (handled in process_input)
            pass
        
        # Phase 2: Clover appears and speaks, wait for Enter
        elif self.phase == 2:
            # Wait for Enter key (handled in process_input)
            pass
        
        # Phase 3: Maya reacts to Clover, wait for Enter
        elif self.phase == 3:
            # Wait for Enter key (handled in process_input)
            pass
        
        # Phase 4: Clover explains the game, wait for Enter
        elif self.phase == 4:
            # Wait for Enter key (handled in process_input)
            pass
        
        # Phase 5: Maya responds, wait for Enter
        elif self.phase == 5:
            # Wait for Enter key (handled in process_input)
            pass
        
        # Phase 6: Clover lifts Maya and she screams
        elif self.phase == 6:
            self.lift_timer += 1
            # Lift Maya up gradually
            if self.lift_timer < 60:  # 1 second of lifting
                self.maya_y -= 2
            elif self.lift_timer < 120:  # Hold her up for 1 second
                pass
            elif self.lift_timer < 180:  # Hide Clover and dialogue box
                self.clover_visible = False
                self.show_dialogue = False
            else:  # 3 seconds total, transition to gameplay
                self.switch_to_scene(GameplayScene())
                return
        
        # Update background scroll when Maya walks
        if self.phase >= 2:  # Before "Welcome Maya" dialogue, start background scroll
            self.bg_offset += self.bg_scroll_speed
            if self.bg_offset >= WIDTH:
                self.bg_offset = 0
        
        # Update dialogue display - no automatic timer, wait for Enter key
        pass

    def render(self):
        # Draw looping cutscene background
        def blit_wrap(surface, img, offset_x):
            w = img.get_width()
            x = -offset_x % w
            surface.blit(img, (x, 0))
            if x > 0:
                surface.blit(img, (x - w, 0))
        
        if self.phase >= 2:  # Use looping background before "Welcome Maya" dialogue
            blit_wrap(screen, self.cutscene_bg, self.bg_offset)
        else:
            screen.blit(self.bg, (0, 0))
        
        # Draw Maya
        screen.blit(self.maya_idle, (self.maya_x, self.maya_y))
        
        # Draw Clover if visible
        if self.clover_visible:
            screen.blit(self.clover_idle, (self.clover_x, self.clover_y))
        
        # Draw dialogue text in dialogue box
        if self.show_dialogue:
            # Draw smaller dialogue box banner so girl is always visible
            pygame.draw.rect(screen, BLACK, (0, HEIGHT - 80, WIDTH, 80))
            pygame.draw.rect(screen, WHITE, (0, HEIGHT - 80, WIDTH, 80), 3)
            
            # Determine who is speaking and show appropriate portrait
            if self.phase in [1]:  # Maya speaking
                portrait = self.maya_portrait
                portrait_x = 20
                portrait_y = HEIGHT - 80 - portrait.get_height() + 20
                screen.blit(portrait, (portrait_x, portrait_y))
                text_x = portrait_x + portrait.get_width() + 20
            elif self.phase in [2, 4]:  # Clover speaking
                portrait = self.clover_portrait
                portrait_x = 20
                portrait_y = HEIGHT - 80 - portrait.get_height() + 20
                screen.blit(portrait, (portrait_x, portrait_y))
                text_x = portrait_x + portrait.get_width() + 20
            else:  # Maya speaking (phases 3, 5, 6)
                portrait = self.maya_portrait
                portrait_x = 20
                portrait_y = HEIGHT - 80 - portrait.get_height() + 20
                screen.blit(portrait, (portrait_x, portrait_y))
                text_x = portrait_x + portrait.get_width() + 20
            
            # Simple word wrap for dialogue text
            wrapped_lines = []
            words = self.dialogue_text.split(' ')
            line = ""
            for word in words:
                test_line = line + word + " "
                if font_small.size(test_line)[0] < WIDTH - text_x - 20:
                    line = test_line
                else:
                    wrapped_lines.append(line)
                    line = word + " "
            wrapped_lines.append(line)
            
            y = HEIGHT - 60
            for wrapped_line in wrapped_lines:
                txt = font_small.render(wrapped_line.strip(), True, WHITE)
                screen.blit(txt, (text_x, y))
                y += 25
            
            # Add "Press Enter" prompt
            if self.phase in [1, 2, 3, 4, 5, 6]:  # All dialogue phases except 0
                prompt_text = "Press Enter to continue..."
                prompt = font_small.render(prompt_text, True, (200, 200, 200))
                screen.blit(prompt, (WIDTH - 200, HEIGHT - 20))

# ------------------
# Initial Self Dialogue Scene (girl alone, sitting, white text no box)
# ------------------
class InitialSelfDialogueScene(SceneBase):
    def __init__(self):
        super().__init__()
        self.bg_color = (30, 30, 30)
        self.text_lines = [
            "How did I get here?",
            "What's going on?",
            "I don’t remember wandering into these woods...",
            "Maybe I should try to find a way out."
        ]
        self.index = 0
        self.char_index = 0
        self.text_speed = 2
        self.display_text = ""
        self.finished_current = False

        # Placeholder for girl_sit image
        try:
            self.girl_sit = pygame.image.load("assets/girl_sit.png").convert_alpha()
            self.girl_sit = pygame.transform.scale(
                self.girl_sit,
                (int(self.girl_sit.get_width()*0.6), int(self.girl_sit.get_height()*0.6))
            )
        except:
            self.girl_sit = pygame.Surface((80, 120))
            self.girl_sit.fill((255, 0, 0))

    def process_input(self, events):
        for e in events:
            if (e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN) or (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1):
                if self.finished_current:
                    self.index += 1
                    if self.index >= len(self.text_lines):
                        self.switch_to_scene(IntroAnimationScene())
                    else:
                        self.char_index = 0
                        self.finished_current = False

            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

    def update(self):
        if not self.finished_current:
            self.char_index += self.text_speed
            current_text = self.text_lines[self.index]
            if self.char_index > len(current_text):
                self.char_index = len(current_text)
                self.finished_current = True
            self.display_text = current_text[:self.char_index]

    def render(self):
        screen.fill(self.bg_color)
        # Draw girl sitting on left side
        screen.blit(self.girl_sit, (50, HEIGHT - self.girl_sit.get_height() - 30))

        # Draw white text near bottom without box
        text_surface = font_small.render(self.display_text, True, WHITE)
        screen.blit(text_surface, (50, HEIGHT - 80))

        prompt = font_small.render("[Press Enter or Left Click]", True, GREEN)
        screen.blit(prompt, (WIDTH - 280, HEIGHT - 40))

# ------------------
# Intro Animation Scene (girl walks in from left, clover follows)
# ------------------
class IntroAnimationScene(SceneBase):
    def __init__(self):
        super().__init__()
        self.elapsed = 0
        self.duration = 300  # frames ~5 seconds at 60 FPS

        # Load girl animations
        try:
            self.girl_walk = []
            for filename in sorted(
                glob.glob("assets/girl_walk*.png"),
                key=lambda x: int(''.join(filter(str.isdigit, os.path.basename(x))) or 0)
            ):
                img = pygame.image.load(filename).convert_alpha()
                img = pygame.transform.scale(
                    img,
                    (int(img.get_width()*0.6), int(img.get_height()*0.6))
                )
                self.girl_walk.append(img)
            if not self.girl_walk:
                raise Exception("No girl_walk frames found")
            self.girl_frame = 0
        except:
            surf = pygame.Surface((50, 100))
            surf.fill((255, 0, 0))
            self.girl_walk = [surf]
            self.girl_frame = 0

        # Load clover animations
        try:
            self.clover_walk = []
            for filename in sorted(
                glob.glob("assets/clover_walk*.png"),
                key=lambda x: int(''.join(filter(str.isdigit, os.path.basename(x))) or 0)
            ):
                img = pygame.image.load(filename).convert_alpha()
                img = pygame.transform.scale(
                    img,
                    (int(img.get_width()*0.6), int(img.get_height()*0.6))
                )
                self.clover_walk.append(img)
            if not self.clover_walk:
                raise Exception("No clover_walk frames found")
            self.clover_frame = 0
        except:
            surf = pygame.Surface((40, 80))
            surf.fill((0, 255, 0))
            self.clover_walk = [surf]
            self.clover_frame = 0

        # Positions (start off screen left)
        self.girl_x = -100
        self.girl_y = HEIGHT - self.girl_walk[0].get_height() - 30

        self.clover_x = self.girl_x - 60
        self.clover_y = HEIGHT - self.clover_walk[0].get_height() - 30

    def process_input(self, events):
        for e in events:
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

    def update(self):
        # Move girl and clover right for duration
        if self.elapsed < self.duration:
            self.girl_x += 3
            self.clover_x = self.girl_x - 60

            # Animate walk frames
            self.girl_frame += 0.2
            if self.girl_frame >= len(self.girl_walk):
                self.girl_frame = 0

            self.clover_frame += 0.2
            if self.clover_frame >= len(self.clover_walk):
                self.clover_frame = 0

            self.elapsed += 1
        else:
            self.switch_to_scene(GameplayScene())

    def render(self):
        screen.fill((30, 30, 30))
        # Draw girl and clover walking
        screen.blit(self.girl_walk[int(self.girl_frame)], (self.girl_x, self.girl_y))
        screen.blit(self.clover_walk[int(self.clover_frame)], (self.clover_x, self.clover_y))

# ------------------
# Gameplay Scene (girl + clover controlled side scroller)
# with timer, NPC encounter, choices, obstacles
# ------------------
class GameplayScene(SceneBase):
    def __init__(self):
        super().__init__()

        # Load backgrounds
        try:
            self.bg_layer1 = pygame.transform.scale(
                pygame.image.load("assets/bg_layer1.png").convert(), (WIDTH, HEIGHT)
            )
            self.bg_layer2 = pygame.transform.scale(
                pygame.image.load("assets/bg_layer2.png").convert_alpha(), (WIDTH, HEIGHT)
            )
            self.bg_layer3 = pygame.transform.scale(
                pygame.image.load("assets/bg_layer3.png").convert_alpha(), (WIDTH, HEIGHT)
            )
            self.bg_layer4 = pygame.transform.scale(
                pygame.image.load("assets/bg_layer4.png").convert_alpha(), (WIDTH, HEIGHT)
            )
        except Exception as e:
            print(f"Error loading backgrounds: {e}")
            self.bg_layer1 = pygame.Surface((WIDTH, HEIGHT))
            self.bg_layer1.fill((0, 100, 0))
            self.bg_layer2 = self.bg_layer1.copy()
            self.bg_layer3 = self.bg_layer1.copy()
            self.bg_layer4 = self.bg_layer1.copy()

        # Helpers for scaling and loading animations
        def scale_image(img, target_height):
            aspect_ratio = img.get_width() / img.get_height()
            new_width = int(target_height * aspect_ratio)
            return pygame.transform.scale(img, (new_width, target_height))

        def load_animation_frames(pattern, target_height):
            frames = []
            for filename in sorted(
                glob.glob(pattern),
                key=lambda x: int(''.join(filter(str.isdigit, os.path.basename(x))) or 0)
            ):
                frames.append(scale_image(pygame.image.load(filename).convert_alpha(), target_height))
            return frames

        GIRL_TARGET_HEIGHT = int(HEIGHT * 0.35)
        CLOVER_TARGET_HEIGHT = int(HEIGHT * 0.25)

        try:
            self.girl_idle = scale_image(pygame.image.load("assets/girl_idle.png").convert_alpha(), GIRL_TARGET_HEIGHT)
            self.girl_walk = load_animation_frames("assets/girl_walk*.png", GIRL_TARGET_HEIGHT)
            self.girl_backwalk = load_animation_frames("assets/girl_backwalk*.png", GIRL_TARGET_HEIGHT)
            self.girl_jump = load_animation_frames("assets/girl_jump*.png", GIRL_TARGET_HEIGHT)

            self.clover_idle = scale_image(pygame.image.load("assets/clover_idle.png").convert_alpha(), CLOVER_TARGET_HEIGHT)
            self.clover_walk = load_animation_frames("assets/clover_walk*.png", CLOVER_TARGET_HEIGHT)
            self.clover_backwalk = load_animation_frames("assets/clover_backwalk*.png", CLOVER_TARGET_HEIGHT)
            self.clover_jump = load_animation_frames("assets/clover_jump*.png", CLOVER_TARGET_HEIGHT)
        except Exception as e:
            print(f"Error loading character animations: {e}")
            self.girl_idle = pygame.Surface((50, 100))
            self.girl_idle.fill((255, 0, 0))
            self.girl_walk = [self.girl_idle]
            self.girl_backwalk = [self.girl_idle]
            self.girl_jump = [self.girl_idle]

            self.clover_idle = pygame.Surface((40, 80))
            self.clover_idle.fill((0, 255, 0))
            self.clover_walk = [self.clover_idle]
            self.clover_backwalk = [self.clover_idle]
            self.clover_jump = [self.clover_idle]

        try:
            pygame.mixer.music.load("assets/bg_music.mp3")
            pygame.mixer.music.play(-1)
        except:
            pass

        try:
            self.jump_sound = pygame.mixer.Sound("assets/jump_sound.wav")
            self.walk_sound = pygame.mixer.Sound("assets/walk_sound.wav")
        except:
            self.jump_sound = None
            self.walk_sound = None

        # Gameplay variables
        self.level_width = 3000  # Width of your entire level in pixels

        self.camera_x = 0  # Camera position in world coords

        # Player world position (girl always roughly centered)
        self.girl_world_x = WIDTH // 2
        self.girl_y = -self.girl_idle.get_height()
        self.velocity_y = 0
        self.on_ground = False

        # Clover follows girl at fixed offset
        self.clover_offset_x = -60
        self.clover_y = HEIGHT - self.clover_idle.get_height()
        self.clover_x = -200
        self.clover_visible = False

        # Animation frames
        self.girl_frame = 0
        self.clover_frame = 0

        # Current images
        self.girl_img = self.girl_jump[0]
        self.clover_img = self.clover_idle

        # Dialogue control
        self.in_dialogue = False
        self.in_choice_menu = False

        # Timer: 10 minutes in seconds
        self.total_time = 10 * 60
        self.time_left = self.total_time

        # Dialogue data placeholders for NPC
        self.npc_x = 1500  # NPC position in world coords
        self.npc_triggered = False
        self.npc_active = False
        self.show_npc_prompt = False

        # Portraits
        try:
            self.girl_portrait = pygame.image.load("assets/girl_portrait.png").convert_alpha()
            self.girl_portrait = pygame.transform.scale(self.girl_portrait, (180, 180))
        except:
            self.girl_portrait = pygame.Surface((180, 180))
            self.girl_portrait.fill((255, 0, 0))

        # Load ogre assets
        try:
            self.ogre_idle = pygame.image.load("assets/ogre_idle.png").convert_alpha()
            self.ogre_idle = pygame.transform.scale(self.ogre_idle, (int(HEIGHT * 0.3), int(HEIGHT * 0.3)))
        except:
            self.ogre_idle = pygame.Surface((80, 120))
            self.ogre_idle.fill((139, 69, 19))  # Brown color for ogre
        
        try:
            self.npc_portrait = pygame.image.load("assets/ogre_portrait.png").convert_alpha()
            self.npc_portrait = pygame.transform.scale(self.npc_portrait, (180, 180))
        except:
            self.npc_portrait = pygame.Surface((180, 180))
            self.npc_portrait.fill((139, 69, 19))  # Brown color for ogre

        try:
            self.clover_portrait = pygame.image.load("assets/clover_portrait.png").convert_alpha()
            self.clover_portrait = pygame.transform.scale(self.clover_portrait, (180, 180))
        except:
            self.clover_portrait = pygame.Surface((180, 180))
            self.clover_portrait.fill((0, 255, 0))

        # Dialogue text & choices
        self.dialogue_text = ""
        self.char_index = 0
        self.text_speed = 2
        self.finished_current = False

        # Dialogue state: "npc_speak", "player_choices", "player_speak", or None
        self.dialogue_state = None

        # Ogre dialogue - more aggressive
        self.npc_dialogue_lines = [
            "GRRR! Who dares enter my territory?!",
            "You puny human think you can just walk through here?",
            "I've been waiting for someone foolish enough to challenge me!",
            "You better be ready for a REAL test of strength!",
            "Let's see if you can survive my obstacle course, weakling!"
        ]
        self.npc_dialogue_index = 0

        # Player choices for the question
        # Each tuple: (text, selfishness_level, time_cost_seconds)
        self.choices = [
            ("Help the village, no matter the cost.", 0, 40),
            ("I'll help, but only if it benefits me.", 2, 25),
            ("Maybe, if there's something in it for me.", 3, 15),
            ("I don't care about your problems.", 5, 5),
            ("Ignore and keep walking.", 6, 0),
            ("Try to reason for a peaceful solution.", 1, 30),
        ]
        self.choice_index = 0
        self.player_choice_made = False

        # Track player "selflessness score"
        self.selflessness_points = 0

        # Dialogue box
        self.dialogue_box_height = 220
        self.dialogue_box_y = HEIGHT - self.dialogue_box_height

        # Intro states
        self.state = "intro_drop"
        self.intro_lines = [
            "That was quite a fall...",
            "I should get moving."
        ]
        self.intro_index = 0
        self.intro_char_index = 0
        self.intro_finished = False
        self.girl_line = ""  # Remove the "get away from me" text
        self.girl_line_index = 0
        self.girl_line_finished = False
        self.clover_silence_count = 0
        self.walk_off_counter = 0

    def draw_background(self):
        # Draw parallax backgrounds offset by camera_x
        def blit_wrap(surface, img, offset_x):
            w = img.get_width()
            x = -offset_x % w
            surface.blit(img, (x, 0))
            if x > 0:
                surface.blit(img, (x - w, 0))

        screen.blit(self.bg_layer1, (0, 0))
        blit_wrap(screen, self.bg_layer2, self.camera_x * 0.5)
        blit_wrap(screen, self.bg_layer3, self.camera_x * 0.75)
        blit_wrap(screen, self.bg_layer4, self.camera_x * 1)

    def process_input(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if self.state == "self_dialogue":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    if self.intro_finished:
                        self.intro_index += 1
                        if self.intro_index >= len(self.intro_lines):
                            self.state = "await_move"
                            self.intro_char_index = 0
                            self.intro_finished = False
                        else:
                            self.intro_char_index = 0
                            self.intro_finished = False

            elif self.state == "clover_dialogue_girl":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    if self.girl_line_finished:
                        self.state = "clover_dialogue_clover"
                        self.finished_current = True

            elif self.state == "clover_dialogue_clover":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    self.clover_silence_count += 1
                    if self.clover_silence_count >= 3:
                        self.state = "walk_off"
                    # no dialogue text to advance

                    elif self.state == "play":
                        if self.in_dialogue:
                            if event.type == pygame.KEYDOWN:
                                if self.dialogue_state == "npc_speak":
                                    if event.key == pygame.K_RETURN:
                                        self.advance_npc_dialogue()
                                elif self.dialogue_state == "player_choices":
                                    if event.key == pygame.K_UP:
                                        self.choice_index = (self.choice_index - 1) % len(self.choices)
                                    elif event.key == pygame.K_DOWN:
                                        self.choice_index = (self.choice_index + 1) % len(self.choices)
                                    elif event.key == pygame.K_RETURN:
                                        self.select_choice()
                                elif self.dialogue_state == "player_speak":
                                    if event.key == pygame.K_RETURN:
                                        self.advance_player_dialogue()
                        else:
                            if event.type == pygame.KEYDOWN:
                                if event.key == pygame.K_e or event.key == pygame.K_E:
                                    distance = abs(self.girl_world_x - self.npc_x)
                                    if distance < 150:
                                        if not hasattr(self, 'ogre_clicked'):
                                            self.ogre_clicked = False
                                        
                                        if not self.ogre_clicked:
                                            # First click - show "Play" prompt
                                            self.ogre_clicked = True
                                        else:
                                            # Second click - start river challenge
                                            self.switch_to_scene(RiverChallengeScene())
                                elif event.key == pygame.K_v:
                                    self.switch_to_scene(FirstChallengeScene())
                                elif event.key == pygame.K_b:
                                    self.switch_to_scene(FirstHostileNPCScene())
                                elif event.key == pygame.K_o:
                                    self.switch_to_scene(ObstacleCourseScene())

    def advance_npc_dialogue(self):
        if not self.finished_current:
            self.char_index = len(self.npc_dialogue_lines[self.npc_dialogue_index])
            self.dialogue_text = self.npc_dialogue_lines[self.npc_dialogue_index]
            self.finished_current = True
            return

        self.npc_dialogue_index += 1
        if self.npc_dialogue_index >= len(self.npc_dialogue_lines):
            # Transition to obstacle course instead of choices
            self.switch_to_scene(ObstacleCourseScene())
            return

        self.char_index = 0
        self.finished_current = False
        self.dialogue_text = ""

    def select_choice(self):
        text, selfishness, time_cost = self.choices[self.choice_index]
        self.selflessness_points += (5 - selfishness)
        self.time_left -= time_cost
        if self.time_left < 0:
            self.time_left = 0
        self.player_choice_text = text
        self.dialogue_state = "player_speak"
        self.finished_current = False
        self.char_index = 0
        self.dialogue_text = text

    def advance_player_dialogue(self):
        if not self.finished_current:
            self.char_index = len(self.player_choice_text)
            self.dialogue_text = self.player_choice_text
            self.finished_current = True
            return
        self.in_dialogue = False
        self.dialogue_state = None
        self.dialogue_text = ""
        self.player_choice_made = False

    def update(self):
        dt = clock.get_time() / 1000

        if self.state == "intro_drop":
            self.velocity_y += 0.5
            self.girl_y += self.velocity_y
            self.girl_frame += 0.15
            if self.girl_frame >= len(self.girl_jump):
                self.girl_frame = 0
            self.girl_img = self.girl_jump[int(self.girl_frame)]
            if self.girl_y >= HEIGHT - self.girl_idle.get_height():
                self.girl_y = HEIGHT - self.girl_idle.get_height()
                self.velocity_y = 0
                self.on_ground = True
                self.state = "self_dialogue"

        elif self.state == "self_dialogue":
            if not self.intro_finished:
                self.intro_char_index += self.text_speed
                line = self.intro_lines[self.intro_index]
                if self.intro_char_index > len(line):
                    self.intro_char_index = len(line)
                    self.intro_finished = True
                self.dialogue_text = line[:self.intro_char_index]
            self.girl_img = self.girl_idle

        elif self.state == "await_move":
            keys = pygame.key.get_pressed()
            moving_left = keys[pygame.K_LEFT]
            moving_right = keys[pygame.K_RIGHT]
            if moving_left and not moving_right:
                self.girl_world_x -= 4
            if moving_right and not moving_left:
                self.girl_world_x += 4
                if not self.clover_visible:
                    self.state = "clover_enter"
                    self.clover_visible = True
                    self.clover_x = -self.clover_idle.get_width()
            self.girl_img = self.girl_walk[int(self.girl_frame % len(self.girl_walk))] if (moving_left or moving_right) else self.girl_idle
            if moving_left or moving_right:
                self.girl_frame += 0.1
            self.camera_x = 0

        elif self.state == "clover_enter":
            self.clover_x += 5
            if self.clover_x >= self.girl_world_x + self.clover_offset_x:
                self.clover_x = self.girl_world_x + self.clover_offset_x
                self.state = "clover_dialogue_girl"
            self.clover_frame += 0.2
            if self.clover_frame >= len(self.clover_walk):
                self.clover_frame = 0
            self.clover_img = self.clover_walk[int(self.clover_frame)]
            self.girl_img = self.girl_idle

        elif self.state == "clover_dialogue_girl":
            if not self.girl_line_finished:
                self.girl_line_index += self.text_speed
                if self.girl_line_index > len(self.girl_line):
                    self.girl_line_index = len(self.girl_line)
                    self.girl_line_finished = True
                self.dialogue_text = self.girl_line[:self.girl_line_index]
            self.girl_img = self.girl_idle
            self.clover_img = self.clover_idle

        elif self.state == "clover_dialogue_clover":
            self.girl_img = self.girl_idle
            self.clover_img = self.clover_idle

        elif self.state == "walk_off":
            self.girl_world_x += 3
            self.clover_x = self.girl_world_x + self.clover_offset_x
            self.girl_frame += 0.1
            if self.girl_frame >= len(self.girl_walk):
                self.girl_frame = 0
            self.clover_frame += 0.1
            if self.clover_frame >= len(self.clover_walk):
                self.clover_frame = 0
            self.girl_img = self.girl_walk[int(self.girl_frame)]
            self.clover_img = self.clover_walk[int(self.clover_frame)]
            self.walk_off_counter += 1
            if self.walk_off_counter > 120:
                self.state = "play"
                self.time_left = self.total_time

        elif self.state == "play":
            if self.in_dialogue:
                if not self.finished_current:
                    self.char_index += self.text_speed
                    if self.dialogue_state == "npc_speak":
                        current_line = self.npc_dialogue_lines[self.npc_dialogue_index]
                    elif self.dialogue_state == "player_speak":
                        current_line = self.player_choice_text
                    else:
                        current_line = ""

                    if self.char_index > len(current_line):
                        self.char_index = len(current_line)
                        self.finished_current = True
                        self.dialogue_text = current_line[:self.char_index]

                self.velocity_y = 0
            else:
                keys = pygame.key.get_pressed()
                moving_left = keys[pygame.K_LEFT]
                moving_right = keys[pygame.K_RIGHT]

                # Check collision with ogre before movement
                ogre_left_boundary = self.npc_x - 80  # Ogre's left boundary
                
                if moving_left and not moving_right:
                    new_x = self.girl_world_x - 4
                    if new_x >= 0 and new_x < ogre_left_boundary:
                        self.girl_world_x = new_x
                    elif new_x < 0:
                        self.girl_world_x = 0
                if moving_right and not moving_left:
                    new_x = self.girl_world_x + 4
                    if new_x <= self.level_width and new_x < ogre_left_boundary:
                        self.girl_world_x = new_x
                    elif new_x > self.level_width:
                        self.girl_world_x = self.level_width

                # Jumping controls
                if keys[pygame.K_SPACE] and self.on_ground:
                    self.velocity_y = -10
                    self.on_ground = False
                    if self.jump_sound:
                        self.jump_sound.play()

                # Physics
                self.velocity_y += 0.5
                self.girl_y += self.velocity_y

                if self.girl_y >= HEIGHT - self.girl_idle.get_height():
                    self.girl_y = HEIGHT - self.girl_idle.get_height()
                    self.velocity_y = 0
                    self.on_ground = True

                # Camera and clover positioning
                half_screen = WIDTH // 2
                if self.girl_world_x < half_screen:
                    self.camera_x = 0
                elif self.girl_world_x > self.level_width - half_screen:
                    self.camera_x = self.level_width - WIDTH
                else:
                    self.camera_x = self.girl_world_x - half_screen

                self.clover_x = self.girl_world_x + self.clover_offset_x
                self.clover_y = HEIGHT - self.clover_idle.get_height()

            # Handle girl animation
            if not self.on_ground:
                self.girl_frame += 0.15
                if self.girl_frame >= len(self.girl_jump):
                    self.girl_frame = 0
                self.girl_img = self.girl_jump[int(self.girl_frame)]
            elif moving_left or moving_right:
                self.girl_frame += 0.1
                if moving_left:
                    if self.girl_frame >= len(self.girl_backwalk):
                        self.girl_frame = 0
                    self.girl_img = self.girl_backwalk[int(self.girl_frame)]
                else:
                    if self.girl_frame >= len(self.girl_walk):
                        self.girl_frame = 0
                    self.girl_img = self.girl_walk[int(self.girl_frame)]
            else:
                self.girl_img = self.girl_idle

            if not self.on_ground:
                self.clover_frame += 0.15
                if self.clover_frame >= len(self.clover_jump):
                    self.clover_frame = 0
                self.clover_img = self.clover_jump[int(self.clover_frame)]
            elif moving_left or moving_right:
                self.clover_frame += 0.1
                if moving_left:
                    if self.clover_frame >= len(self.clover_backwalk):
                        self.clover_frame = 0
                    self.clover_img = self.clover_backwalk[int(self.clover_frame)]
                else:
                    if self.clover_frame >= len(self.clover_walk):
                        self.clover_frame = 0
                    self.clover_img = self.clover_walk[int(self.clover_frame)]
            else:
                self.clover_img = self.clover_idle

                self.time_left -= dt
                if self.time_left < 0:
                    self.time_left = 0

            # Check if girl is close to ogre for dialogue
            distance_to_ogre = abs(self.girl_world_x - self.npc_x)
            if distance_to_ogre < 150:  # Increased proximity range
                if not self.npc_triggered:
                    self.npc_triggered = True
                self.show_npc_prompt = not self.in_dialogue
            else:
                self.show_npc_prompt = False

    def render(self):
        self.draw_background()

        girl_screen_x = self.girl_world_x - self.camera_x
        clover_screen_x = self.clover_x - self.camera_x
        npc_screen_x = self.npc_x - self.camera_x
        npc_y = HEIGHT - self.girl_idle.get_height()

        if self.clover_visible:
            screen.blit(self.clover_img, (clover_screen_x, self.clover_y))
        screen.blit(self.girl_img, (girl_screen_x, self.girl_y))
        # Draw ogre instead of rectangle
        screen.blit(self.ogre_idle, (npc_screen_x, npc_y))

        if self.show_npc_prompt and self.state == "play":
            # Make the prompt more visible with background
            if not hasattr(self, 'ogre_clicked'):
                self.ogre_clicked = False
            
            if not self.ogre_clicked:
                prompt_text = "Click"
            else:
                prompt_text = "Play"
            prompt = font_medium.render(prompt_text, True, WHITE)
            prompt_rect = prompt.get_rect(center=(npc_screen_x + 40, npc_y - 30))
            
            # Draw background for better visibility
            bg_rect = pygame.Rect(prompt_rect.x - 10, prompt_rect.y - 5, prompt_rect.width + 20, prompt_rect.height + 10)
            pygame.draw.rect(screen, BLACK, bg_rect)
            pygame.draw.rect(screen, WHITE, bg_rect, 2)
            
            screen.blit(prompt, prompt_rect)

        if self.state == "play":
            minutes = int(self.time_left // 60)
            seconds = int(self.time_left % 60)
            timer_surface = font_small.render(f"Time Left: {minutes:02}:{seconds:02}", True, WHITE)
            screen.blit(timer_surface, (10, 10))
            if not self.in_dialogue:
                info = font_small.render("V: Challenge  B: Battle  O: Obstacle Course", True, WHITE)
                screen.blit(info, (10, 40))

        if self.state == "self_dialogue" or self.state == "clover_dialogue_girl":
            text_surface = font_small.render(self.dialogue_text, True, WHITE)
            screen.blit(text_surface, (50, HEIGHT - 80))
            if (self.state == "self_dialogue" and self.intro_finished) or (
                self.state == "clover_dialogue_girl" and self.girl_line_finished
            ):
                prompt = font_small.render("[Press Enter]", True, GREEN)
                screen.blit(prompt, (WIDTH - 180, HEIGHT - 40))

        elif self.state == "clover_dialogue_clover":
            # Remove Clover portrait and "..." text - just show empty dialogue box
            dialog_rect = pygame.Rect(0, self.dialogue_box_y, WIDTH, self.dialogue_box_height)
            s = pygame.Surface((dialog_rect.width, dialog_rect.height), pygame.SRCALPHA)
            s.fill((0, 0, 0, 190))
            screen.blit(s, (dialog_rect.x, dialog_rect.y))
            prompt2 = font_small.render("[Press Enter]", True, GREEN)
            screen.blit(prompt2, (WIDTH - 180, HEIGHT - 40))

        elif self.state == "play" and self.in_dialogue:
            dialog_rect = pygame.Rect(0, self.dialogue_box_y, WIDTH, self.dialogue_box_height)
            s = pygame.Surface((dialog_rect.width, dialog_rect.height), pygame.SRCALPHA)
            s.fill((0, 0, 0, 190))
            screen.blit(s, (dialog_rect.x, dialog_rect.y))

            if self.dialogue_state == "npc_speak":
                portrait_x = 20
                portrait_y = self.dialogue_box_y - self.npc_portrait.get_height() + 40
                screen.blit(self.npc_portrait, (portrait_x, portrait_y))

                text_x = portrait_x + self.npc_portrait.get_width() + 20
                text_y = self.dialogue_box_y + 30
                self.render_wrapped_text(self.dialogue_text, text_x, text_y, WIDTH - text_x - 20, font_medium, WHITE)

                if self.finished_current:
                    prompt = font_small.render("Press Enter to continue...", True, (200, 200, 200))
                    screen.blit(prompt, (text_x, self.dialogue_box_y + self.dialogue_box_height - 40))

            elif self.dialogue_state == "player_choices":
                portrait_x = 20
                portrait_y = self.dialogue_box_y - self.girl_portrait.get_height() + 40
                screen.blit(self.girl_portrait, (portrait_x, portrait_y))

                text_x = portrait_x + self.girl_portrait.get_width() + 20
                text_y = self.dialogue_box_y + 30

                for i, (choice_text, _, _) in enumerate(self.choices):
                    color = GREEN if i == self.choice_index else WHITE
                    prefix = "→ " if i == self.choice_index else "  "
                    rendered = font_medium.render(prefix + choice_text, True, color)
                    screen.blit(rendered, (text_x, text_y + i * 30))

                instructions = font_small.render("Use ↑↓ to choose, Enter to select", True, (150, 150, 150))
                screen.blit(instructions, (text_x, self.dialogue_box_y + self.dialogue_box_height - 40))

            elif self.dialogue_state == "player_speak":
                portrait_x = 20
                portrait_y = self.dialogue_box_y - self.girl_portrait.get_height() + 40
                screen.blit(self.girl_portrait, (portrait_x, portrait_y))

                text_x = portrait_x + self.girl_portrait.get_width() + 20
                text_y = self.dialogue_box_y + 30
                self.render_wrapped_text(self.dialogue_text, text_x, text_y, WIDTH - text_x - 20, font_medium, WHITE)

                if self.finished_current:
                    prompt = font_small.render("Press Enter to continue...", True, (200, 200, 200))
                    screen.blit(prompt, (text_x, self.dialogue_box_y + self.dialogue_box_height - 40))

    def render_wrapped_text(self, text, x, y, max_width, font, color):
        words = text.split(' ')
        line = ''
        line_height = font.get_height()
        offset_y = 0
        for word in words:
            test_line = line + word + ' '
            if font.size(test_line)[0] > max_width:
                rendered_line = font.render(line, True, color)
                screen.blit(rendered_line, (x, y + offset_y))
                line = word + ' '
                offset_y += line_height
            else:
                line = test_line
        if line:
            rendered_line = font.render(line, True, color)
            screen.blit(rendered_line, (x, y + offset_y))

# ------------------
# First Challenge Scene
# ------------------

def clamp(value, minimum, maximum):
    return max(min(value, maximum), minimum)

class Player:
    def __init__(self, pos):
        self.rect = pygame.Rect(0, 0, 40, 60)
        self.rect.center = pos
        self.speed = 250
        self.history = []
        self.grabbed_vine = None
    def update(self, dt, keys):
        if self.grabbed_vine:
            self.history.append((pygame.time.get_ticks(), self.rect.center))
            return
        dx = dy = 0
        if keys[pygame.K_LEFT]:
            dx -= self.speed * dt
        if keys[pygame.K_RIGHT]:
            dx += self.speed * dt
        if keys[pygame.K_UP]:
            dy -= self.speed * dt
        if keys[pygame.K_DOWN]:
            dy += self.speed * dt
        self.rect.x += dx
        self.rect.y += dy
        self.rect.x = clamp(self.rect.x, 0, WIDTH - self.rect.width)
        self.rect.y = clamp(self.rect.y, 0, HEIGHT - self.rect.height)
        self.history.append((pygame.time.get_ticks(), self.rect.center))
        while self.history and pygame.time.get_ticks() - self.history[0][0] > 10000:
            self.history.pop(0)

class Clover:
    def __init__(self, player, pos):
        self.player = player
        self.rect = pygame.Rect(0, 0, 40, 60)
        self.rect.center = pos
    def update(self):
        hist = self.player.history
        now = pygame.time.get_ticks()
        if hist and now - hist[0][0] >= 3000:
            _, pos = hist.pop(0)
            self.rect.center = pos

class Vine:
    def __init__(self, pivot, length):
        self.pivot = pygame.Vector2(pivot)
        self.length = length
        self.angle = 0.5
        self.ang_vel = 0.0
        self.bob = pygame.Vector2()
    def update(self, dt):
        g = 9.81 * 2
        self.ang_vel += -(g / self.length) * math.sin(self.angle) * dt
        self.angle += self.ang_vel * dt
        self.bob = self.pivot + pygame.Vector2(math.sin(self.angle), math.cos(self.angle)) * self.length
    def draw(self, surf):
        pygame.draw.line(surf, BLUE, self.pivot, self.bob, 4)
        pygame.draw.circle(surf, GREEN, (int(self.bob.x), int(self.bob.y)), 10)
    def bob_rect(self):
        return pygame.Rect(self.bob.x - 10, self.bob.y - 10, 20, 20)

class FirstChallengeScene(SceneBase):
    def __init__(self):
        super().__init__()
        self.player = Player((100, HEIGHT - 100))
        self.clover = Clover(self.player, (160, HEIGHT - 100))
        self.flowers = [pygame.Rect(200, 200, 30, 30), pygame.Rect(400, 300, 30, 30), pygame.Rect(600, 150, 30, 30)]
        self.collected = 0
        self.vines = [Vine((300, 50), 150), Vine((500, 50), 150)]
        self.start_time = pygame.time.get_ticks()
        self.time_limit = 30000

    def process_input(self, events):
        for e in events:
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_SPACE and self.player.grabbed_vine:
                    self.player.grabbed_vine = None
                if e.key == pygame.K_ESCAPE:
                    self.switch_to_scene(GameplayScene())

    def update(self):
        dt = clock.get_time() / 1000
        keys = pygame.key.get_pressed()
        if self.player.grabbed_vine is None:
            self.player.update(dt, keys)
        else:
            vine = self.player.grabbed_vine
            vine.update(dt)
            self.player.rect.center = (int(vine.bob.x), int(vine.bob.y))
            self.player.history.append((pygame.time.get_ticks(), self.player.rect.center))
        for vine in self.vines:
            if vine is not self.player.grabbed_vine:
                vine.update(dt)
            if self.player.grabbed_vine is None and vine.bob_rect().colliderect(self.player.rect):
                self.player.grabbed_vine = vine
        self.clover.update()
        for f in self.flowers[:]:
            if self.player.rect.colliderect(f):
                self.flowers.remove(f)
                self.collected += 1
        if self.collected >= 3 or pygame.time.get_ticks() - self.start_time > self.time_limit:
            self.switch_to_scene(GameplayScene())

    def render(self):
        screen.fill((150, 150, 255))
        for vine in self.vines:
            vine.draw(screen)
        for f in self.flowers:
            pygame.draw.rect(screen, RED, f)
        pygame.draw.rect(screen, RED, self.player.rect)
        pygame.draw.rect(screen, GREEN, self.clover.rect)
        font = pygame.font.Font(None, 24)
        screen.blit(font.render(f"Flowers: {self.collected}/3", True, BLACK), (20, 20))
        remaining = max(0, (self.time_limit - (pygame.time.get_ticks() - self.start_time)) // 1000)
        screen.blit(font.render(f"Time: {remaining}s", True, BLACK), (20, 50))

# ------------------
# Obstacle Course Scene (dinosaur game style)
# ------------------
class Obstacle:
    def __init__(self, obstacle_type, x, y, width, height):
        self.type = obstacle_type  # 'top' or 'bottom'
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
    
    def update(self, speed):
        self.x -= speed
        self.rect.x = self.x
    
    def draw(self, screen, image):
        screen.blit(image, (self.x, self.y))

class ObstacleCourseScene(SceneBase):
    def __init__(self):
        super().__init__()
        
        # Load obstacle images (smaller, more manageable sizes)
        try:
            self.big_log = pygame.image.load("assets/big_log.png").convert_alpha()
            self.big_log = pygame.transform.scale(self.big_log, (100, 60))
            self.small_log = pygame.image.load("assets/small log.png").convert_alpha()
            self.small_log = pygame.transform.scale(self.small_log, (80, 45))
            self.wide_arc = pygame.image.load("assets/wide_arc.png").convert_alpha()
            self.wide_arc = pygame.transform.scale(self.wide_arc, (90, 60))
            self.big_arc = pygame.image.load("assets/big_arc.png").convert_alpha()
            self.big_arc = pygame.transform.scale(self.big_arc, (80, 55))
            self.long_vine = pygame.image.load("assets/long_vine.png").convert_alpha()
            self.long_vine = pygame.transform.scale(self.long_vine, (60, 350))
            self.hanging_vine = pygame.image.load("assets/hanging_vine.png").convert_alpha()
            self.hanging_vine = pygame.transform.scale(self.hanging_vine, (50, 320))
        except Exception as e:
            print(f"Error loading obstacle images: {e}")
            # Create placeholder surfaces
            self.big_log = pygame.Surface((100, 60))
            self.big_log.fill((139, 69, 19))
            self.small_log = pygame.Surface((80, 45))
            self.small_log.fill((139, 69, 19))
            self.wide_arc = pygame.Surface((90, 60))
            self.wide_arc.fill((0, 100, 0))
            self.big_arc = pygame.Surface((80, 55))
            self.big_arc.fill((0, 100, 0))
            self.long_vine = pygame.Surface((60, 350))
            self.long_vine.fill((34, 139, 34))
            self.hanging_vine = pygame.Surface((50, 320))
            self.hanging_vine.fill((34, 139, 34))
        
        # Load girl animations (including walk sequence)
        try:
            self.girl_idle = pygame.image.load("assets/girl_idle.png").convert_alpha()
            self.girl_idle = pygame.transform.scale(self.girl_idle, (int(HEIGHT * 0.25), int(HEIGHT * 0.25)))
            self.girl_jump = pygame.image.load("assets/girl_jump1.png").convert_alpha()
            self.girl_jump = pygame.transform.scale(self.girl_jump, (int(HEIGHT * 0.25), int(HEIGHT * 0.25)))
            self.girl_duck = pygame.image.load("assets/girl_jump1.png").convert_alpha()
            self.girl_duck = pygame.transform.scale(self.girl_duck, (int(HEIGHT * 0.2), int(HEIGHT * 0.2)))
            
            # Load walking animation frames
            self.girl_walk = []
            for filename in sorted(glob.glob("assets/girl_walk*.png"), key=lambda x: int(''.join(filter(str.isdigit, os.path.basename(x))) or 0)):
                img = pygame.image.load(filename).convert_alpha()
                img = pygame.transform.scale(img, (int(HEIGHT * 0.25), int(HEIGHT * 0.25)))
                self.girl_walk.append(img)
            if not self.girl_walk:
                self.girl_walk = [self.girl_idle]
            self.walk_frame = 0
        except:
            self.girl_idle = pygame.Surface((50, 100))
            self.girl_idle.fill((255, 0, 0))
            self.girl_jump = self.girl_idle
            self.girl_duck = pygame.Surface((40, 80))
            self.girl_duck.fill((255, 0, 0))
            self.girl_walk = [self.girl_idle]
            self.walk_frame = 0
        
        # Game variables
        self.girl_x = 100
        self.girl_y = HEIGHT - 120  # Same height as in main gameplay
        self.girl_velocity_y = 0
        self.girl_velocity_x = 0  # For forward movement during double jump
        self.girl_state = "idle"  # idle, jumping, ducking
        self.on_ground = True
        self.jump_count = 0
        self.max_jumps = 2
        
        # Obstacle system
        self.obstacles = []
        self.obstacle_spawn_timer = 0
        self.obstacle_spawn_delay = 120  # frames between obstacles
        self.base_speed = 3
        self.current_speed = self.base_speed
        self.speed_increase_timer = 0
        self.speed_increase_delay = 600  # increase speed every 10 seconds
        
        # Game state
        self.score = 0
        self.game_over = False
        self.fade_timer = 0
        self.fade_duration = 60  # 1 second fade
        
        # Load parallax forest backgrounds
        try:
            self.bg_layer1 = pygame.transform.scale(
                pygame.image.load("assets/bg_layer1.png").convert(), (WIDTH, HEIGHT)
            )
            self.bg_layer2 = pygame.transform.scale(
                pygame.image.load("assets/bg_layer2.png").convert_alpha(), (WIDTH, HEIGHT)
            )
            self.bg_layer3 = pygame.transform.scale(
                pygame.image.load("assets/bg_layer3.png").convert_alpha(), (WIDTH, HEIGHT)
            )
            self.bg_layer4 = pygame.transform.scale(
                pygame.image.load("assets/bg_layer4.png").convert_alpha(), (WIDTH, HEIGHT)
            )
        except Exception as e:
            print(f"Error loading backgrounds: {e}")
            self.bg_layer1 = pygame.Surface((WIDTH, HEIGHT))
            self.bg_layer1.fill((0, 100, 0))
            self.bg_layer2 = self.bg_layer1.copy()
            self.bg_layer3 = self.bg_layer1.copy()
            self.bg_layer4 = self.bg_layer1.copy()
        
        # Background scroll offset
        self.bg_offset = 0
        
        # Clover and welcome message
        self.welcome_message_shown = False
        self.clover_visible = False
        self.clover_x = 150
        self.clover_y = HEIGHT - 120
        self.clover_frame = 0
        
        # Load Clover animations
        try:
            self.clover_idle = pygame.image.load("assets/clover_idle.png").convert_alpha()
            self.clover_idle = pygame.transform.scale(self.clover_idle, (int(HEIGHT * 0.25), int(HEIGHT * 0.25)))
            self.clover_walk = []
            for filename in sorted(glob.glob("assets/clover_walk*.png"), key=lambda x: int(''.join(filter(str.isdigit, os.path.basename(x))) or 0)):
                img = pygame.image.load(filename).convert_alpha()
                img = pygame.transform.scale(img, (int(HEIGHT * 0.25), int(HEIGHT * 0.25)))
                self.clover_walk.append(img)
            if not self.clover_walk:
                self.clover_walk = [self.clover_idle]
        except:
            self.clover_idle = pygame.Surface((50, 100))
            self.clover_idle.fill((0, 255, 0))
            self.clover_walk = [self.clover_idle]
    
    def spawn_obstacle(self):
        import random
        
        # Randomly choose obstacle type
        obstacle_types = [
            ("bottom", self.big_log, 100, 60),
            ("bottom", self.small_log, 80, 45),
            ("bottom", self.wide_arc, 90, 60),
            ("bottom", self.big_arc, 80, 55),
            ("top", self.long_vine, 60, 350),
            ("top", self.hanging_vine, 50, 320)
        ]
        
        obstacle_type, image, width, height = random.choice(obstacle_types)
        
        if obstacle_type == "bottom":
            # Bottom obstacles (logs, arcs) - positioned at the very bottom
            y = HEIGHT - height  # Right at the bottom of screen
        else:
            # Top obstacles (vines) - hanging lower so she has to duck
            y = 50  # Start lower so vines hang down more
        
        x = WIDTH + 50  # Start off screen
        
        obstacle = Obstacle(obstacle_type, x, y, width, height)
        obstacle.image = image
        self.obstacles.append(obstacle)
    
    def process_input(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.on_ground:
                        self.girl_velocity_y = -15
                        self.on_ground = False
                        self.jump_count = 1
                        self.girl_state = "jumping"
                    elif self.jump_count < self.max_jumps:
                        self.girl_velocity_y = -12
                        self.girl_velocity_x = 3  # Forward movement during double jump
                        self.jump_count += 1
                
                elif event.key == pygame.K_DOWN:
                    if self.on_ground:
                        self.girl_state = "ducking"
                
                elif event.key == pygame.K_ESCAPE:
                    self.switch_to_scene(GameplayScene())
    
    def update(self):
        if self.game_over:
            return
        
        # Show welcome message and Clover
        if not self.welcome_message_shown and self.score >= 50:  # Show after a few obstacles
            self.welcome_message_shown = True
            self.clover_visible = True
        
        # Update Clover animation
        if self.clover_visible:
            self.clover_frame += 0.1
            if self.clover_frame >= len(self.clover_walk):
                self.clover_frame = 0
        
        # Handle ducking
        keys = pygame.key.get_pressed()
        if not keys[pygame.K_DOWN]:
            self.girl_state = "idle"
        
        # Update walking animation
        if self.girl_state == "idle":
            self.walk_frame += 0.2
            if self.walk_frame >= len(self.girl_walk):
                self.walk_frame = 0
        
        # Update girl physics
        if self.girl_state != "ducking":
            self.girl_velocity_y += 0.8  # Gravity
            self.girl_y += self.girl_velocity_y
            
            # Apply forward movement from double jump
            if self.girl_velocity_x > 0:
                self.girl_x += self.girl_velocity_x
                self.girl_velocity_x = max(0, self.girl_velocity_x - 0.1)  # Gradually slow down
            
            # Ground collision
            if self.girl_y >= HEIGHT - 120:
                self.girl_y = HEIGHT - 120
                self.girl_velocity_y = 0
                self.girl_velocity_x = 0  # Reset forward movement
                self.on_ground = True
                self.jump_count = 0
                if self.girl_state == "jumping":
                    self.girl_state = "idle"
        
        # Update obstacles
        self.obstacle_spawn_timer += 1
        if self.obstacle_spawn_timer >= self.obstacle_spawn_delay:
            self.spawn_obstacle()
            self.obstacle_spawn_timer = 0
        
        # Update speed and background scroll
        self.speed_increase_timer += 1
        if self.speed_increase_timer >= self.speed_increase_delay:
            self.current_speed += 0.5
            self.obstacle_spawn_delay = max(60, self.obstacle_spawn_delay - 5)
            self.speed_increase_timer = 0
        
        # Update background scroll
        self.bg_offset += self.current_speed * 0.5
        if self.bg_offset >= WIDTH:
            self.bg_offset = 0
        
        # Update obstacle positions
        for obstacle in self.obstacles[:]:
            obstacle.update(self.current_speed)
            
            # Remove obstacles that are off screen
            if obstacle.x + obstacle.width < 0:
                self.obstacles.remove(obstacle)
                self.score += 10
            else:
                # Check collision
                girl_rect = pygame.Rect(self.girl_x, self.girl_y, 50, 100)
                if self.girl_state == "ducking":
                    girl_rect.height = 80
                
                if girl_rect.colliderect(obstacle.rect):
                    self.game_over = True
    
    def render(self):
        # Draw parallax backgrounds
        def blit_wrap(surface, img, offset_x):
            w = img.get_width()
            x = -offset_x % w
            surface.blit(img, (x, 0))
            if x > 0:
                surface.blit(img, (x - w, 0))
        
        screen.blit(self.bg_layer1, (0, 0))
        blit_wrap(screen, self.bg_layer2, self.bg_offset * 0.5)
        blit_wrap(screen, self.bg_layer3, self.bg_offset * 0.75)
        blit_wrap(screen, self.bg_layer4, self.bg_offset * 1)
        
        # Draw obstacles
        for obstacle in self.obstacles:
            obstacle.draw(screen, obstacle.image)
        
        # Draw girl
        if self.girl_state == "ducking":
            screen.blit(self.girl_duck, (self.girl_x, self.girl_y + 20))
        elif self.girl_state == "jumping":
            screen.blit(self.girl_jump, (self.girl_x, self.girl_y))
        else:
            # Use walking animation instead of idle
            screen.blit(self.girl_walk[int(self.walk_frame)], (self.girl_x, self.girl_y))
        
        # Draw Clover
        if self.clover_visible:
            screen.blit(self.clover_walk[int(self.clover_frame)], (self.clover_x, self.clover_y))
        
        # Draw welcome message
        if self.welcome_message_shown and self.score < 100:  # Show for a short time
            # Draw banner background
            banner_rect = pygame.Rect(50, HEIGHT - 150, WIDTH - 100, 80)
            pygame.draw.rect(screen, BLACK, banner_rect)
            pygame.draw.rect(screen, WHITE, banner_rect, 3)
            
            # Draw welcome text
            welcome_text = font_medium.render("Welcome Maya! You are trapped in a world of challenges and secrets.", True, WHITE)
            welcome_text2 = font_medium.render("You must complete each trial if you want to escape.", True, WHITE)
            welcome_text3 = font_medium.render("Every choice matters and only the cleverest will find their way out.", True, WHITE)
            
            screen.blit(welcome_text, (WIDTH//2 - welcome_text.get_width()//2, HEIGHT - 140))
            screen.blit(welcome_text2, (WIDTH//2 - welcome_text2.get_width()//2, HEIGHT - 120))
            screen.blit(welcome_text3, (WIDTH//2 - welcome_text3.get_width()//2, HEIGHT - 100))
        
        # Draw UI
        score_text = font_small.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        speed_text = font_small.render(f"Speed: {self.current_speed:.1f}", True, WHITE)
        screen.blit(speed_text, (10, 40))
        
        # Instructions
        if self.score < 100:  # Show instructions for first few obstacles
            instructions = font_small.render("SPACE: Jump (double jump available) | DOWN: Duck", True, WHITE)
            screen.blit(instructions, (10, HEIGHT - 30))
        
        # Game over screen
        if self.game_over:
            # Semi-transparent overlay
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = font_large.render("GAME OVER", True, WHITE)
            final_score_text = font_medium.render(f"Final Score: {self.score}", True, WHITE)
            restart_text = font_small.render("Press ESC to return to main game", True, WHITE)
            
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 60))
            screen.blit(final_score_text, (WIDTH//2 - final_score_text.get_width()//2, HEIGHT//2))
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 60))

# ------------------
# River Challenge Scene
# ------------------
class RiverChallengeScene(SceneBase):
    def __init__(self):
        super().__init__()
        
        # Load cutscene background for looping
        try:
            self.cutscene_bg = pygame.image.load("assets/cutscene_bg.png").convert()
            self.cutscene_bg = pygame.transform.scale(self.cutscene_bg, (WIDTH, HEIGHT))
        except:
            self.cutscene_bg = pygame.Surface((WIDTH, HEIGHT))
            self.cutscene_bg.fill((100, 150, 100))
        
        # Load girl animations
        try:
            self.girl_idle = pygame.image.load("assets/girl_idle.png").convert_alpha()
            self.girl_idle = pygame.transform.scale(self.girl_idle, (int(HEIGHT * 0.25), int(HEIGHT * 0.25)))
            self.girl_walk = []
            for filename in sorted(glob.glob("assets/girl_walk*.png"), key=lambda x: int(''.join(filter(str.isdigit, os.path.basename(x))) or 0)):
                img = pygame.image.load(filename).convert_alpha()
                img = pygame.transform.scale(img, (int(HEIGHT * 0.25), int(HEIGHT * 0.25)))
                self.girl_walk.append(img)
            if not self.girl_walk:
                self.girl_walk = [self.girl_idle]
            self.walk_frame = 0
        except:
            self.girl_idle = pygame.Surface((50, 100))
            self.girl_idle.fill((255, 0, 0))
            self.girl_walk = [self.girl_idle]
            self.walk_frame = 0
        
        # Load big log for river obstacles
        try:
            self.big_log = pygame.image.load("assets/big_log.png").convert_alpha()
            self.big_log = pygame.transform.scale(self.big_log, (100, 60))
        except:
            self.big_log = pygame.Surface((100, 60))
            self.big_log.fill((139, 69, 19))
        
        # Game state
        self.state = "walking"  # walking, crossing, success, failure
        self.maya_x = 100
        self.maya_y = HEIGHT - 120
        self.bg_offset = 0
        self.bg_scroll_speed = 2
        
        # River crossing variables
        self.river_start_x = WIDTH + 200  # River starts off screen
        self.river_y = HEIGHT - 80
        self.logs = []
        self.current_log = 0
        self.log_spacing = 120
        self.crossing_speed = 3
        
        # Life system
        self.lives = 3
        self.show_lives = True
        
        # Dialogue
        self.show_dialogue = False
        self.dialogue_text = ""
        self.dialogue_timer = 0
        
        # Create 10 logs across the river
        for i in range(10):
            log_x = self.river_start_x + (i * self.log_spacing)
            log_y = self.river_y + (20 if i % 2 == 0 else -20)  # Alternate heights
            self.logs.append(pygame.Rect(log_x, log_y, 100, 60))
    
    def process_input(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.switch_to_scene(GameplayScene())
    
    def update(self):
        if self.state == "walking":
            # Maya walks automatically with looping background
            self.maya_x += 2
            self.bg_offset += self.bg_scroll_speed
            if self.bg_offset >= WIDTH:
                self.bg_offset = 0
            
            # Update walking animation
            self.walk_frame += 0.1
            if self.walk_frame >= len(self.girl_walk):
                self.walk_frame = 0
            
            # Check if Maya reached the river
            if self.maya_x >= self.river_start_x - 100:
                self.state = "crossing"
                self.maya_x = self.river_start_x - 50
        
        elif self.state == "crossing":
            # Maya crosses the river by jumping on logs
            if self.current_log < len(self.logs):
                target_log = self.logs[self.current_log]
                target_x = target_log.x + 50  # Center of log
                target_y = target_log.y - 60  # Above log
                
                # Move Maya towards the log
                if self.maya_x < target_x:
                    self.maya_x += self.crossing_speed
                elif self.maya_x > target_x:
                    self.maya_x -= self.crossing_speed
                
                if self.maya_y > target_y:
                    self.maya_y -= self.crossing_speed
                elif self.maya_y < target_y:
                    self.maya_y += self.crossing_speed
                
                # Check if Maya reached the log
                if abs(self.maya_x - target_x) < 10 and abs(self.maya_y - target_y) < 10:
                    self.current_log += 1
                
                # Check if Maya fell in the river
                if self.maya_y > self.river_y + 20:
                    self.state = "failure"
                    self.lives -= 1
                    self.show_dialogue = True
                    self.dialogue_text = "Oof! Unfortunately Maya you have failed you will now have to start again"
                    self.dialogue_timer = 0
            
            # Check if Maya completed the crossing
            if self.current_log >= len(self.logs):
                self.state = "success"
                self.show_dialogue = True
                self.dialogue_text = "Congratulations Maya you have completed the challenge!"
                self.dialogue_timer = 0
        
        elif self.state == "success":
            self.dialogue_timer += 1
            if self.dialogue_timer > 180:  # 3 seconds
                self.switch_to_scene(GameplayScene())
        
        elif self.state == "failure":
            self.dialogue_timer += 1
            if self.dialogue_timer > 180:  # 3 seconds
                if self.lives > 0:
                    # Restart the challenge
                    self.__init__()
                else:
                    # Game over, return to main gameplay
                    self.switch_to_scene(GameplayScene())
    
    def render(self):
        # Draw looping cutscene background
        def blit_wrap(surface, img, offset_x):
            w = img.get_width()
            x = -offset_x % w
            surface.blit(img, (x, 0))
            if x > 0:
                surface.blit(img, (x - w, 0))
        
        blit_wrap(screen, self.cutscene_bg, self.bg_offset)
        
        # Draw river
        river_rect = pygame.Rect(self.river_start_x, self.river_y, WIDTH * 2, 100)
        pygame.draw.rect(screen, (0, 100, 200), river_rect)
        
        # Draw logs
        for log in self.logs:
            screen.blit(self.big_log, (log.x, log.y))
        
        # Draw Maya
        screen.blit(self.girl_walk[int(self.walk_frame)], (self.maya_x, self.maya_y))
        
        # Draw lives
        if self.show_lives:
            for i in range(self.lives):
                heart_x = 20 + (i * 30)
                heart_y = 20
                pygame.draw.circle(screen, (255, 0, 0), (heart_x, heart_y), 10)
                pygame.draw.circle(screen, (255, 0, 0), (heart_x + 8, heart_y), 10)
                pygame.draw.circle(screen, (255, 0, 0), (heart_x + 16, heart_y), 10)
        
        # Draw dialogue
        if self.show_dialogue:
            # Draw dialogue box
            pygame.draw.rect(screen, BLACK, (50, HEIGHT - 100, WIDTH - 100, 80))
            pygame.draw.rect(screen, WHITE, (50, HEIGHT - 100, WIDTH - 100, 80), 3)
            
            # Draw dialogue text
            text_surface = font_medium.render(self.dialogue_text, True, WHITE)
            screen.blit(text_surface, (WIDTH//2 - text_surface.get_width()//2, HEIGHT - 80))

# ------------------
# First Hostile NPC Scene
# ------------------
class Character:
    def __init__(self, image, pos, hp=10):
        self.image = image
        self.rect = self.image.get_rect(topleft=pos)
        self.max_hp = hp
        self.hp = hp
        self.attack_rect = pygame.Rect(0, 0, 0, 0)
        self._attack_time = 0
    @property
    def hitbox(self):
        return self.rect
    def punch(self, facing=1, duration=200):
        width = 20
        height = self.rect.height // 2
        x = self.rect.right if facing >= 0 else self.rect.left - width
        y = self.rect.centery - height // 2
        self.attack_rect = pygame.Rect(x, y, width, height)
        self._attack_time = duration
    def update(self, dt):
        if self._attack_time > 0:
            self._attack_time -= dt
            if self._attack_time <= 0:
                self.attack_rect = pygame.Rect(0, 0, 0, 0)
    def draw(self, screen):
        screen.blit(self.image, self.rect)
        bar_width = self.rect.width
        fill = int(bar_width * (self.hp / self.max_hp))
        outline = pygame.Rect(self.rect.left, self.rect.top - 8, bar_width, 5)
        fill_rect = pygame.Rect(self.rect.left, self.rect.top - 8, fill, 5)
        pygame.draw.rect(screen, (255, 0, 0), fill_rect)
        pygame.draw.rect(screen, (255, 255, 255), outline, 1)
        if self._attack_time > 0:
            pygame.draw.rect(screen, (255, 255, 0), self.attack_rect, 1)

class Girl(Character):
    pass

class Ogre(Character):
    pass

class FirstHostileNPCScene(SceneBase):
    def __init__(self):
        super().__init__()
        girl_img = pygame.Surface((50, 100))
        girl_img.fill((255, 0, 0))
        ogre_img = pygame.Surface((60, 120))
        ogre_img.fill((0, 0, 255))
        self.girl = Girl(girl_img, (100, HEIGHT - 150))
        self.ogre = Ogre(ogre_img, (WIDTH - 160, HEIGHT - 170))
        self.score = 0
        self.finished = False
        self.spawn_smaller = True
        self._next_ogre_hp = max(1, self.ogre.max_hp // 2)
    def process_input(self, events):
        for e in events:
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_SPACE:
                    self.girl.punch(facing=1)
                if e.key == pygame.K_ESCAPE:
                    self.switch_to_scene(GameplayScene())
    def update(self):
        if self.finished:
            self.switch_to_scene(GameplayScene())
            return
        dt = clock.get_time() / 1000
        self.girl.update(dt)
        self.ogre.update(dt)
        if pygame.time.get_ticks() % 1000 < dt:
            self.ogre.punch(facing=-1)
        if self.girl.attack_rect.colliderect(self.ogre.hitbox):
            self.ogre.hp -= 1
            self.score += 10
            self.girl.attack_rect = pygame.Rect(0, 0, 0, 0)
        if self.ogre.attack_rect.colliderect(self.girl.hitbox):
            self.girl.hp -= 1
            self.ogre.attack_rect = pygame.Rect(0, 0, 0, 0)
        if self.ogre.hp <= 0:
            if self.spawn_smaller and self._next_ogre_hp < self.ogre.max_hp:
                self.ogre = Ogre(self.ogre.image, self.ogre.rect.topleft, self._next_ogre_hp)
                self._next_ogre_hp = max(1, self._next_ogre_hp // 2)
            else:
                self.finished = True
        if self.girl.hp <= 0:
            self.finished = True
    def render(self):
        screen.fill(BLACK)
        self.girl.draw(screen)
        self.ogre.draw(screen)
        font = pygame.font.Font(None, 32)
        screen.blit(font.render(f"Score: {self.score}", True, WHITE), (10, 10))

# ------------------
# Game runner
# ------------------
def run_game(start_scene):
    active_scene = start_scene

    while True:
        events = pygame.event.get()
        active_scene.process_input(events)
        active_scene.update()
        active_scene.render()

        active_scene = active_scene.next_scene

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    run_game(MenuScene())
