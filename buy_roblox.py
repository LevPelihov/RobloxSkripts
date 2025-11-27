import pyautogui
import time
import numpy as np
import cv2
import math
import autoit
import random
import keyboard  # Добавляем модуль для работы с горячими клавишами

# Настройки
ITEM_IMAGES = ['item1.png', 'item2.png', 'item3.png', 'item4.png', 'item5.png', 'item6.png', 'item7.png']
TARGET_COLOR = (38, 238, 38)
SCROLL_DURATION = 20  # Смена направления каждые 15 секунд
SEARCH_INTERVAL = 0.03
CONFIDENCE = 0.9
SCROLL_INTERVAL = 0.1  # Интервал между прокрутками

# Глобальные переменные
templates = []
direction = -1  # Начальное направление: вниз
last_direction_change_time = time.time()  # Время последней смены направления
script_running = False  # Флаг работы скрипта

def create_optimized_images():
    """Создание оптимизированных изображений для поиска"""
    optimized_images = []
    for item_image in ITEM_IMAGES:
        img = cv2.imread(item_image, cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue
        _, optimized = cv2.threshold(img, 150, 255, cv2.THRESH_BINARY)
        optimized_images.append(optimized)
    return optimized_images

def fast_smooth_movement(start_x, start_y, end_x, end_y):
    """Быстрое плавное перемещение курсора"""
    distance = math.sqrt((end_x - start_x)**2 + (end_y - start_y)**2)
    
    if distance < 15:
        pyautogui.moveTo(end_x, end_y)
        return
    
    move_time = min(0.15, max(0.05, distance / 3000))
    num_points = max(3, min(8, int(distance / 50)))
    
    control_x1 = start_x + (end_x - start_x) * 0.3
    control_y1 = start_y + (end_y - start_y) * 0.3
    control_x2 = start_x + (end_x - start_x) * 0.7
    control_y2 = start_y + (end_y - start_y) * 0.7
    
    waypoints = []
    for t in np.linspace(0, 1, num_points):
        x = (1-t)**3 * start_x + 3*(1-t)**2*t * control_x1 + 3*(1-t)*t**2 * control_x2 + t**3 * end_x
        y = (1-t)**3 * start_y + 3*(1-t)**2*t * control_y1 + 3*(1-t)*t**2 * control_y2 + t**3 * end_y
        waypoints.append((x, y))
    
    for target_x, target_y in waypoints:
        pyautogui.moveTo(target_x, target_y, duration=move_time/len(waypoints))

def controlled_scroll(duration):
    """Прокрутка с правильной сменой направления"""
    global direction, last_direction_change_time, script_running
    
    start_time = time.time()
    print(f"Начало прокрутки: направление {'вниз' if direction < 0 else 'вверх'}")
    
    while time.time() - start_time < duration and script_running:
        current_time = time.time()
        
        # Проверяем, нужно ли сменить направление
        if current_time - last_direction_change_time > SCROLL_DURATION:
            direction *= -1
            last_direction_change_time = current_time
            print(f"Смена направления: {'вверх' if direction > 0 else 'вниз'}")
        
        wheel_direction = "down" if direction < 0 else "up"
        autoit.mouse_wheel(wheel_direction, 1)
        
        # Ждем SCROLL_INTERVAL, но не дольше, чем до конца сессии
        sleep_time = min(SCROLL_INTERVAL, start_time + duration - time.time())
        
        # Проверяем каждые 0.1 секунды, не остановлен ли скрипт
        while sleep_time > 0 and script_running:
            time.sleep(min(0.1, sleep_time))
            sleep_time -= 0.1

def search_for_item():
    """Поиск по всем шаблонам с выбором лучшего совпадения"""
    global script_running
    
    try:
        screenshot = np.array(pyautogui.screenshot())
        gray_screen = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
        
        best_val = 0
        best_loc = None
        best_size = None
        
        for template in templates:
            w, h = template.shape[::-1]
            res = cv2.matchTemplate(gray_screen, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(res)
            
            if max_val > best_val:
                best_val = max_val
                best_loc = max_loc
                best_size = (w, h)
        
        if best_val > CONFIDENCE:
            return (best_loc[0], best_loc[1], best_size[0], best_size[1])
                
    except Exception as e:
        print(f"Ошибка поиска: {str(e)}")
    
    return None

def find_color_button():
    """Поиск кнопки по цвету"""
    try:
        screenshot = np.array(pyautogui.screenshot())
        
        lower = np.array([TARGET_COLOR[0]-10, TARGET_COLOR[1]-10, TARGET_COLOR[2]-10])
        upper = np.array([TARGET_COLOR[0]+10, TARGET_COLOR[1]+10, TARGET_COLOR[2]+10])
        mask = cv2.inRange(screenshot, lower, upper)
        
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            largest = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest)
            return (x + w//2, y + h//2)
    except Exception as e:
        print(f"Ошибка поиска кнопки: {str(e)}")
    
    return None

def toggle_script():
    """Переключение состояния скрипта (запуск/остановка)"""
    global script_running
    script_running = not script_running
    status = "запущен" if script_running else "остановлен"
    print(f"\nСкрипт {status} (F2)")
    
    # Если скрипт запускается, сбрасываем время смены направления
    if script_running:
        global last_direction_change_time
        last_direction_change_time = time.time()

def main():
    global templates, direction, last_direction_change_time, script_running
    
    print("=== СКРИПТ С ГОРЯЧЕЙ КЛАВИШЕЙ F2 ===")
    print(f"Используем {len(ITEM_IMAGES)} изображений для поиска")
    print(f"Смена направления каждые {SCROLL_DURATION} секунд")
    print(f"Интервал прокрутки: {SCROLL_INTERVAL} сек")
    print("Нажмите F2 для запуска/остановки скрипта")
    print("Нажмите Ctrl+C для полного выхода")
    
    # Предварительная обработка изображений
    templates = create_optimized_images()
    if not templates:
        print("❌ Ошибка: не загружено изображений для поиска!")
        return
    
    # Регистрация горячей клавиши
    keyboard.add_hotkey('F2', toggle_script)
    
    # Инициализация глобальных переменных
    direction = -1  # Начальное направление: вниз
    last_direction_change_time = time.time()
    script_running = False  # Скрипт изначально остановлен
    
    try:
        while True:
            if script_running:
                # 1. Прокрутка
                print("\n" + "="*50)
                scroll_duration = 0.2
                controlled_scroll(scroll_duration)
                
                # 2. Поиск
                found_item = search_for_item()
                
                if found_item:
                    print(f"Найден объект: {found_item}")
                    
                    target_x = found_item[0] + found_item[2]//2
                    target_y = found_item[1] + found_item[3]//2
                    
                    # 3. Клик по объекту
                    autoit.mouse_click("left", target_x, target_y, 1)
                    time.sleep(0.2)
                    
                    # 4. Поиск и клик по кнопке
                    btn_pos = find_color_button()
                    if btn_pos:
                        print(f"Кнопка найдена: {btn_pos}")
                        for _ in range(4):
                            autoit.mouse_click("left", btn_pos[0], btn_pos[1], 1)
                            time.sleep(0.05)
                    else:
                        print("Кнопка не найдена")
                    
                    time.sleep(1.5)
                else:
                    print("Объект не найден. Продолжаем прокрутку...")
            else:
                # Если скрипт остановлен, делаем небольшую паузу
                time.sleep(0.1)
                
    except KeyboardInterrupt:
        print("\nСкрипт остановлен пользователем")
    finally:
        script_running = False
        print("Работа завершена")

if __name__ == "__main__":
    main()