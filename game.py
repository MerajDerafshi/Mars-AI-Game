import pygame
import sys
import random
import heapq


WIDTH, HEIGHT = 600, 650
GRID_SIZE = 10
CELL_SIZE = WIDTH // GRID_SIZE


WHITE = (255, 255, 255)
GRAY = (200, 200, 200)
DARK_GRAY = (50, 50, 50)
GREEN = (0, 150, 0)
RED = (200, 0, 0)
BLUE = (0, 0, 255)
GOLD = (255, 215, 0)

class MarsExplorer:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Mars AI - Optimized Pathfinding")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 22)
        
        self.rover_pos = (0, 0)
        self.total_score = 0
        self.status_msg = "AI System Active"
        self.game_over = False
        self.path = [] 

        self.world_map = self.generate_map()
        
       
        try:
            self.img_rover = pygame.transform.scale(pygame.image.load("rover.png"), (CELL_SIZE, CELL_SIZE))
            self.img_pit = pygame.transform.scale(pygame.image.load("pit.png"), (CELL_SIZE, CELL_SIZE))
            self.img_mineral = pygame.transform.scale(pygame.image.load("mineral.png"), (CELL_SIZE, CELL_SIZE))
            self.img_wall = pygame.transform.scale(pygame.image.load("wall.png"), (CELL_SIZE, CELL_SIZE))
        except:
            self.img_rover = self.img_pit = self.img_mineral = self.img_wall = None

    def generate_map(self):
        self.total_minerals = 0
        world = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                if (x, y) in [(0, 0), (1, 0), (0, 1), (1, 1)]:
                    continue 
                
                rand = random.random()
                if rand < 0.12: world[y][x] = 1  
                elif rand < 0.20: world[y][x] = 3  
                elif rand < 0.30: 
                    world[y][x] = 2 
                    self.total_minerals += 1
        return world

    def a_star(self, start, goal):
       
        def heuristic(a, b):
            return abs(a[0] - b[0]) + abs(a[1] - b[1])

        frontier = []
        heapq.heappush(frontier, (0, start))
        came_from = {start: None}
        cost_so_far = {start: 0}

        while frontier:
            current = heapq.heappop(frontier)[1]

            if current == goal: break

            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                next_node = (current[0] + dx, current[1] + dy)
                if 0 <= next_node[0] < GRID_SIZE and 0 <= next_node[1] < GRID_SIZE:
                    if self.world_map[next_node[1]][next_node[0]] not in [1, 3]:
                        new_cost = cost_so_far[current] + 1
                        if next_node not in cost_so_far or new_cost < cost_so_far[next_node]:
                            cost_so_far[next_node] = new_cost
                            priority = new_cost + heuristic(goal, next_node)
                            heapq.heappush(frontier, (priority, next_node))
                            came_from[next_node] = current
        
        if goal not in came_from: return None
        path = []
        curr = goal
        while curr != start:
            path.append(curr)
            curr = came_from[curr]
        path.reverse()
        return path

    def auto_logic(self):
        if self.game_over or self.total_minerals == 0:
            return

        
        if not self.path:
            best_path = None
            min_path_len = float('inf')

            for y in range(GRID_SIZE):
                for x in range(GRID_SIZE):
                    if self.world_map[y][x] == 2:
                 
                        current_path = self.a_star(self.rover_pos, (x, y))
                        if current_path and len(current_path) < min_path_len:
                            min_path_len = len(current_path)
                            best_path = current_path

            if best_path:
                self.path = best_path
                self.status_msg = "Path Found. Moving..."
            else:
                self.status_msg = "No reachable minerals left!"
                self.game_over = True

        # اجرای حرکت
        if self.path:
            next_step = self.path.pop(0)
            self.rover_pos = next_step
            
            if self.world_map[next_step[1]][next_step[0]] == 2:
                self.total_score += 10
                self.world_map[next_step[1]][next_step[0]] = 0
                self.total_minerals -= 1
                self.path = [] 

    def draw(self):
        self.screen.fill(WHITE)
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, GRAY, rect, 1)
                
                cell = self.world_map[y][x]
                if cell == 1: # Pit
                    if self.img_pit: self.screen.blit(self.img_pit, rect)
                    else: pygame.draw.circle(self.screen, DARK_GRAY, rect.center, 15)
                elif cell == 2: # Mineral
                    if self.img_mineral: self.screen.blit(self.img_mineral, rect)
                    else: pygame.draw.circle(self.screen, GOLD, rect.center, 12)
                elif cell == 3: # Wall
                    if self.img_wall: self.screen.blit(self.img_wall, rect)
                    else: pygame.draw.rect(self.screen, DARK_GRAY, rect)

      
        rover_rect = pygame.Rect(self.rover_pos[0] * CELL_SIZE, self.rover_pos[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        if self.img_rover: self.screen.blit(self.img_rover, rover_rect)
        else: pygame.draw.rect(self.screen, RED, rover_rect)


        pygame.draw.rect(self.screen, (240, 240, 240), (0, 600, WIDTH, 50))
        score_txt = self.font.render(f"Score: {self.total_score} | Remaining: {self.total_minerals}", True, GREEN)
        msg_txt = self.font.render(self.status_msg, True, BLUE)
        self.screen.blit(score_txt, (10, 612))
        self.screen.blit(msg_txt, (320, 612))

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()

            self.auto_logic()
            self.draw()
            pygame.display.flip()
            self.clock.tick(7) 
if __name__ == "__main__":
    MarsExplorer().run()