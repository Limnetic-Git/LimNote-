
from main_page.text_editor import TextEditor
from main_page.actions_bar import ActionsBar
import customtkinter as ctk

if __name__ == "__main__":
    app = ctk.CTk()
    ctk.set_appearance_mode("dark")
    
    app.title("LimNote v1")
    app.geometry("800x600")
    
    
    actions_bar = ActionsBar(app)
    TextEditor(app, actions_bar)
    
    app.mainloop()