import cv2
import random
import math
import mediapipe as mp

from mediapipe.tasks.python import vision
from mediapipe.tasks.python import BaseOptions

# CAMERA

address = "http://192.168.1.4:8080/video"
cap = cv2.VideoCapture(address)

# MEDIAPIPE SETUP

options = vision.HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path="hand_landmarker.task"
    ),
    num_hands=1
)

landmarker = vision.HandLandmarker.create_from_options(options)

# SNAKE GAME VARIABLES
snake = [(300, 300)]
snake_length = 20
snake_direction = (0, 0)

food = (400, 300)
score = 0

while True:

    success, img = cap.read()

    if not success:
        print("Failed to get camera feed.")
        break

    # mirror camera (selfie mode)
    img = cv2.flip(img, 1)

    h, w, _ = img.shape

    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )

    result = landmarker.detect(mp_image)

    # DEBUG: hand detection count
    print("hands detected:", len(result.hand_landmarks) if result.hand_landmarks else 0)

    if result.hand_landmarks:

        hand = result.hand_landmarks[0]

        index_tip = hand[8]

        x = int(index_tip.x * w)
        y = int(index_tip.y * h)

        cv2.circle(img, (x, y), 12, (255, 0, 0), -1)

        dx = x - snake[0][0]
        dy = y - snake[0][1]

        distance = math.hypot(dx, dy)

        if distance > 0:
            snake_direction = (
                dx / distance * 10,
                dy / distance * 10
            )

    if snake_direction != (0, 0):

        new_head = (
            int(snake[0][0] + snake_direction[0]),
            int(snake[0][1] + snake_direction[1])
        )

        snake.insert(0, new_head)

        while len(snake) > snake_length:
            snake.pop()

    # FOOD COLLISION
    if math.hypot(
        snake[0][0] - food[0],
        snake[0][1] - food[1]
    ) < 20:

        food = (
            random.randint(50, w - 50),
            random.randint(50, h - 50)
        )

        snake_length += 10
        score += 1

    # DRAW FOOD
    cv2.circle(img, food, 10, (0, 0, 255), -1)

    # DRAW SNAKE
    for point in snake:
        cv2.circle(img, point, 8, (0, 255, 0), -1)

    # SCORE
    cv2.putText(
        img,
        f"Score: {score}",
        (10, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255, 255, 255),
        2
    )

    cv2.imshow("Hand Snake Game", img)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
#C:/Users/Afnan/AppData/Local/Python/pythoncore-3.14-64/python.exe game.py 
#run this game using  for my computer