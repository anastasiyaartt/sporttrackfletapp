import flet as ft
from src.sporttrack import main as app_main

if __name__ == "__main__":
    ft.app(
        target=app_main,
        assets_dir="assets",
        view=ft.AppView.FLET_APP
    )