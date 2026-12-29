add_library('sound') # IMPORT THE SOUND LIBRARY
import random
import os

#declaring constants
BLOCK_SIZE = 100
VIEW_RANGE = 11 
SPEED = BLOCK_SIZE/10              

WINDOW_SIZE = BLOCK_SIZE * VIEW_RANGE 

# Colors to be used in case image loading fails
C_WALL = 0
C_PATH = 200          
C_PLAYER = color(255, 0, 0) 
C_START = color(50, 150, 50)
C_END = color(150, 50, 50)
C_DOOR = color(76, 153, 199)
C_LEVER = color(188, 215, 235)
C_LEVER_ACT = color(161, 237, 180)

PATH = os.getcwd()

# inistialize placeholders for the texture pack images
img_walls = []
img_steve_frames = [] # list for player animation
img_floor, img_door_open, img_door_close, img_level_active, img_level_inactive, redstone_unlit, redstone_lit = None, None, None, None, None, None, None
game_font = None 

# SOUND VARIABLES
snd_music = None
snd_start = None
snd_gate = None
snd_lever = None
snd_levelup = None
snd_win = None
snd_click = None

#OOP
class Lever:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.activated = False
        
class Door: 
    def __init__(self, row, col, list_levers = []): 
        self.levers = list_levers #list of levers specific to each door
        self.row = row
        self.col = col 
        self.levers_left = len(self.levers)
        self.opened = False


class Level:
    def __init__(self, matrix, start_row, start_col, end_row, end_col, list_doors, list_levers):
        self.start_row = start_row
        self.start_col = start_col
        self.end_row = end_row
        self.end_col = end_col
        self.matrix = matrix
        self.rows = len(self.matrix)
        self.cols = len(self.matrix[0])
        self.doors = list_doors
        self.levers = list_levers # Added this to track levers for resetting later
    
        # CREATE RANDOMIZED MAP indicating the texture image of each WALL in case there is a wall at that block
        self.wall_indices = []
        for r in range(self.rows):
            curr_row = []
            for c in range(self.cols):
                curr_row.append(random.randint(0, 2))
            self.wall_indices.append(curr_row)
        
        #replacing value of key indices in matrix for later use
        self.matrix[start_row][start_col] = "start"
        self.matrix[end_row][end_col] = "end"
        for door in self.doors:
            self.matrix[door.row][door.col] = "door"
            for lever in door.levers:
                self.matrix[lever.row][lever.col] = "lever"

    def is_wall(self, col, row):
        #checks for borders of maze
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            return True
        #check for unopened door 
        if self.matrix[row][col] == "door":
            #finds the door object and checks opened status
            for door in self.doors:
                if door.row == row and door.col == col:
                    return not door.opened  
        #checks for a regular wall 
        if self.matrix[row][col] == 1:
            return True


    def update_mechanics(self, player, keys):
        #update levers
        for door in self.doors:
            for lever in door.levers: 
                # Press "p" to activate lever!!!
                if not lever.activated and player.grid_row == lever.row and player.grid_col == lever.col and keys['p']:
                    lever.activated = True
                    door.levers_left -= 1
                    
                    # --- SOUND TRIGGER: LEVER ---
                    if snd_lever:
                        snd_lever.play()
                        
                    break
                
        #update doors 
        for door in self.doors: 
            if door.opened == False:
                if door.levers_left <= 0:
                    door.opened = True #is_wall() will return False for this door 
                    
                    # --- SOUND TRIGGER: GATE OPEN ---
                    if snd_gate:
                        # Optional: lower rate to make it sound heavier
                        snd_gate.rate(0.8)
                        snd_gate.play()

    def display(self):
        noStroke()
        for r in range(self.rows):
            for c in range(self.cols):
                x = c * BLOCK_SIZE
                y = r * BLOCK_SIZE
                
                current = self.matrix[r][c]
                
                # WALL
                if current == 1:
                    #fill(C_WALL)
                    # RENDER the random wall texture indicated by the randomized map
                    # IF we generate a number directly here, the texture of the wall will change EACH FRAME (we dont want that)
                    image(img_walls[self.wall_indices[r][c]], x, y)
                    
                # DOOR
                elif current == "door":
                    # draw floor beneath door first
                    image(img_floor, x, y)
                    
                    #checks if specific door has been opened
                    target_door = None
                    door_opened = False
                    for door in self.doors:
                        if door.row == r and door.col == c:
                            target_door = door  # save a reference
                            if door.opened:
                                door_opened = True
                            break
                    if door_opened:
                        image(img_door_open, x, y)
                    else:
                        image(img_door_close, x, y)
                        # IF It is an unactivated door on (x, y), then show number of levers left for this door that are unactive
                        if not target_door == None:
                            fill(255)
                            textFont(game_font) # Use Minecraft font
                            textSize(30)
                            textAlign(CENTER, CENTER)
                            text(str(target_door.levers_left), x+BLOCK_SIZE/2, y+BLOCK_SIZE/2)
                
                # START POINT
                elif current == "start":
                    fill(C_START)
                    rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
                    
                # END POINT
                elif current == "end":
                    fill(C_END)
                    rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
                
                # LEVER
                elif current == "lever":
                    image(img_redstone_unlit, x, y)
                    
                    #checks if specific lever has been activated
                    lever_activated = False
                    for door in self.doors:
                        for lever in door.levers:
                            if lever.row == r and lever.col == c and lever.activated:
                                lever_activated = True
                                break
                    if lever_activated:
                        image(img_redstone_lit, x, y)
                        image(img_lever_active, x, y)
                    else:
                        image(img_lever_inactive, x, y)
                    #rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
                    
                # PATH
                else:
                    #fill(C_PATH) 
                    image(img_floor, x, y)
                    

