board = [
    [41, 42, 43, 44, 45, 46, 47, 48, 49, 50],
    [40, 39, 38, 37, 36, 35, 34, 33, 32, 31],
    [21, 22, 23, 24, 25, 26, 27, 28, 29, 30],
    [20, 19, 18, 17, 16, 15, 14, 13, 12, 11],
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
]

snakes = {16: 6, 47: 27, 37: 23}
ladders = {13: 29, 25: 45, 21: 39}

square_size = 100
player_position = 1
time_limit = 300  
start_time = 0
game_over = False
game_started = False
dice_value = 0
is_moving = False
target_position = 1

dice_icon_x, dice_icon_y = 850, 500
dice_icon_size = 90
restart_x, restart_y = 300, 400
exit_x, exit_y = 550, 350
circle_restart, circle_exit = 120, 200

mini_game_active = False
mini_game_won = False
mini_game_snakes = []
mini_game_snake_imgs = []
mini_game_player_x, mini_game_player_y = 0, 0
mini_game_score = 0
mini_game_target = 5  # Need to dodge 5 snakes
mini_game_time_limit = 20  # 20 seconds limit
mini_game_start_time = 0
mini_game_original_position = 1  # Stores position before mini-game
mini_game_lost = False  # Track if player lost the mini-game

def setup():
    global stickman, snake1, snake2, snake3, ladder1, ladder2, ladder3, white, dice, exit1, restart, happy, mini_game_snake_imgs, x_stickman, x_snake, x_ladder
    
    size(1000, 600)
    background(255)
    
    # Load all game images
    stickman = loadImage("stick man.png")
    snake1 = loadImage("snake1.png")
    snake2 = loadImage("snake2.png")
    snake3 = loadImage("snake3.png")
    ladder1 = loadImage("yum.png")
    ladder2 = loadImage("yum.png")
    ladder3 = loadImage("yum.png")
    white = loadImage("white.jpg")
    dice = loadImage("dice2.png")
    exit1 = loadImage("cross.png")
    restart = loadImage("restart.png")
    happy=loadImage("happy.png")
    

    mini_game_snake_imgs = [loadImage("snake1.png"), loadImage("snake2.png"), loadImage("snake3.png")]
    

    x_stickman, x_snake, x_ladder = 0, -200, -350

def draw():
    global game_over, player_position, is_moving, target_position, game_started, start_time, mini_game_active, mini_game_lost
    
    if mini_game_active:
        draw_mini_game()
        return
    
    if not game_started:
        draw_welcome_page()
        return

    if game_over:
        if mini_game_lost:
            display_game_over("Mini-Game Failed! Game Over")
        else:
            display_game_over("You Win!" if player_position >= 50 else "Time's up! Game Over")
        return


    
    elapsed_time = (millis() - start_time) / 1000
    if player_position >= 50:
        game_over = True
        return  
    elif elapsed_time >= time_limit:
        game_over = True
        return  
    else:
        display_time()

    # Gameplay
    if is_moving:
        move_player_step_by_step()
    else:
        draw_dice_icon()

    # Draw game elements
    image(white, 0, 500)
    image(white, 500, 500)
    draw_dice_icon()
    draw_board()
    display_score()
    display_time()
    draw_snakes_and_ladders()
    draw_player()
    display_dice_value()

def draw_welcome_page():
    global x_stickman, x_snake, x_ladder
    
    background(198, 82, 82)  # Pink background
    fill(0)
    textSize(32)
    textAlign(CENTER, CENTER)
    text("Welcome to Snakes and Ladders", width/2, height/2 - 100)
    text("STICKMAN EDITION", width/2, height/2 - 50)
    
    textSize(20)
    text("Press any key to start", width/2, height/2)
    
    # Instructions
    textSize(18)
    textAlign(LEFT)
    text("Instructions:", 100, 400)
    text("1. Click dice to move your stickman", 120, 430)
    text("2. Reach square 50 within 5 minutes", 120, 460)
    text("3. Avoid snakes - they send you back!", 120, 490)
    text("4. Climb ladders to advance faster", 120, 520)
    text("5. Land on multiples of 6 for a special challenge!", 120, 550)

    # Animated elements
    image(stickman, x_stickman, 300, 80, 80)
    image(snake3, x_snake, 290, 100, 100)
    image(ladder3, x_ladder, 300, 60, 100)
    
    # Update animation positions
    x_stickman = (x_stickman + 2) % (width + 100)
    x_snake = (x_snake + 2) % (width + 200)
    x_ladder = (x_ladder + 2) % (width + 300)

