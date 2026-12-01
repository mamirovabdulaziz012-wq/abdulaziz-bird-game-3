
import pygame
import random
import math
import json
import os

pygame.init()

# FULL SCREEN
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
W, H = screen.get_size()
pygame.display.set_caption("ABDULAZIZ BIRD GAME 3. 2-AVLOD")
clock = pygame.time.Clock()

# COLORS
WHITE = (255, 255, 255)
BLACK = (25, 30, 45)
BLUE = (45, 165, 245)
SKY = (105, 205, 255)
GREEN = (45, 190, 90)
DARK_GREEN = (20, 130, 65)
YELLOW = (255, 210, 40)
ORANGE = (255, 130, 35)
RED = (240, 65, 65)
PURPLE = (155, 90, 230)

font = pygame.font.Font(None, 36)
big = pygame.font.Font(None, 65)
small = pygame.font.Font(None, 27)

# SAVE DATA
SAVE = "bird3_save.json"

coins = 0
owned_birds = [0]
bird_id = 0
power_owned = False
best_round = 1

def load_data():
    global coins, owned_birds, bird_id, power_owned, best_round
    try:
        with open(SAVE, "r") as f:
            d = json.load(f)
        coins = d.get("coins", 0)
        owned_birds = d.get("birds", [0])
        bird_id = d.get("selected", 0)
        power_owned = d.get("power", False)
        best_round = d.get("best", 1)
    except:
        pass

def save_data():
    try:
        with open(SAVE, "w") as f:
            json.dump({
                "coins": coins,
                "birds": owned_birds,
                "selected": bird_id,
                "power": power_owned,
                "best": best_round
            }, f)
    except:
        pass

load_data()

# BUTTONS
def button(rect, color, text, size=34):
    pygame.draw.rect(screen, color, rect, border_radius=18)
    pygame.draw.rect(screen, WHITE, rect, 3, border_radius=18)
    f = pygame.font.Font(None, size)
    t = f.render(text, True, WHITE)
    screen.blit(t, t.get_rect(center=rect.center))

def text(msg, x, y, color=WHITE, f=font):
    img = f.render(str(msg), True, color)
    screen.blit(img, img.get_rect(center=(x, y)))

def background():
    screen.fill(SKY)
    # Clouds
    for x, y in [(W*.15,H*.15),(W*.7,H*.2),(W*.9,H*.4)]:
        pygame.draw.circle(screen, WHITE, (int(x),int(y)), 25)
        pygame.draw.circle(screen, WHITE, (int(x+25),int(y-8)), 30)
        pygame.draw.circle(screen, WHITE, (int(x+50),int(y)), 23)
    # Ground
    pygame.draw.rect(screen, (215,180,95), (0,H-65,W,65))
    pygame.draw.rect(screen, GREEN, (0,H-75,W,15))

def draw_bird(x, y, bird, frame=0):
    colors = [
        YELLOW, ORANGE, RED, PURPLE,
        (70, 220, 220), (245, 100, 170),
        (130, 210, 90), (100, 120, 255)
    ]
    color = colors[bird % len(colors)]
    x, y = int(x), int(y)

    pygame.draw.ellipse(screen, color, (x-27,y-20,55,42))
    pygame.draw.circle(screen, color, (x-13,y-24), 15)
    pygame.draw.circle(screen, WHITE, (x+13,y-10), 10)
    pygame.draw.circle(screen, BLACK, (x+16,y-10), 4)
    pygame.draw.polygon(screen, ORANGE, [
        (x+23,y+2),(x+44,y+9),(x+23,y+14)
    ])
    wing_y = y + int(math.sin(frame*0.25)*5)
    pygame.draw.ellipse(screen, (235,150,30),
                        (x-25,wing_y-4,28,18))

