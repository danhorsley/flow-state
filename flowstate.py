import pygame
import random
import numpy as np  # Optional for later non-comm gen

# Constants
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
SQUARE_SIZE = 120
GRID_OFFSET = (250, 150)  # Center 2x2 grid
NODE_TYPES = ["Fire", "Ice", "Lightning", "Heal", "Poison", "Shield"]  # More variety
COLORS = {
    "Fire": (255, 100, 100),
    "Ice": (100, 200, 255),
    "Lightning": (255, 255, 100),
    "Heal": (100, 255, 100),
    "Poison": (100, 255, 100),
    "Shield": (200, 200, 200)
}

# Non-commutative combos: keys are tuples of types in sequence order
COMBO_EFFECTS = {
    ("Fire",): {"name": "Ember", "damage": 8},
    ("Ice",): {"name": "Frostbite", "damage": 7},
    ("Fire", "Ice"): {"name": "Steam Blast", "damage": 20, "effect": "Slow"},
    ("Ice", "Fire"): {"name": "Melt Burst", "damage": 18, "effect": "Burn"},
    ("Lightning", "Fire"): {"name": "Plasma", "damage": 25},
    ("Fire", "Lightning"): {"name": "Spark", "damage": 15, "extra": "Chain"},
    ("Heal", "Shield"): {"name": "Fortify", "heal": 15},
    ("Poison", "Ice"): {"name": "Toxic Freeze", "damage": 22, "effect": "Poison"},
    # Add more as needed; order matters!
    # Fallback for unmatched
}

class Square:
    def __init__(self, x, y, type_):
        self.rect = pygame.Rect(x, y, SQUARE_SIZE, SQUARE_SIZE)
        self.type = type_
        self.color = COLORS.get(type_, (255, 255, 255))

def random_generate_nodes():
    """Simple random for now; later non-commutative"""
    return [random.choice(NODE_TYPES) for _ in range(4)]

def execute_combo(sequence_types):
    """Lookup effect by exact sequence tuple"""
    key = tuple(sequence_types)
    return COMBO_EFFECTS.get(key, {"name": "Basic Hit", "damage": 5})  # Fallback

# Init Pygame
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flow State Prototype")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 32)
small_font = pygame.font.SysFont(None, 24)

# Game state
squares = []
square_types = random_generate_nodes()
for i in range(2):
    for j in range(2):
        x = GRID_OFFSET[0] + j * (SQUARE_SIZE + 20)
        y = GRID_OFFSET[1] + i * (SQUARE_SIZE + 20)
        squares.append(Square(x, y, square_types[i*2 + j]))

sequence = []  # List of Square objects in order
player_hp = 100
enemy_hp = 80
enemy_name = "Goblin Brute"
enemy_attacks = [8, 12, 6, 15]  # Scripted cycle
attack_index = 0
game_state = "playing"  # playing, won, lost
message = ""

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:  # Regen nodes (for testing/managing)
                square_types = random_generate_nodes()
                for idx, typ in enumerate(square_types):
                    squares[idx].type = typ
                    squares[idx].color = COLORS.get(typ, (255,255,255))
                sequence = []
                message = "Nodes regenerated!"
            elif event.key == pygame.K_RETURN and sequence:  # Execute
                if game_state == "playing":
                    seq_types = [sq.type for sq in sequence]
                    effect = execute_combo(seq_types)
                    damage = effect.get("damage", 0)
                    heal = effect.get("heal", 0)
                    enemy_hp -= damage
                    player_hp += heal
                    message = f"{effect['name']}: {damage} dmg" + (f", +{heal} HP" if heal else "")
                    
                    if enemy_hp <= 0:
                        game_state = "won"
                        message = "Victory! Press R to regen for next battle."
                    else:
                        # Enemy attacks
                        enemy_dmg = enemy_attacks[attack_index % len(enemy_attacks)]
                        player_hp -= enemy_dmg
                        attack_index += 1
                        if player_hp <= 0:
                            game_state = "lost"
                            message = "Defeat! Press R to retry."
            elif event.key == pygame.K_c:  # Clear sequence
                sequence = []
                message = "Sequence cleared"
        elif event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()
            for sq in squares:
                if sq.rect.collidepoint(pos):
                    if sq in sequence:
                        # Truncate up to (including) this node
                        idx = sequence.index(sq)
                        sequence = sequence[:idx]
                        message = "Truncated sequence"
                    else:
                        # Append if <4
                        if len(sequence) < 4:
                            sequence.append(sq)
                            message = f"Added {sq.type}"
                        else:
                            message = "Max 4 in sequence!"

    # Draw
    screen.fill((20, 20, 40))
    
    # Draw grid squares
    for idx, sq in enumerate(squares):
        color = sq.color if sq not in sequence else (255, 255, 0)  # Highlight in seq
        pygame.draw.rect(screen, color, sq.rect)
        pygame.draw.rect(screen, (255, 255, 255), sq.rect, 3)
        text = small_font.render(sq.type, True, (0, 0, 0) if color != (255,255,0) else (0,0,0))
        screen.blit(text, (sq.rect.x + 10, sq.rect.y + 40))
        
        # Sequence number
        seq_idx = sequence.index(sq) if sq in sequence else -1
        if seq_idx >= 0:
            num_text = font.render(str(seq_idx + 1), True, (255, 0, 0))
            screen.blit(num_text, sq.rect.center)

    # Draw flow path lines
    if len(sequence) > 1:
        for i in range(len(sequence) - 1):
            start = sequence[i].rect.center
            end = sequence[i+1].rect.center
            pygame.draw.line(screen, (0, 255, 0), start, end, 5)
            # Simple arrowhead
            pygame.draw.circle(screen, (0, 255, 0), end, 8)

    # UI: HP bars
    pygame.draw.rect(screen, (255, 0, 0), (50, 50, player_hp * 2, 30))
    pygame.draw.rect(screen, (255, 255, 255), (50, 50, 200, 30), 3)
    p_text = small_font.render(f"Player HP: {max(0, player_hp)}", True, (255,255,255))
    screen.blit(p_text, (50, 85))
    
    pygame.draw.rect(screen, (255, 0, 0), (550, 50, enemy_hp * 1.25, 30))
    pygame.draw.rect(screen, (255, 255, 255), (550, 50, 100, 30), 3)
    e_text = small_font.render(f"{enemy_name}: {max(0, enemy_hp)}", True, (255,255,255))
    screen.blit(e_text, (550, 85))

    # Sequence display
    seq_text = small_font.render("Sequence: " + " -> ".join([sq.type for sq in sequence]) or "Click squares to build!", True, (255,255,255))
    screen.blit(seq_text, (50, 500))

    # Instructions
    instr = [
        "Click squares to build sequence (re-click to truncate)",
        "ENTER: Execute | R: Regen nodes | C: Clear",
        message
    ]
    for i, line in enumerate(instr):
        t = small_font.render(line, True, (200, 200, 255))
        screen.blit(t, (50, 530 + i * 25))

    if game_state != "playing":
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        state_text = font.render(game_state.upper(), True, (255, 255, 0))
        screen.blit(state_text, (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()