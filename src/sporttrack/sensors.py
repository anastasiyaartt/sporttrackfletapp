from plyer import accelerometer
import math
import time
import threading

class StepCounter:
    def __init__(self):
        self.steps = 0
        self.threshold = 12.0
        self.running = False

    def start_counter(self):
        """Запуск отслеживания шагов"""
        if not self.running:
            self.running = True
            threading.Thread(target=self._update_steps, daemon=True).start()

    def _update_steps(self):
        """Фоновое обновление шагов"""
        while self.running:
            try:
                if accelerometer.acceleration:
                    acc = accelerometer.acceleration
                    current = math.sqrt(acc[0]**2 + acc[1]**2 + acc[2]**2)
                    if current > self.threshold:
                        self.steps += 1
                time.sleep(0.1)
            except Exception as e:
                print(f"Ошибка датчика: {e}")
                break

    def get_steps(self) -> int:
        """Получение текущих шагов"""
        return self.steps

    def stop_counter(self):
        """Остановка отслеживания"""
        self.running = False