def draw_board():
    for row in range(len(board)):
        for col in range(len(board[row])):
            x = col * square_size
            y = row * square_size
            
            # Draw square
            fill(198, 82, 82)
            stroke(0)
            rect(x, y, square_size, square_size)
            
            # Draw number
            fill(0)
            textSize(16)
            textAlign(CENTER, CENTER)
            text(board[row][col], x + square_size/2, y + square_size/2)
            
            # Highlight special squares
            if board[row][col] % 6 == 0:
                fill(255, 255, 0, 100)
                rect(x, y, square_size, square_size)

def draw_mini_game():
    global mini_game_active, mini_game_won, mini_game_score, mini_game_snakes, player_position, game_over, mini_game_lost
    
    # Mini-game setup
    background(200, 230, 255)
    fill(0)
    textSize(28)
    textAlign(CENTER)
    text("DODGE THE SNAKES!", width/2, 40)
    textSize(20)
    text("Dodge " + str(mini_game_target) + " snakes to continue", width/2, 70)
    text("Score: " + str(mini_game_score) + "/" + str(mini_game_target), width/2, 100)
    
    # Timer
    elapsed = (millis() - mini_game_start_time)/1000
    remaining = max(0, mini_game_time_limit - elapsed)
    textSize(18)
    textAlign(LEFT)
    text("Time: " + str(int(remaining)) + "s", 20, 30)
    
    # Check for loss condition
    if remaining <= 0 and mini_game_score < mini_game_target:
        mini_game_active = False
        mini_game_lost = True
        game_over = True
        return
    
    # Player follows mouse - Larger stickman (80x80)
    stickman_size = 80
    mini_game_player_x = constrain(mouseX, 50, width-50)
    mini_game_player_y = constrain(mouseY, 100, height-50)
    image(stickman, mini_game_player_x-stickman_size/2, mini_game_player_y-stickman_size/2, stickman_size, stickman_size)
    
    # Update snakes
    for i in range(len(mini_game_snakes)-1, -1, -1):
        snake = mini_game_snakes[i]
        img = mini_game_snake_imgs[snake[4] % len(mini_game_snake_imgs)]
        if img is not None:
            # Draw larger snakes (1.5x original size)
            snake_size = snake[2] * 1.5
            image(img, snake[0], snake[1], snake_size, snake_size)
        
        snake[0] += snake[3]  # Move snake
        
        # Check if snake left screen
        if snake[0] < -snake_size:
            mini_game_snakes.pop(i)
            mini_game_score += 1
            if mini_game_score >= mini_game_target:
                mini_game_won = True
                mini_game_active = False
                player_position = mini_game_original_position
                return
        
        # Precise collision detection - rectangle overlap
        snake_rect = {
            'x1': snake[0],
            'y1': snake[1],
            'x2': snake[0] + snake_size,
            'y2': snake[1] + snake_size
        }
        stickman_rect = {
            'x1': mini_game_player_x - stickman_size/2,
            'y1': mini_game_player_y - stickman_size/2,
            'x2': mini_game_player_x + stickman_size/2,
            'y2': mini_game_player_y + stickman_size/2
        }
        
        # Check if rectangles overlap
        if (snake_rect['x1'] < stickman_rect['x2'] and
            snake_rect['x2'] > stickman_rect['x1'] and
            snake_rect['y1'] < stickman_rect['y2'] and
            snake_rect['y2'] > stickman_rect['y1']):
            mini_game_snakes.pop(i)
            mini_game_score = mini_game_score - 1
    
    # Add new snakes - larger and faster
    if frameCount % max(15, 40 - mini_game_score*2) == 0:
        add_mini_game_snake()

def add_mini_game_snake():
    y = random(150, height-150)
    speed = random(-8, -4)  # Faster snakes
    size = random(80, 120)  # Larger snakes
    snake_type = int(random(len(mini_game_snake_imgs)))
    mini_game_snakes.append([width, y, size, speed, snake_type])
