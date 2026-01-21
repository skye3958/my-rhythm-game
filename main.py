import pygame
import sys
from pygame import mixer

print("\033c") # clears terminal


SCREENHEIGHT = 1080
SCREENWIDTH = 1920 # defines screen

FPS = 120 # controls game update speed
        
class LaneRect(): # draws the self.Lanes
    def __init__(self, x, y, color1, color2, key):
        self.x = x
        self.y = y # coordinates of lane
        self.color1 = color1 # the two colors will make the circle flash when clicked
        self.color2 = color2
        self.key = key # key associated with lane
        self.rect = pygame.Rect(self.x, self.y, SCREENWIDTH * 0.1, 25) # collision checker rectangle

# class represents a lane in the game

class Game:
    def __init__(self):
        pygame.init()
        mixer.init()
        self.display = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT)) # sets up display for file
        self.clock = pygame.time.Clock() # sets up clock
        self.gameStateManager = GameStateManager('start') # starts the file on start scene
        self.level = Level(self.display, self.gameStateManager)
        self.start = Start(self.display, self.gameStateManager, self.level)
        self.pause = Pause(self.display, self.gameStateManager, self.level) # adds the scenes

        self.state = {
            'start': self.start, 'level': self.level, 'pause': self.pause,
        }

        # used to map state names

    def run(self):
        while True:
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    pygame.quit()
                    sys.exit()
                    
                    # main game loop, grabs events and closes game
            
            self.state[self.gameStateManager.get_state()].run(events) # calls run on current screen

            pygame.display.update()
            self.clock.tick(FPS) # update stuff





class Level:
    def __init__(self, display, gameStateManager):
        self.display = display
        self.gameStateManager = gameStateManager

        self.paused = False # is game paused?
        self.pause_start = 0 # time when pause starts
        self.total_pause_time = 0 # how long its paused

        self.clock = pygame.time.Clock() # clock
        self.scoreamount = 0
        self.Note_travel = 1700

        self.glitterimage = pygame.transform.smoothscale(
            pygame.image.load("flowerboy.png").convert(), (1920, 1080)
        )
        self.freakitaimage = pygame.transform.smoothscale(
            pygame.image.load("freakita.png").convert(), (1920, 1080)
        )
        self.funnyhouse = pygame.transform.smoothscale(
            pygame.image.load("funnyhouse.png").convert(), (1920, 1080)
        )

        self.LANE_KEYS = {
            'd': 0,
            'f': 1,
            'j': 2,
            'k': 3
        } # defining lane keys to determine which lane a note belongs to

        self.pink = (255,200,200)
        self.lighterpink = (255,120,200)
        self.white = (255,255,255)

        self.scoreamount = 0

        self.Note_travel = 1700 # game config

        self.Lanes = [
            LaneRect(SCREENWIDTH * 0.300, SCREENHEIGHT * 0.9, self.pink, self.lighterpink, pygame.K_d), # d key = left lane
            LaneRect(SCREENWIDTH * 0.400, SCREENHEIGHT * 0.9, self.pink, self.lighterpink, pygame.K_f), # f key = middle left lane
            LaneRect(SCREENWIDTH * 0.500, SCREENHEIGHT * 0.9, self.pink, self.lighterpink, pygame.K_j), # j key = middle right lane
            LaneRect(SCREENWIDTH * 0.600, SCREENHEIGHT * 0.9, self.pink, self.lighterpink, pygame.K_k), # k key = right lane
        ]

        def load_chart(filename):
            notes = []

            with open(filename, 'r') as f:

                for line in f:

                    time_ms, key = line.split()

                    time_ms = int(time_ms) # opens the txt file and splits each line into "time key"

                    lane_index = self.LANE_KEYS[key.lower()]

                    lane = self.Lanes[lane_index] # converts the key from above into the corresponding lane

                    note = {"time": time_ms,"lane": lane,"rect": pygame.Rect(lane.rect.x + 50,-40,SCREENWIDTH * 0.05,40),"spawned": False
                    } # defines note timing, lane, visual and spawn

                    notes.append(note)

            return notes

        self.map_notes = load_chart("glitter.txt")

        mixer.music.load("Glitter.mp3")
        mixer.music.set_volume(0.2)

        self.song_started = False  # track if song has begun

    def start_song(self):
        mixer.music.play()
        self.song_start = pygame.time.get_ticks()
        self.total_pause_time = 0
        self.song_started = True


    def run(self, events):   

        k = pygame.key.get_pressed()

        for event in events:

            if event.type == pygame.QUIT: # exits out the game

                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    
                    self.paused = True

                    self.pause_start = pygame.time.get_ticks()

                    mixer.music.pause()

                    self.gameStateManager.set_state('pause') # if escape key is pressed, the music stops, causing the game to freeze and then goes to the pause menu



            if event.type == pygame.KEYDOWN:

                for lane in self.Lanes:

                    if event.key == lane.key:

                        for note in self.map_notes[:]:

                            if note["spawned"] and note["lane"] == lane:

                                if abs(note["rect"].centery - lane.rect.centery) < 50:

                                    self.map_notes.remove(note)

                                    self.scoreamount += 50
                                    break # checks for if lane key is pressed. if there is a note and key pressed within 50 pixels, it counts as a hit, granting 50 score and removing notes
                                



        self.display.blit(self.glitterimage, (0, 0)) # draws background

        pygame.draw.rect(self.display, (44, 44, 44), (SCREENWIDTH * 0.3, 0, SCREENWIDTH * 0.4, 1100)) # draws lane background

        for lane in self.Lanes:

            if k[lane.key]:

                pygame.draw.rect(self.display, lane.color1, lane.rect) # when pressed, lane key flashes

            else:

                pygame.draw.rect(self.display, lane.color2, lane.rect) # when nothings pressed, key stays same color

        if not self.song_started:
            return

        current_time = pygame.time.get_ticks() - self.song_start - self.total_pause_time

        for note in self.map_notes:
            if not note["spawned"] and current_time >= note["time"] - self.Note_travel: # spawns notes
                note["spawned"] = True

            if note["spawned"]:
                note["rect"].y += 5
                pygame.draw.rect(self.display, self.white, note["rect"]) # draws and moves notes

        pygame.draw.rect(self.display, (44, 44, 44),(SCREENWIDTH * 0.05, SCREENHEIGHT * 0.1, 350, 280))

        my_font =  pygame.font.SysFont('Comic Sans', 50) 

        text_surface = my_font.render(f'Score: {self.scoreamount}', True, (255, 255, 255))

        self.display.blit(text_surface, (SCREENWIDTH * 0.05, SCREENHEIGHT * 0.1)) # score counter in top left

        my_font =  pygame.font.SysFont('Comic Sans', 50) 

        text_surface = my_font.render('Pause: ESC', True, (255, 255, 255))

        self.display.blit(text_surface, (SCREENWIDTH * 0.05, SCREENHEIGHT * 0.2)) # score counter in top left

        my_font =  pygame.font.SysFont('Comic Sans', 35) 

        text_surface = my_font.render('Controls: D, F, J, K', True, (255, 255, 255))

        self.display.blit(text_surface, (SCREENWIDTH * 0.05, SCREENHEIGHT * 0.3)) # score counter in top left

        
        
        if self.scoreamount >= 10000 and not mixer.music.get_busy():
            self.display.blit(self.funnyhouse, (0, 0)) # draws background

        if self.scoreamount < 10000 and not mixer.music.get_busy():
            self.display.blit(self.freakitaimage, (0, 0)) # draws background