class Player:
    def __init__(self, start_row, start_col):
        self.grid_row = start_row
        self.grid_col = start_col
        
        self.px = start_col * BLOCK_SIZE
        self.py = start_row * BLOCK_SIZE
        
        self.target_px = self.px
        self.target_py = self.py
        self.is_moving = False
        
        self.facing_angle = 0
        
        # track animation frame for sprite
        self.anim_frame = 0 

    def update(self):
        if self.is_moving:
            # Advance animation every 2 frames (fast enough for short movements)
            if frameCount % 2 == 0:
                self.anim_frame = (self.anim_frame + 1) % 6
            
            if self.px < self.target_px:
                self.px += SPEED
            elif self.px > self.target_px:
                self.px -= SPEED
            
            if self.py < self.target_py:
                self.py += SPEED
            elif self.py > self.target_py:
                self.py -= SPEED
            
            if abs(self.px - self.target_px) < SPEED:
                self.px = self.target_px
            if abs(self.py - self.target_py) < SPEED:
                self.py = self.target_py

            if self.px == self.target_px and self.py == self.target_py:
                self.is_moving = False
                # removed the auto-reset here, so it stops the animation from cutting off mid-cycle if you are holding the key.
                # self.anim_frame = 0 

    def move(self, dc, dr, level):
        if not self.is_moving: 
            new_r = self.grid_row + dr
            new_c = self.grid_col + dc
            
            if not level.is_wall(new_c, new_r):
                self.is_moving = True
                self.grid_col = new_c
                self.grid_row = new_r
                self.target_px = new_c * BLOCK_SIZE
                self.target_py = new_r * BLOCK_SIZE
                self.facing_angle = atan2(dr, dc)

    # is_aiming checks if player pressed space bar 
    def display(self, is_aiming):
        center_x, center_y = self.px+BLOCK_SIZE/2, self.py+BLOCK_SIZE/2
        
        # only point towards mouse if NOT moving AND holding space
        if not self.is_moving and is_aiming:
            dx, dy = mouseX-width/2, mouseY-height/2
            angle = atan2(dy, dx)
        else:
            angle = self.facing_angle
        
        pushMatrix()    
        translate(center_x, center_y) 
        
        # ROTATION LOGIC
        # the sprite faces UP naturally, but Processing angle 0 is RIGHT. 
        # so add PI/2 to align "up" sprite with "right" angle logic.
        rotate(angle + PI/2)   

        # STEVE CHARACTER
        # draw from center (imageMode center is implied by translating to center
        # but we need to offset the drawing by -width/2, -height/2 effectively)
        imageMode(CENTER)
        if len(img_steve_frames) > 0:
            image(img_steve_frames[self.anim_frame], 0, 0)
        imageMode(CORNER) # Reset for everything else
        
        popMatrix() 
        
        
        
        
        
        
