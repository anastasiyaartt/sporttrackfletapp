import os
os.environ["FLET_DISABLE_CHAQUOPY"] = "0"

from datetime import datetime
import time
import threading
import flet as ft
import logging
from flet import ProgressBar
from src.sporttrack.database import init_db, add_workout, get_workouts, delete_workout
from src.sporttrack.sensors import StepCounter
logger = logging.getLogger(__name__)

def main(page: ft.Page):
    # Конфигурация страницы
    page.title = "Sport Tracker"
    page.theme_mode = ft.ThemeMode.DARK
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.padding = 20

    # Цветовая схема
    page.theme = ft.Theme(
        color_scheme=ft.ColorScheme(
            primary=ft.colors.ORANGE_400,
            secondary=ft.colors.YELLOW_ACCENT,
            background=ft.colors.BLACK26,
            on_background=ft.colors.GREY_600
        )
    )

    # Адаптивный дизайн
    is_mobile = page.platform in ["android", "ios"]
    page.window_width = 400 if is_mobile else 800
    page.window_height = 800 if is_mobile else 600

    # Инициализация компонентов
    step_counter = StepCounter()
    step_counter.start_counter()
    init_db()

    # Элементы интерфейса
    current_steps = ft.Text("Шаги сегодня: 0", size=24)
    daily_goal = ft.TextField(
        label="Цель шагов",
        value="10000",
        width=150,
        keyboard_type=ft.KeyboardType.NUMBER
    )

    workouts_list = ft.ListView(expand=True, spacing=10)
    progress_bar = ProgressBar(width=400, height=10, value=0)

    # SnackBar
    snack_bar = ft.SnackBar(
        content=ft.Text(""),
        duration=2000,
        bgcolor=ft.colors.GREEN_700
    )
    page.snack_bar = snack_bar

    # Диалог добавления тренировки
    workout_name = ft.TextField(label="Название тренировки")
    steps_input = ft.TextField(label="Шаги", keyboard_type=ft.KeyboardType.NUMBER)
    distance_input = ft.TextField(label="Дистанция (км)", keyboard_type=ft.KeyboardType.NUMBER)

    add_dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text("Новая тренировка"),
        content=ft.Column([workout_name, steps_input, distance_input], tight=True),
        actions=[
            ft.TextButton("Отмена", on_click=lambda e: close_dialog()),
            ft.TextButton("Сохранить", on_click=lambda e: save_workout())
        ]
    )
    page.overlay.append(add_dialog)

    def show_message(msg: str, is_error: bool = False):
        snack_bar.content.value = msg
        snack_bar.bgcolor = ft.colors.RED_700 if is_error else ft.colors.GREEN_700
        snack_bar.open = True
        page.update()

    def close_dialog():
        add_dialog.open = False
        page.update()

    def save_workout():
        try:
            # Проверка заполнения полей
            if not all([
                workout_name.value.strip(),
                steps_input.value.strip(),
                distance_input.value.strip()
            ]):
                show_message("Заполните все поля!", is_error=True)
                return

            # Проверка числовых значений
            try:
                steps = int(steps_input.value)
                distance = float(distance_input.value)
            except ValueError:
                show_message("Шаги и дистанция должны быть числами!", is_error=True)
                return

            # Сохранение тренировки
            success = add_workout(
                workout_name.value.strip(),
                steps,
                distance,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )

            if success:
                show_message("Тренировка сохранена!")
                close_dialog()
                page.update()
                update_workouts()
            else:
                show_message("Ошибка сохранения", is_error=True)

        except Exception as e:
            show_message(f"Ошибка: {str(e)}", is_error=True)
            logger.error(f"Ошибка сохранения: {e}")

    def update_progress():
        try:
            current_steps_value = step_counter.get_steps()
            current_steps.value = f"Шаги сегодня: {current_steps_value}"
            progress_bar.value = current_steps_value / int(daily_goal.value)
            page.update()
        except Exception as e:
            print(f"Ошибка обновления: {e}")

    def update_steps():
        while True:
            time.sleep(1)
            update_progress()

    def update_workouts():
        workouts_list.controls.clear()
        for workout in get_workouts():
            workouts_list.controls.append(
                ft.Card(
                    content=ft.Container(
                        content=ft.ListTile(
                            title=ft.Text(workout.name, weight=ft.FontWeight.BOLD),
                            subtitle=ft.Column([
                                ft.Text(f"Шаги: {workout.steps}"),
                                ft.Text(f"Дистанция: {workout.distance} км"),
                                ft.Text(f"Дата: {workout.date}")
                            ], spacing=5),
                            trailing=ft.IconButton(
                                icon=ft.icons.DELETE,
                                on_click=lambda e, wid=workout.id: delete_workout_action(wid)
                            )
                        ),
                        padding=10
                    )
                )
            )
        page.update()

    def delete_workout_action(workout_id: int):
        try:
            if delete_workout(workout_id):
                update_workouts()
                show_message("Тренировка удалена")
            else:
                show_message("Ошибка удаления", is_error=True)
        except Exception as e:
            show_message(f"Ошибка: {str(e)}", is_error=True)

    def show_add_dialog(e):
        workout_name.value = ""
        steps_input.value = ""
        distance_input.value = ""
        add_dialog.open = True
        page.update()

    # AppBar
    page.appbar = ft.AppBar(
        title=ft.Text("Трекер тренировок"),
        center_title=True,
        bgcolor=ft.colors.BLACK26
    )

    # Основной интерфейс
    page.add(
        ft.Column(
            [
                ft.Row([current_steps, daily_goal], alignment="spaceBetween"),
                progress_bar,
                ft.ElevatedButton(
                    "Добавить тренировку",
                    icon=ft.icons.ADD,
                    on_click=show_add_dialog
                ),
                ft.Divider(),
                ft.Text("История тренировок:", weight="bold"),
                workouts_list
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True
        )
    )

    # Запуск фоновых задач
    threading.Thread(target=update_steps, daemon=True).start()
    update_workouts()

if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets", view=ft.AppView.FLET_APP)