from nicegui import ui


def home_page():

    ui.query('body').style(
        'background-color: blue;'
    )

    ui.label('ATLASGUARD AI')
    ui.label('Welcome to Home Page')
    