def draw_pipe(pipe):
    x = int(pipe["x"])
    gap_y = int(pipe["gap"])
    gap = pipe["size"]
    width = 85

    top_h = gap_y-gap//2
    bottom_y = gap_y+gap//2

    pygame.draw.rect(screen, DARK_GREEN,
                     (x,0,width,top_h))
    pygame.draw.rect(screen, GREEN,
                     (x+7,0,width-18,top_h))
    pygame.draw.rect(screen, DARK_GREEN,
                     (x-7,top_h-23,width+14,23),
                     border_radius=5)

    pygame.draw.rect(screen, DARK_GREEN,
                     (x,bottom_y,width,H-75-bottom_y))
    pygame.draw.rect(screen, GREEN,
                     (x+7,bottom_y,width-18,H-75-bottom_y))
    pygame.draw.rect(screen, DARK_GREEN,
                     (x-7,bottom_y,width+14,23),
                     border_radius=5)

# GAME DATA
state = "menu"
round_no = 1
passed = 0
target = 10
bird_y = H//2
bird_speed = 0
pipes = []
power_time = 0
score = 0
frame = 0
game_message = ""

bird_x = int(W * 0.25)

def start_game():
    global state, round_no, passed, target
    global bird_y, bird_speed, pipes, power_time, score

    state = "game"
    round_no = 1
    passed = 0
    target = 10
    bird_y = H//2
    bird_speed = 0
    pipes = []
    power_time = 0
    score = 0
    add_pipe(W+100)

