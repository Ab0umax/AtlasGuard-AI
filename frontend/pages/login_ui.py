from pathlib import Path
import sys
from nicegui import ui

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CURRENT_DIR.parent.parent
for p in (str(CURRENT_DIR), str(PROJECT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import log_in
import home_ui
import events


@ui.page('/')
def login_page():
    #GB
    ui.query('body').style('background-color: #F3F5F8;' \
    'width: 100%; height: 100vh;' \
    ' display: flex; justify-content: center;' \
    ' align-items: center;')
    #login_card
    with ui.card().classes('w-full max-w-md mx-auto mt-8').style('background-color: #FFFFFF;' \
        ' border-radius: 12px;' \
        'box-shadow:' \
        ' 0 4px 6px rgba(0, 0, 0, 0.1);' \
        'width: 400px; height: 400px;' \
        'gap: 10px;' \
        'align-items: center;' \
        'padding: 28px;' \
        'display: flex; flex-direction: column; align-items: center; ' 
    ):
        ui.label('ATLASGUARD AI').style('font-size: 28px;'\
                                        'font-weight: bold;'\
                                        'color: #0F2537;padding-bottom:  0px;' \
                                        'margin-bottom: 0px;' \
                                        'gap: 0px;' \
                                        'text-align: center;')
        ui.label('Official Access').style('font-size: 13px;'\
                                        'color: #5A6B7C;' \
                                        'margin-top: -10px;' \
                                        'text-align: center;')
        ui.separator().style('margin: 8px;')
        with ui.column().classes('w-full gap-1'):
            ui.label('User Serial Number').style(
                'font-size: 15px; font-weight: bold; color: #0F2537;' \
                'margin-bottom: 0px;' \
                'padding-bottom: 0px;' \
            )
            serial_input = ui.input(label='Serial number',
            placeholder="Enter serial number",
            password=False).style(
                'height: 42px;'\
                'width: 100%;'\
                'color:  #B91C1C;' \
                'font-size: 18px;' \
                'border-radius: 8px;' \
                'margin-bottom: 22px;' \
                )
        with ui.column().classes('w-full gap-1'):
            ui.label('Access Code').style(
                'font-size: 15px; font-weight: bold; color: #0F2537;'
            )
            password_input = ui.input(label='Access Code',
                    placeholder="Enter your access code",
                    password=True).style(
                        'height: 42px;'\
                        'width: 100%;'\
                        'color:  #B91C1C;' \
                        'font-size: 18px;' \
                        'border-radius: 8px;' \
                        'margin-bottom: 22px;' \
                        )
        def handle_login():
            serial_value =(serial_input.value or '').upper().strip()
            password_value = (password_input.value or '').strip()
            
            if not serial_value or not password_value:
                ui.notify('Please enter both serial number and access code.', type='warning')
                return
            try:
                next_page=log_in.login_user(serial_value, password_value)
                if next_page:
                    ui.notify('Login successful!', type='positive')
                    ui.navigate.to('/home')
                else:
                    ui.notify('Login failed. Please check your credentials.', type='negative')
                    ui.navigate.to('/home2')
            except Exception as e:
                print(f"An error occurred during login: {e}")
                ui.notify('An error occurred during login. Please try again later.', type='negative').style('background-color: #B91C1C; color: white; radius: 8px;')
        ui.button('Sign In', on_click=lambda: handle_login()).classes('w-full text-white').style(
                'background-color: #1B4D7E; height: 44px; border-radius: 8px; font-weight: bold;'
        )  
@ui.page('/home')
def home_page():
    home_ui.home_page()
@ui.page('/home2')
def home_page2():
    events.home_page2()
ui.run(title='AtlasGuard AI/Login Page')