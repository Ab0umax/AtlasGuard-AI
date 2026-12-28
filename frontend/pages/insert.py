# from nicegui import ui

# ui.label("  Hello, World!")
# ui.textarea("This is a textarea. You can type multiple lines of text here.")
# ui.input("This is an input field. You can type a single line of text here.")
# ui.button("Click me to change the label", on_click=lambda: ui.set_value("label", "The label has been changed!"))
# ui.link("my photo", "https://www.youtube.com/watch?v=YJcsmwP9tJM&list=PLMi6KgK4_mk1xZc45zEBxlByLhpbJK2Uy&index=3")

# ui.button("Click me!", on_click=lambda: ui.notify("Fuck You!"))

# ui.markdown("## This is a markdown text\n"
#             "You can use **Markdown** to format your text.\n"
#             "You can also include [links](https://www.nicegui.io/) and images:\n"
#             "![NiceGUI Logo](https://www.nicegui.io/logo.png)")

# ui.chat_message("Fuck you! i hate that haka",
#                  name="(name,)", 
#                  avatar="https://robohash.org/ui")
# ui.mermaid('''
# graph TD;
#     A[Client] --> B[Load Balancer]
# ''')
# ui.mermaid('''
# graph LR;
#     A --> B;
#     A --> C;
# ''')


# ui.html('''
# <div style="background-color: red; padding: 20px;">
#     <h2>This is an HTML block</h2>
#     <p>You can include any HTML content here.</p>
# </div>
# ''')
# ui.run()

from nicegui import ui





text_input = ui.input(label="hi")

ui.button(
    "Click me to send value", on_click=lambda:   ui.notify(text_input.value))

ui.run()