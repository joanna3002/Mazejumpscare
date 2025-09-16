import pygame
import sys
import time
import heapq

# Initialize pygame and mixer
pygame.init()
pygame.mixer.init()

# Screen setup
TILE_SIZE = 40
# Maze: blue first, red later
maze = [
    "WWWWWWWWWW",
    "WP      RW",
    "W WW WW  W",
    "W    B   W",
    "WWWWWWWWWW"
]
cols = len(maze[0])
rows = len(maze)
WIDTH, HEIGHT = cols * TILE_SIZE, rows * TILE_SIZE
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Maze Jumpscare - Forward Path")

# Colors
BLACK = (0, 0, 0)
WHITE = (50, 50, 50)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

# Load jumpscare image and sound
jumpscare_img = pygame.image.load("jumpscare.png")
jumpscare_img = pygame.transform.scale(jumpscare_img, (WIDTH, HEIGHT))
scary_sound = pygame.mixer.Sound("scary_sound.wav")
scary_sound.set_volume(0.7)

# Find start, blue, and red positions
for y in range(rows):
    for x in range(cols):
        if maze[y][x] == "P":
            start = (x, y)
        elif maze[y][x] == "B":
            blue_tile = (x, y)
        elif maze[y][x] == "R":
            red_tile = (x, y)

# Draw maze
def draw_maze(current_pos=None, path_so_far=[]):
    for y in range(rows):
        for x in range(cols):
            tile = maze[y][x]
            if tile == "W":
                color = BLACK
            elif tile == "R":
                color = RED
            elif tile == "B":
                color = BLUE
            else:
                color = WHITE
            pygame.draw.rect(screen, color, (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))

    for px, py in path_so_far:
        pygame.draw.rect(screen, YELLOW, (px * TILE_SIZE, py * TILE_SIZE, TILE_SIZE, TILE_SIZE))

    if current_pos:
        pygame.draw.rect(screen, GREEN, (current_pos[0] * TILE_SIZE, current_pos[1] * TILE_SIZE, TILE_SIZE, TILE_SIZE))

# A* Search
def heuristic(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

def astar(start, goal):
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}

    while open_set:
        _, current = heapq.heappop(open_set)

        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            return path[::-1]

        neighbors = [(current[0]+1, current[1]),
                     (current[0]-1, current[1]),
                     (current[0], current[1]+1),
                     (current[0], current[1]-1)]
        for nx, ny in neighbors:
            if 0 <= nx < cols and 0 <= ny < rows and maze[ny][nx] != "W":
                tentative_g = g_score[current] + 1
                if (nx, ny) not in g_score or tentative_g < g_score[(nx, ny)]:
                    g_score[(nx, ny)] = tentative_g
                    f = tentative_g + heuristic((nx, ny), goal)
                    heapq.heappush(open_set, (f, (nx, ny)))
                    came_from[(nx, ny)] = current
    return []

# Jumpscare
def trigger_jumpscare():
    scary_sound.play()
    for _ in range(3):
        screen.blit(jumpscare_img, (0,0))
        pygame.display.flip()
        time.sleep(0.2)
        screen.fill(BLACK)
        pygame.display.flip()
        time.sleep(0.2)
    screen.blit(jumpscare_img, (0,0))
    pygame.display.flip()
    time.sleep(2)

# Show message helper
def show_message(message, color, duration=1.5):
    font = pygame.font.SysFont(None, 64)
    text = font.render(message, True, color)
    screen.fill(BLACK)
    screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - text.get_height()//2))
    pygame.display.flip()
    time.sleep(duration)

# Generate paths
path_to_blue = astar(start, blue_tile)       # first short path
path_to_red = astar(blue_tile, red_tile)     # longer path after blue

# Slow down red path for suspense
detour_path = []
visited = set()
for pos in path_to_red:
    if pos not in visited:
        detour_path.append(pos)
        visited.add(pos)
        if pos != red_tile:
            detour_path.append(pos)  # repeat to slow

full_path = path_to_blue + detour_path[1:]

# Main loop
running = True
clock = pygame.time.Clock()
path_so_far = []

for pos in full_path:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            break
    if not running:
        break

    path_so_far.append(pos)

    # Show escape and "SIKE!" after blue
    if pos == blue_tile and "escaped_shown" not in locals():
        show_message("YOU ESCAPED!", BLUE, 1.5)
        show_message("SIKE!", RED, 1.5)
        escaped_shown = True

    # Trigger jumpscare at red tile
    if pos == red_tile:
        trigger_jumpscare()

    draw_maze(current_pos=pos, path_so_far=path_so_far)
    pygame.display.flip()
    time.sleep(0.3)
    clock.tick(10)

pygame.quit()
sys.exit()
