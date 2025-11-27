import keyboard
import time
import random

print("Через 5 секунд начнётся переключитесь в окно роблокса!")
time.sleep(5)

def walk():
 directions = ['w', 'a', 's', 'd']
 direction = random.choice(directions)
 keyboard.press(direction)
 time.sleep(random.uniform(1.0, 2.5))
 keyboard.release(direction)
 time.sleep(0.1)

def jump(): 
 keyboard.press('space')
 time.sleep(0.1)
 keyboard.release('space')
 time.sleep(0.1)

def chat_normal():
 messages = ["Я бегаю, прыгаю", "Я робот", "Я афк", "Бип-Бип"]
 message = random.choice(messages)
 keyboard.press_and_release('slash')
 time.sleep(0.5)
 keyboard.write(message)
 time.sleep(0.2)
 keyboard.press_and_release('enter')
 time.sleep(0.2)

last_chat_time = time.time()
chat_interval = random.uniform(180, 300)

actions = [walk, jump]

while True:
    random.choice(actions)()
    if time.time() - last_chat_time >= chat_interval:
     chat_normal()
     last_chat_time = time.time()
     chat_interval = random.uniform(180, 300)
     time.sleep(random.uniform(1, 2))