import customtkinter as ctk
from tkinter import filedialog

class ActionsBar:
    def __init__(self, app):
        self.app = app
        self.frame = ctk.CTkFrame(self.app, fg_color="transparent")
        self.frame.pack(fill="x", padx=5, pady=2)
        self.close_page_button = None
        
        self.open_file_button = ctk.CTkButton(
            self.frame,
            text="Открыть файл (Ctrl+O)",
            width=130,
            height=30)
        self.open_file_button.pack(pady=2, side='left')
        
        self.create_new_file_button = ctk.CTkButton(
            self.frame,
            text="Создать новый файл (Ctrl+N)",
            width=130,
            height=30)
        self.create_new_file_button.pack(padx=5, pady=2, side='left')

    def create_page_action_buttons(self):
        self.close_page_button = ctk.CTkButton(
            self.frame,
            text="Закрыть страницу",
            fg_color="#dc143c",
            width=100,
            height=30)
        self.close_page_button.pack(padx=5, pady=2, side='right')
        
    def destroy_page_action_buttons(self):
        self.close_page_button.destroy()
        self.close_page_button = None
    
        
        

    
    
