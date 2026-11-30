import flet as ft

def main(page: ft.Page):
    page.title = "Web-Dijimon"
    page.add(ft.Text("¡Hola mundo desde Flet!", size=30))

ft.run(main)