def add_pipe(x):
    gap = max(205, 255-round_no*1.5)
    gap = min(gap, H-250)
    gap_y = random.randint(
        int(gap//2+90),
        int(H-75-gap//2-80)
    )
    pipes.append({
        "x": x,
        "gap": gap_y,
        "size": gap,
        "passed": False
    })

def next_round():
    global round_no, passed, target, pipes
    global bird_y, bird_speed, state, best_round

    if round_no >= 30:
        state = "finished"
        return

    round_no += 1
    passed = 0
    target = round_no * 10
    pipes = []
    bird_y = H//2
    bird_speed = 0
    add_pipe(W+100)
    best_round = max(best_round, round_no)
    save_data()

def jump():
    global bird_speed
    bird_speed = -8.5

def game_over():
    global state
    state = "over"

# MENU
def draw_menu():
    background()
    text("ABDULAZIZ", W//2, 75, YELLOW, big)
    text("BIRD GAME 3", W//2, 140, WHITE, big)

    draw_bird(W//2, H//2-80, bird_id, frame)

    button(pygame.Rect(W//2-145,H//2+5,290,65), GREEN,
           "START GAME")
    button(pygame.Rect(W//2-145,H//2+85,290,65), PURPLE,
           "BIRD SHOP")
    button(pygame.Rect(W//2-145,H//2+165,290,65), ORANGE,
           "EGG SHOP")

    text("COINS: "+str(coins), W//2, H-110, YELLOW)
    text("BEST ROUND: "+str(best_round), W//2,H-75)

# SHOP
def draw_bird_shop():
    background()
    text("BIRD SHOP",W//2,75,YELLOW,big)
    text("COINS: "+str(coins),W//2,135,YELLOW)

    colors = [
        "Yellow Bird", "Orange Bird", "Red Bird",
        "Purple Bird", "Blue Bird", "Pink Bird",
        "Green Bird", "Royal Bird"
    ]

    for i in range(8):
        col = i % 2
        row = i // 2
        x = W//2 + (col*2-1)*W//4
        y = 235+row*115

        draw_bird(x,y,i,frame)
        text(colors[i],x,y+37,WHITE,small)

        if i in owned_birds:
            label = "SELECT" if bird_id != i else "ACTIVE"
            button(pygame.Rect(x-65,y+50,130,38),
                   GREEN if bird_id != i else BLUE,label,24)
        else:
            button(pygame.Rect(x-65,y+50,130,38),
                   ORANGE,"100 COINS",22)

    button(pygame.Rect(15,H-75,140,55),RED,"BACK")

def draw_egg_shop():
    background()
    text("MAGIC EGG SHOP",W//2,100,YELLOW,big)

    pygame.draw.ellipse(screen,(255,245,210),
                        (W//2-55,H//2-100,110,145))
    pygame.draw.ellipse(screen,YELLOW,
                        (W//2-40,H//2-85,80,110),5)

    text("Open an egg!",W//2,H//2+85,WHITE)
    text("PRICE: 100 COINS",W//2,H//2+130,YELLOW)
    text("COINS: "+str(coins),W//2,190,YELLOW)

    button(pygame.Rect(W//2-130,H//2+175,260,65),
           PURPLE,"OPEN EGG")
    button(pygame.Rect(15,H-75,140,55),RED,"BACK")

def draw_power_shop():
    background()
    text("POWER SHOP",W//2,100,YELLOW,big)
    text("SHIELD POWER",W//2,230,WHITE,big)
    text("10 seconds of protection",W//2,290)
    text("You can pass through pipes!",W//2,335)
    text("PRICE: 500 COINS",W//2,410,YELLOW)

    button(pygame.Rect(W//2-130,470,260,65),
           PURPLE,"BUY POWER")
    button(pygame.Rect(15,H-75,140,55),RED,"BACK")

# MAIN LOOP
running = True

while running:
    dt = min(clock.tick(60)/16.67, 2)
    frame += 1

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if state == "game":
                    state = "pause"
                else:
                    state = "menu"
            if event.key == pygame.K_SPACE:
                if state == "game":
                    jump()

        if event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.FINGERDOWN:
            if event.type == pygame.FINGERDOWN:
                mx = int(event.x*W)
                my = int(event.y*H)
            else:
                mx, my = event.pos

            pos = (mx,my)

            if state == "menu":
                if pygame.Rect(W//2-145,H//2+5,290,65).collidepoint(pos):
                    start_game()
                elif pygame.Rect(W//2-145,H//2+85,290,65).collidepoint(pos):
                    state = "birdshop"
                elif pygame.Rect(W//2-145,H//2+165,290,65).collidepoint(pos):
                    state = "eggshop"

            elif state == "birdshop":
                if pygame.Rect(15,H-75,140,55).collidepoint(pos):
                    state = "menu"
                else:
                    for i in range(8):
                        col=i%2
                        row=i//2
                        x=W//2+(col*2-1)*W//4
                        y=235+row*115
                        r=pygame.Rect(x-65,y+50,130,38)
                        if r.collidepoint(pos):
                            if i in owned_birds:
                                bird_id=i
                            elif coins>=100:
                                coins-=100
                                owned_birds.append(i)
                            save_data()

            elif state == "eggshop":
                if pygame.Rect(15,H-75,140,55).collidepoint(pos):
                    state="menu"
                elif pygame.Rect(W//2-130,H//2+175,260,65).collidepoint(pos):
                    if coins>=100:
                        coins-=100
                        available=[i for i in range(8)
                                   if i not in owned_birds]
                        if available:
                            new_bird=random.choice(available)
                            owned_birds.append(new_bird)
                            bird_id=new_bird
                            game_message="NEW BIRD UNLOCKED!"
                        else:
                            coins+=100
                            game_message="ALL BIRDS UNLOCKED!"
                        save_data()
                    else:
                        game_message="NOT ENOUGH COINS!"

            elif state == "power_shop":
                if pygame.Rect(15,H-75,140,55).collidepoint(pos):
                    state="menu"
                elif pygame.Rect(W//2-130,470,260,65).collidepoint(pos):
                    if coins>=500 and not power_owned:
                        coins-=500
                        power_owned=True
                        save_data()

            elif state == "game":
                jump()

            elif state == "pause":
                state="game"

            elif state == "over":
                if pygame.Rect(W//2-130,H//2+60,260,60).collidepoint(pos):
                    start_game()
                elif pygame.Rect(W//2-130,H//2+135,260,60).collidepoint(pos):
                    state="menu"

            elif state == "finished":
                state="menu"

    # DRAW SCREENS
    if state == "menu":
        draw_menu()

        button(pygame.Rect(W-155,H-75,140,55),PURPLE,"POWER",25)
        if pygame.Rect(W-155,H-75,140,55).collidepoint(
            pygame.mouse.get_pos()
        ) and pygame.mouse.get_pressed()[0]:
            state="power_shop"

    elif state == "birdshop":
        draw_bird_shop()

    elif state == "eggshop":
        draw_egg_shop()
        if game_message:
            text(game_message,W//2,H-125,YELLOW,small)
            game_message=""

    elif state == "power_shop":
        draw_power_shop()
        if power_owned:
            text("POWER OWNED!",W//2,555,GREEN)

    elif state == "game":
        background()

        bird_speed += 0.38*dt
        bird_y += bird_speed*dt

        if power_time > 0:
            power_time -= 1/60*dt

        speed = (4.2+round_no*0.09)*dt

        for p in pipes:
            p["x"]-=speed
            draw_pipe(p)

            bird_rect=pygame.Rect(
                bird_x-22,int(bird_y)-18,44,36
            )
            top_rect=pygame.Rect(
                p["x"]-7,0,99,p["gap"]-p["size"]//2
            )
            bottom_rect=pygame.Rect(
                p["x"]-7,p["gap"]+p["size"]//2,
                99,H-75
            )

            if not p["passed"] and p["x"]+85<bird_x:
                p["passed"]=True
                passed+=1
                score+=1
                coins+=1
                save_data()

                if passed>=target:
                    next_round()
                    break

            if power_time<=0:
                if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect):
                    game_over()

        pipes=[p for p in pipes if p["x"]>-110]

        if not pipes or pipes[-1]["x"]<W-260:
            add_pipe(W+50)

        if bird_y<15 or bird_y>H-95:
            if power_time<=0:
                game_over()
            else:
                bird_y=max(20,min(H-100,bird_y))
                bird_speed=0

        draw_bird(bird_x,bird_y,bird_id,frame)

        text("ROUND "+str(round_no)+"/30",W//2,35,YELLOW,big)
        text(str(passed)+" / "+str(target)+" PIPES",W//2,85)
        text("COINS: "+str(coins),W//2,125,YELLOW,small)

        if power_time>0:
            text("SHIELD: "+str(round(power_time,1))+"s",
                 W//2,165,PURPLE)

        # Pause button
        button(pygame.Rect(W-105,20,90,48),PURPLE,"II",32)

        if pygame.Rect(W-105,20,90,48).collidepoint(
            pygame.mouse.get_pos()
        ) and pygame.mouse.get_pressed()[0]:
            state="pause"

        # Activate purchased power
        if power_owned and power_time<=0:
            button(pygame.Rect(15,H-130,155,50),PURPLE,"SHIELD",26)
            if pygame.mouse.get_pressed()[0] and pygame.Rect(
                15,H-130,155,50
            ).collidepoint(pygame.mouse.get_pos()):
                power_time=10
                power_owned=False
                save_data()

    elif state=="pause":
        background()
        text("PAUSED",W//2,H//2-90,YELLOW,big)
        button(pygame.Rect(W//2-130,H//2,260,65),GREEN,"CONTINUE")
        button(pygame.Rect(W//2-130,H//2+80,260,65),RED,"MENU")

        if pygame.mouse.get_pressed()[0]:
            pos=pygame.mouse.get_pos()
            if pygame.Rect(W//2-130,H//2,260,65).collidepoint(pos):
                state="game"
            elif pygame.Rect(W//2-130,H//2+80,260,65).collidepoint(pos):
                state="menu"

    elif state=="over":
        background()
        text("GAME OVER",W//2,H//2-110,RED,big)
        text("ROUND: "+str(round_no),W//2,H//2-45)
        button(pygame.Rect(W//2-130,H//2+60,260,60),
               GREEN,"RESTART")
        button(pygame.Rect(W//2-130,H//2+135,260,60),
               PURPLE,"MAIN MENU")

    elif state=="finished":
        background()
        text("YOU ARE THE CHAMPION!",W//2,H//2-70,YELLOW,big)
        text("ALL 30 ROUNDS COMPLETED!",W//2,H//2)
        button(pygame.Rect(W//2-130,H//2+70,260,60),
               GREEN,"MAIN MENU")

    pygame.display.flip()

save_data()
pygame.quit()