def display_game_over(message):
    background(198, 82, 82)
    fill(0)
    textSize(32)
    textAlign(CENTER, CENTER)
    text(message, width/2, height/2 - 50)
    
    if message == "You Win!":
        image(happy, 330, 50, 300, 200)
    else:  # For lose screens
        image(snake3, 330, 50, 300, 200)  # Show snake image for lose
    
    textSize(20)
    text("Click green to restart or red to exit", width/2, height/2 + 50)
    image(restart, restart_x, restart_y, circle_restart, circle_restart)
    image(exit1, exit_x, exit_y, circle_exit, circle_exit)

def start_mini_game():
    global mini_game_active, mini_game_won, mini_game_score, mini_game_snakes, mini_game_player_x, mini_game_player_y, mini_game_start_time, mini_game_original_position
    
    mini_game_active = True
    mini_game_won = False
    mini_game_score = 0
    mini_game_snakes = []
    mini_game_original_position = player_position  # Store current position
    mini_game_player_x = constrain(mouseX, 50, width-50)
    mini_game_player_y = constrain(mouseY, 100, height-50)
    mini_game_start_time = millis()
    
    for _ in range(3):
        add_mini_game_snake()
        

def display_time():
    if game_started:
        elapsed = (millis() - start_time)/1000
        remaining = time_limit - elapsed
        fill(0)
        textSize(20)
        text("Time: " + str(int(remaining)) + "s", 430, 550)

def draw_dice_icon():
    image(dice, dice_icon_x, dice_icon_y, dice_icon_size, dice_icon_size)

def display_score():
    fill(0)
    textSize(20)
    text("Score: " + str(player_position), 100, 550)

def draw_snakes_and_ladders():
    image(snake1, 600, 70, 100, 180)
    image(snake2, 430, 320, 150, 180)
    image(snake3, 230, 100, 160, 180)
    image(ladder1, 740, 240, 100, 120)
    image(ladder2, 390, 55, 130, 210)
    image(ladder3, 50, 150, 100, 120)

def draw_player():
    x, y = get_square_position(player_position)
    image(stickman, x-40, y-40, 80, 80)

def get_square_position(square):
    for row in range(len(board)):
        for col in range(len(board[row])):
            if board[row][col] == square:
                return (col*square_size + square_size/2, row*square_size + square_size/2)
    return (0, 0)

def display_dice_value():
    fill(0)
    textSize(20)
    text("Dice: " + str(dice_value), 800, 550)

def roll_dice():
    return int(random(1, 7))

def mousePressed():
    global is_moving, dice_value, target_position
    
    if mini_game_active:
        return
    
    if not is_moving and dist(mouseX, mouseY, dice_icon_x+dice_icon_size/2, dice_icon_y+dice_icon_size/2) < dice_icon_size/2:
        dice_value = roll_dice()
        target_position = min(player_position + dice_value, 50)
        is_moving = True

    if game_over:
        if dist(mouseX, mouseY, restart_x+circle_restart/2, restart_y+circle_restart/2) < circle_restart/2:
            restart_game()
        elif dist(mouseX, mouseY, exit_x+circle_exit/2, exit_y+circle_exit/2) < circle_exit/2:
            exit()

def move_player_step_by_step():
    global player_position, is_moving, mini_game_active
    
    if player_position < target_position:
        player_position += 1
        redraw()
        delay(200)
    else:
        is_moving = False
        check_snakes_and_ladders()
        
        if player_position % 6 == 0 and player_position != 0:
            start_mini_game()
        else:
            redraw()

def check_snakes_and_ladders():
    global player_position
    if player_position in snakes:
        player_position = snakes[player_position]
    elif player_position in ladders:
        player_position = ladders[player_position]

def keyPressed():
    global game_started, start_time
    
    if not game_started:
        game_started = True
        start_time = millis()

def restart_game():
    global player_position, game_over, start_time, dice_value, is_moving, target_position, game_started, mini_game_active, mini_game_lost
    
    player_position = 1
    game_over = False
    game_started = True
    start_time = millis()
    dice_value = 0
    is_moving = False
    target_position = 1
    mini_game_active = False
    mini_game_lost = False  # Reset the mini-game lost flag when restarting
    redraw()