class Game:
    def __init__(self, levels):
        self.levels = levels   # list of levels
        self.level_mode = 0
        self.level = self.levels[self.level_mode]    # current level
        self.player = Player(self.level.start_row, self.level.start_col)
        # " " space is for aiming mode (when pressed, player can turn directions while stationary)
        self.keys = {'w': False, 'a': False, 's': False, 'd': False, ' ': False, 'p':False}
        self.torch = Torch()
        
        self.state = "MENU" # Can be "MENU", "HOWTOPLAY", "PLAYING", or "WIN"
        self.start_time = 0
        self.final_time_str = "00:00.000"

    def update(self):
        # Only process movement if we are actually PLAYING
        if self.state == "PLAYING":
            # need to know if the player attempted to move this frame
            move_attempted = False
            
            if not self.player.is_moving:
                if self.keys['w']: 
                    self.player.move(0, -1, self.level)
                    move_attempted = True
                elif self.keys['s']:
                    self.player.move(0, 1, self.level)
                    move_attempted = True
                elif self.keys['a']:
                    self.player.move(-1, 0, self.level)
                    move_attempted = True
                elif self.keys['d']:
                    self.player.move(1, 0, self.level)
                    move_attempted = True
                
                # Only reset animation if we are NOT moving AND NOT pressing keys
                if not move_attempted:
                    self.player.anim_frame = 0
            
            self.player.update()
            self.level.update_mechanics(self.player, self.keys)
            
            # Check for level end
            self.nextLevel()

    def display(self):
        # 1. DRAW WORLD (Background)
        # always draw the world so the menus can be translucent over it
        background(C_WALL)
        offset_x = width/2 - (self.player.px + BLOCK_SIZE/2)
        offset_y = height/2 - (self.player.py + BLOCK_SIZE/2)
        
        pushMatrix()
        translate(offset_x, offset_y)
        self.level.display()
        # Only show aiming rotation if we are actively playing
        is_playing = (self.state == "PLAYING")
        self.player.display(self.keys[' '] and is_playing) 
        popMatrix()
        
        # UPDATED TORCH DISPLAY with FLASHLIGHT BEAM
        if self.keys[' ']:
            dx = mouseX - width/2
            dy = mouseY - height/2
            aim_angle = atan2(dy, dx)
            self.torch.display(WINDOW_SIZE/2, WINDOW_SIZE/2, aim_angle, True)
        else:
            self.torch.display(WINDOW_SIZE/2, WINDOW_SIZE/2, self.player.facing_angle, False)
        
        # 2. DRAW UI OVERLAYS
        if self.state == "MENU":
            self.draw_menu_overlay()
        elif self.state == "HOWTOPLAY":
            self.draw_howtoplay_overlay()
        elif self.state == "CONTROLS":
            self.draw_controls_overlay()
        elif self.state == "PLAYING":
            self.draw_timer()
        elif self.state == "WIN":
            self.draw_win_overlay()

    def draw_timer(self):
        # Calculate precise time
        elapsed = millis() - self.start_time
        milliseconds = elapsed % 1000
        seconds = (elapsed // 1000) % 60
        minutes = (elapsed // 1000) // 60
        # Format string: 00:00.000
        time_str = "{:02}:{:02}.{:03}".format(minutes, seconds, milliseconds)
        
        fill(255)
        textFont(game_font) # Use Minecraft font
        textSize(24)
        textAlign(RIGHT, TOP)
        text("Time: " + time_str, width - 20, 20)

    def draw_menu_overlay(self):
        # Translucent black background
        fill(0, 180) 
        rect(0, 0, width, height)
        
        fill(255)
        textAlign(CENTER, CENTER)
        textFont(game_font)
        
        textSize(100)
        text("MAZE", width/2, height/2 - 75)
        fill(255, 0, 75)
        textSize(50)
        text("SHADOW RUNNER", width/2, height/2)
        fill(255)
        
        # Blinking text effect
        if (millis() // 500) % 2 == 0:
            textSize(25)
            text("- Click to Start -", width/2, height/2 + 75)
            
    def draw_howtoplay_overlay(self):
        # Translucent black background
        fill(0, 180) 
        rect(0, 0, width, height)
        
        fill(255)
        textAlign(CENTER, CENTER)
        textFont(game_font)
        
        textSize(100)
        textSize(72)
        fill(255, 0, 75)
        text("HOW TO PLAY", width/2, height/2 - 300)
        fill(240)
        textSize(25)
        text("Navigate the maze through the maze and reach the exit!", width/2, height/2 - 80)
        text("There are three levels to complete. Some levels contain doors.", width/2, height/2 - 40)
        text("Doors are opened by finding and activating levers.", width/2, height/2)
        text("Some doors may have more than one lever!", width/2, height/2 + 40)    
        
        fill(255, 0, 75)
        text("Beat the mazes as fast as possible - your time is recorded.", width/2, height/2 + 100, width)  
        fill(255)
        text("- Good luck! -", width/2, height/2 + 300)        
        
            
    # creating methods to print symbols for the how to play overlay 
    def draw_pixel_key(self, label, x, y, w = 60, h = 60):
        rectMode(CENTER)
        pushStyle()
        # Shadow
        noStroke()
        fill(20)
        rect(x + 6, y + 6, w, h)
        
        # Key body
        fill(230)
        rect(x, y, w, h)
        
        # Border
        noFill()
        stroke(40)
        strokeWeight(4)
        rect(x, y, w, h)
        
        # Label
        fill(40)
        textAlign(CENTER, CENTER)
        # Choose a font size that fits inside key
        textSize(min(32, int(w * 0.5)))
        text(str(label), x, y)
        popStyle()
        rectMode(CORNER)
        
    def draw_pixel_spacebar(self, x, y, w = 220, h = 45):
        rectMode(CENTER)
        pushStyle()
        # Shadow
        noStroke()
        fill(20)
        rect(x + 6, y + 6, w, h)
        
        # Body
        fill(230)
        rect(x, y, w, h)
        
        # Border
        noFill()
        stroke(40)
        strokeWeight(4)
        rect(x, y, w, h)
        
        # Label
        fill(40)
        textAlign(CENTER, CENTER)
        textSize(26)
        text("SPACE", x, y)
        popStyle()
        rectMode(CORNER)
        
    def draw_pixel_cursor(self, x, y):
        pushStyle()
        pushMatrix()
        translate(x, y)
        noStroke()
        fill(255)
        # blocky triangle
        triangle(0, 0, 0, 56, 36, 28)
    
        stroke(0)
        strokeWeight(3)
        noFill()
        triangle(0, 0, 0, 56, 36, 28)
        popMatrix()
        popStyle()
        
    def draw_symbols(self):
        # WASD keycaps (example positions; overlay uses centered positions)
        self.draw_pixel_key("W", width/2, height/2 - 25)
        self.draw_pixel_key("A", width/2 - 50, height/2 + 25)
        self.draw_pixel_key("S", width/2, height/2 + 25)
        self.draw_pixel_key("D", width/2 + 50, height/2 + 25)
    
        # P key
        self.draw_pixel_key("P", 420, 80)
    
        # spacebar
        self.draw_pixel_spacebar(250, 250)
    
        # cursor icon
        self.draw_pixel_cursor(100, 100)
            
            
    def draw_controls_overlay(self):
        # translucent black background
        pushStyle()
        fill(0, 100)
        noStroke()
        rect(0, 0, width, height)
        
        # text settings
        fill(255)
        textAlign(CENTER, CENTER)
        textFont(game_font)
    
        # Title
        textSize(72)
        fill(255, 0, 75)
        text("CONTROLS", width/2, height/2 - 300)
    
        # WASD label
        fill(240)
        textSize(30)
        text("NAVIGATION", width/2, height/2 - 170)
    
        # === WASD KEYS === (centered block)
        kb_x = width/2
        kb_y = height/2 - 30
        off = 70
        self.draw_pixel_key("W", width/2, height/2 - 85)
        self.draw_pixel_key("A", width/2 - 70, height/2 - 15)
        self.draw_pixel_key("S", width/2, height/2 - 15)
        self.draw_pixel_key("D", width/2 + 70, height/2 - 15)
    
        # Spacebar label & key
        textSize(30)
        text("PRESS SPACE TO ENABLE FLASHLIGHT", width/2, kb_y + 150)
        self.draw_pixel_spacebar(width/2, kb_y + 210)
    
        # P key (pause)
        text("ACTIVATE LEVER", width/2 + 260, kb_y - 90)
        self.draw_pixel_key("P", width/2 + 260, kb_y - 20)
    
        # Cursor label & icon
        text("DIRECT LIGHT", width/2 - 260, kb_y - 90)
        self.draw_pixel_cursor(width/2 - 260, kb_y - 40)
    
        #  Blinking text effect
        if (millis() // 500) % 2 == 0:
            textSize(30)
            fill(255, 0, 75)
            text("- Let's go! -", width/2, height/2 + 300)


    def draw_win_overlay(self):
        fill(0, 180)
        rect(0, 0, width, height)
        
        fill(255)
        textAlign(CENTER, CENTER)
        textFont(game_font)
        textSize(75)
        text("YOU ESCAPED!", width/2, height/2 - 60)
        
        textSize(30)
        fill(200, 255, 200) # Light green
        text("Total Time: " + self.final_time_str, width/2, height/2 + 10)
        
        fill(255)
        textSize(20)
        text("Click to Return to Menu", width/2, height/2 + 80)

    def nextLevel(self):
        if (self.player.grid_col == self.level.end_col) and (self.player.grid_row == self.level.end_row):
            print("SOLVED!")
            self.level_mode += 1
        
            if self.level_mode < len(self.levels):
                self.level = self.levels[self.level_mode]
                self.player = Player(self.level.start_row, self.level.start_col)
                if snd_levelup:
                    snd_levelup.play()
            else:
                # Capture final time
                elapsed = millis() - self.start_time
                ms = elapsed % 1000
                sec = (elapsed // 1000) % 60
                min = (elapsed // 1000) // 60
                self.final_time_str = "{:02}:{:02}.{:03}".format(min, sec, ms)
                
                print("YOU COMPLETED THE GAME")
                self.state = "WIN"
                if snd_win:
                    snd_win.play()

    def handle_click(self):
        if snd_click:
            snd_click.play()
        if self.state == "MENU":
            self.state = "HOWTOPLAY"
        
        elif self.state == "HOWTOPLAY":
            self.state = "CONTROLS"
        
        elif self.state == "CONTROLS":
            # Start game
            self.start_time = millis()
            self.state = "PLAYING"
            if snd_start:
                snd_start.play()
            
        elif self.state == "WIN":
            # Go back to menu, reset everything
            self.level_mode = 0
            self.reset_all_mechanics()
            self.level = self.levels[0]
            self.player = Player(self.level.start_row, self.level.start_col)
            self.state = "MENU" # Go to menu, not playing

    def reset_all_mechanics(self):
        # Reset all doors and levers in all levels
        for lvl in self.levels:
            for door in lvl.doors:
                door.opened = False
                door.levers_left = len(door.levers)
            for lever in lvl.levers:
                lever.activated = False
            # Just in case levers are stored in doors but not lvl.levers list
            for door in lvl.doors:
                for lever in door.levers:
                    lever.activated = False

    def handle_press(self, k):
        k = str(k).lower() 
        if k in self.keys:
            self.keys[k] = True

    def handle_release(self, k):
        k = str(k).lower()
        if k in self.keys:
            self.keys[k] = False


class Torch: 
    def __init__(self):
        self.mask = createGraphics(WINDOW_SIZE, WINDOW_SIZE)
        
        # 1. CREATE SMALL HALO (The small torch light)
        self.halo_img = createGraphics(WINDOW_SIZE, WINDOW_SIZE)
        self.halo_img.beginDraw()
        self.halo_img.noStroke()
        # Radius logic: Small and tight
        outer_r = WINDOW_SIZE / 2.5
        inner_r = WINDOW_SIZE / 10
        steps = 60
        for i in range(steps): 
            t = float(i) / steps 
            current_r = lerp(outer_r, inner_r, t)
            brightness_value = int(255 * (t**2))
            self.halo_img.fill(brightness_value)
            self.halo_img.ellipse(WINDOW_SIZE/2, WINDOW_SIZE/2, current_r*2, current_r*2)
        self.halo_img.fill(255)
        self.halo_img.ellipse(WINDOW_SIZE/2, WINDOW_SIZE/2, inner_r*2, inner_r*2)
        self.halo_img.endDraw()
        
        # 2. CREATE FLASHLIGHT BEAM (The long cone)
        temp_size = WINDOW_SIZE * 2
        self.cone_img = createGraphics(temp_size, temp_size)
        self.cone_img.beginDraw()
        self.cone_img.noStroke()
        self.cone_img.translate(temp_size/2, temp_size/2)
        # draw gradient cone
        beam_len = WINDOW_SIZE*0.8
        for r in range(0, int(beam_len)):
            self.cone_img.fill(255, 255, 255)
            # Cone width: PI/6 (30 degrees)
            self.cone_img.arc(0, 0, r*2, r*2, -PI/6, PI/6) 
        self.cone_img.endDraw()
            
    def display(self, x, y, angle, is_aiming): 
        # Reset mask to black
        self.mask.beginDraw()
        self.mask.background(0) 
        
        # 1. ALWAYS draw the halo (torch Light) at the player's position
        self.mask.imageMode(CENTER)
        self.mask.image(self.halo_img, x, y)
        self.mask.imageMode(CORNER)
        
        # 2. IF AIMING (Space pressed), ALSO draw the beam
        if is_aiming:
            self.mask.pushMatrix()
            self.mask.translate(x, y)
            self.mask.rotate(angle)
            self.mask.imageMode(CENTER)
            self.mask.image(self.cone_img, 0, 0)
            self.mask.imageMode(CORNER)
            self.mask.popMatrix()
            
        self.mask.endDraw()
        
        # apply mask
        blendMode(DARKEST) 
        image(self.mask, 0, 0)
        blendMode(BLEND) 


#main program

game = None
levels = []


def setup():
    size(WINDOW_SIZE, WINDOW_SIZE)
    global game, img_walls, img_floor, img_door_open, img_door_close, img_lever_active, img_lever_inactive, img_redstone_lit, img_redstone_unlit, img_steve_frames, game_font
    global snd_music, snd_start, snd_gate, snd_lever, snd_levelup, snd_win, snd_click
    
    # Load font
    try:
        game_font = createFont("PixelifySans-Regular.ttf", 32)
    except:
        print("Pixel font not found, using default.")
        game_font = createFont("Monospaced", 32)
    
    # --- LOAD SOUNDS ---
    # Ensure these files exist in your 'data' folder
    # Using 'this' refers to the PApplet instance
    try:
        #snd_music = SoundFile(this, "bg_music.mp3")
        snd_start = SoundFile(this, "startgame.wav")
        snd_gate = SoundFile(this, "door.wav")
        snd_lever = SoundFile(this, "lever.wav")
        snd_levelup = SoundFile(this, "levelup.wav")
        snd_win = SoundFile(this, "endgame.wav")
        snd_click = SoundFile(this, "click.wav")
        
        # Loop background music immediately
        snd_music.loop()
        snd_music.amp(0.5) # Set volume to 50% so sfx can be heard
    except:
        print("Sound files not found! Make sure they are in the 'data' folder.")
        
    # LOAD IMAGES OF TEXTURE PACKS
    img_walls.append(loadImage(PATH + "/images/" + "wall_1.png"))
    img_walls.append(loadImage(PATH + "/images/" + "wall_2.png"))
    img_walls.append(loadImage(PATH + "/images/" + "wall_3.png"))
    img_floor = loadImage(PATH + "/images/" + "floor.png")
    img_door_close = loadImage(PATH + "/images/" + "door.png")
    img_lever_inactive = loadImage(PATH + "/images/" + "lever_off.png")
    img_lever_active = loadImage(PATH + "/images/" + "lever_on.png")
    img_redstone_unlit = loadImage(PATH + "/images/" + "lamp_off.png")
    img_redstone_lit = loadImage(PATH + "/images/" + "lamp_on.png")
    print(img_walls[0], img_walls[1], img_walls[2])
    
    for img in img_walls:
        img.resize(BLOCK_SIZE, BLOCK_SIZE)
    img_floor.resize(BLOCK_SIZE, BLOCK_SIZE)
    img_door_close.resize(BLOCK_SIZE, BLOCK_SIZE)
    img_lever_active.resize(BLOCK_SIZE, BLOCK_SIZE)
    img_lever_inactive.resize(BLOCK_SIZE, BLOCK_SIZE)
    img_redstone_unlit.resize(BLOCK_SIZE, BLOCK_SIZE)
    img_redstone_lit.resize(BLOCK_SIZE, BLOCK_SIZE)
    
    # STEVE SPRITE SHEET
    # sheet is 450x75 with 6 frames. 
    # each frame is 450/6 = 75 pixels wide.
    steve_sheet = loadImage(PATH + "/images/player.png")
    s_frame_w = steve_sheet.width / 6 # updated for 6 frames
    s_frame_h = steve_sheet.height
    
    for i in range(6): # Updated for 6 frames
        s_frame = steve_sheet.get(i * s_frame_w, 0, s_frame_w, s_frame_h)
        # resize to be slightly smaller than block size so he fits nicely
        s_frame.resize(int(BLOCK_SIZE * 0.8), int(BLOCK_SIZE * 0.8)) 
        img_steve_frames.append(s_frame)

    # DRAW THE Opened Version of the door
    img_door_open = createGraphics(BLOCK_SIZE, BLOCK_SIZE)
    img_door_open.beginDraw()
    crop_height = int(BLOCK_SIZE * 0.25)  # I want 25% of the iron bars shown for the opened door
    door_strip = img_door_close.get(0, BLOCK_SIZE-crop_height, BLOCK_SIZE, crop_height)
    img_door_open.image(door_strip, 0, 0)  # put that strip at the top of this img
    img_door_open.endDraw()
    
    #creating 2D mazes

    #easy 
    #maze size: 11 x 30
    matrix_easy = [[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 
                   [1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1], # start at (1, 1)
                   [1, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 1, 1], 
                   [1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 0, 0, 1], 
                   [1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1], 
                   [1, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 1],
                   [1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1], 
                   [1, 0, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 1, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1],
                   [1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1], 
                   [1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 1, 1, 1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1], # end at (9, 28)
                   [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]]
    
    #no doors or levers for easy level 
    levers_easy = []
    doors_easy = []
    
    lvl_easy = Level(matrix_easy, 1, 1, 9, 28, doors_easy, levers_easy)
    
    #medium
    #maze size: 21 x 21
    matrix_med = [[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 
                [1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1], # start at (1, 1) and lever 1 at (1, 11)
                [1, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 1],
                [1, 0, 1, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 0, 1],
                [1, 0, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 0, 0, 0, 1],
                [1, 0, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 1],
                [1, 1, 0, 0, 0, 1, 1, 0, 0, 1, 1, 0, 1, 1, 0, 1, 1, 1, 0, 0, 1],
                [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1],
                [1, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1], # door 1 at (8, 12)
                [1, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 0, 0, 1, 0, 1, 1],
                [1, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1],
                [1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 1],
                [1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 1], # end at (12, 8)
                [1, 0, 0, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1],
                [1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1],
                [1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 1, 0, 1], # lever 2 at (15, 19)
                [1, 1, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1],
                [1, 1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1], # door 2 at (17, 5)
                [1, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]]
        
    # medium levers and doors (two doors, one lever each)
    lev1_med = Lever(1, 11)
    door1_med = Door(8, 12, [lev1_med])   # Blocks path to second section 
    
    lev2_med = Lever(15, 19)  # In the second section
    door2_med = Door(17, 5, [lev2_med])  # Blocks path to end
    
    levers_med = [lev1_med, lev2_med]
    doors_med = [door1_med, door2_med]
    
    lvl_med = Level(matrix_med, 1, 1, 12, 8, doors_med, levers_med)
    
    #hard
    #maze size: 17x24
    matrix_hard = [[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 
                [1, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1], # lever 1 at (1, 18), lever 2 at (1, 10) and door 3 at (1, 1)
                [1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 1],
                [1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1],
                [1, 0, 0, 1 ,0, 1, 1, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1], # end at (4, 2)
                [1, 1, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1], # start at (5, 22)
                [1, 0, 0, 1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1],
                [1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 1],
                [1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1],
                [1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 1], # door 1 at (9, 12)
                [1, 0, 1, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 0, 0, 1, 0, 1],
                [1, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 1, 0, 1], # door 2 at (11, 9)
                [1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 0, 1, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 1],
                [1, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1],
                [1, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1],
                [1, 0, 0, 1, 1, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 1], # lever 3A at (15, 2) and lever 3B at (15, 9)
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]] 
        
    # hard levers and doors
    lev1_hard = Lever(1, 18)       
    door1_hard = Door(9, 12, [lev1_hard])   
    
    lev2_hard = Lever(1, 10)       
    door2_hard = Door(11, 9, [lev2_hard])   
    
    lev3a_hard = Lever(15, 2)    
    lev3b_hard = Lever(15, 9)    
    door3_hard = Door(1, 1, [lev3a_hard, lev3b_hard]) 
    
    levers_hard = [lev1_hard, lev2_hard, lev3a_hard, lev3b_hard]
    doors_hard = [door1_hard, door2_hard, door3_hard]
    
    lvl_hard = Level(matrix_hard, 5, 22, 4, 2, doors_hard, levers_hard)
          
    #appending level modes and instantiating game
    levels.append(lvl_easy) 
    levels.append(lvl_med)
    levels.append(lvl_hard)
    game = Game(levels)
    
    
    for door in game.levels[2].doors:
        print(door.levers_left)
    

def draw():
    game.update()
    game.display()
    
def keyPressed():
    game.handle_press(key)

def mousePressed():
    if game:
        game.handle_click()

def keyReleased():
    game.handle_release(key)