class Start:
    def __init__(self, display, gameStateManager, level):
        self.display = display # display define
        self.gameStateManager = gameStateManager # connects gamestatemanager
        self.font = pygame.font.SysFont('Comic Sans', 80)
        self.level = level # link to level

        self.jynxzi = pygame.transform.smoothscale(
            pygame.image.load("jynxzi.png").convert(), (1920, 1080)
        )

    def run(self, events):
        pygame.mixer_music.pause() # pauses music
        overlay = pygame.Surface((SCREENWIDTH, SCREENHEIGHT)) # makes cover for screen
        overlay.fill((40, 40, 40)) # fills screen with grey background
        self.display.blit(overlay, (0, 0)) # draws bg

        text = self.font.render("Press ENTER to start!", True, (255, 255, 255)) # instruction text
        self.display.blit(self.jynxzi, (0, 0)) # draws image
        pygame.draw.rect(self.display, (44, 44, 44),(SCREENWIDTH//3.6, SCREENHEIGHT//2.7, 850, 280)) # bg for text
        self.display.blit(text, text.get_rect(center=(SCREENWIDTH//2, SCREENHEIGHT//2))) # writes text

        keys = pygame.key.get_pressed()
        if keys[pygame.K_RETURN]:
            self.gameStateManager.set_state('level')
            if not self.level.song_started:
                self.level.start_song() # starts song

# if enter key is pressed, go to the game

class Pause:
    def __init__(self, display, gameStateManager, level):
        self.display = display 
        self.gameStateManager = gameStateManager 
        self.font = pygame.font.SysFont('Comic Sans', 80)
        self.level = level
        self.bob = pygame.transform.smoothscale(
            pygame.image.load("thebob.png").convert(), (600, 300)
        )
        self.animegirl = pygame.transform.smoothscale(
            pygame.image.load("animegirl.png").convert(), (600, 300)
        )

    def run(self, events):
        overlay = pygame.Surface((SCREENWIDTH, SCREENHEIGHT))
        overlay.fill((40, 40, 40))
        self.display.blit(overlay, (0, 0))

        self.display.blit(self.animegirl, (100, 350)) # draws background
        self.display.blit(self.bob, (1200, 350)) # draws background

        text = self.font.render("PAUSED", True, (255, 255, 255))
        self.display.blit(text, text.get_rect(center=(SCREENWIDTH//2, SCREENHEIGHT//2)))
        text = self.font.render("ESC to unpause.", True, (255, 255, 255))
        self.display.blit(text, text.get_rect(center=(SCREENWIDTH//2, SCREENHEIGHT//1.5)))

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    mixer.music.unpause()
                    self.gameStateManager.set_state('level')

                    pause_duration = pygame.time.get_ticks() - self.level.pause_start
                    self.level.total_pause_time += pause_duration
                    self.level.paused = False # this keeps the game notes synced even when paused

                    pygame.time.delay(150)

class GameStateManager:
    def __init__(self, currentstate):
        self.currentstate = currentstate # track active screen
    def get_state(self):
        return self.currentstate # returns current screen
    def set_state(self, state):
        self.currentstate = state # sets new state
        

if __name__ == '__main__':
    game = Game() # create the game
    game.run() # run game loop

# i made my gamestates with this tutorial, "https://www.youtube.com/watch?v=r0ixaTQxsUI"
# i used a lot of stack overflow articles to help me create my notes and help me understand my classes because my brain was cooked