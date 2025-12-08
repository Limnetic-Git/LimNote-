import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog
from main_page.python_highlighting import HighlightedText

theme_colors = {
    'text_editor_bg': "#1e1e1e",
    'text_editor_text_color': "#d4d4d4",
}

class TextEditor:
    def __init__(self, app, actions_bar):
        self.app = app
        
        self.actions_bar = actions_bar
        actions_bar.open_file_button.configure(command=self.open_file)
        actions_bar.create_new_file_button.configure(command=self.new_file)
        
        self.tabview = ctk.CTkTabview(self.app)
        self.tabview.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.actions_bar.create_page_action_buttons()
        self.actions_bar.close_page_button.configure(command=self.delete_tab)
        
        print(f"CustomTkinter version: {ctk.__version__}")
        
        self.editors = {}
        self.editors_paths = {}
        
        self.current_file_name = None
        
        self.status = ctk.CTkLabel(self.app, text="Готов", height=20)
        self.status.pack(fill="x")
        
        self.app.bind_all("<Control-s>", self.save)
        self.app.bind_all("<Control-o>", self.open_file)
        self.app.bind_all("<Control-n>", self.new_file)
        self.app.bind_all("<Control-q>", lambda e: self.destroy())
        self.app.bind_all("<BackSpace>", self.handle_backspace)  
        self.app.bind_all("<Control-BackSpace>", self.handle_ctrl_backspace) 
        
    def update_current_file_name(self):
        self.current_file_name = self.tabview.get()
        
        
    def delete_tab(self):
        self.update_current_file_name()
        self.tabview.delete(self.current_file_name)
        del self.editors[self.current_file_name]
        del self.editors_paths[self.current_file_name]
        
    def add_tab(self, file_name, file_path):
        self.tabview.add(file_name)
        
        self.editors_paths[file_name] = file_path
        self.editors[file_name] = HighlightedText(self.tabview.tab(file_name),
                            language=('csharp' if file_name.split('.')[-1] == 'cs' else 'python'),
                            wrap=tk.WORD,
                            font=("Consolas", 14),
                            undo=True,
                            bg=theme_colors['text_editor_bg'],
                            fg=theme_colors['text_editor_text_color'])
        text = self.editors[file_name]

        text.pack(fill="both", expand=True, padx=5, pady=5)
        text.bind("<KeyRelease>", self.update_status)
        text.bind("<ButtonRelease-1>", self.update_status) 
        text.bind("<Return>", self.handle_enter_key)
        
        self.app.bind_all("<Control-y>", lambda e: text.edit_redo())
        text.bind("<Tab>", self.indent_selection)
        text.bind('<Shift-ISO_Left_Tab>', self.unindent_selection)
        
    def handle_backspace(self, event=None):
        if not self.current_file_name:
            return
            
        editor = self.editors[self.current_file_name]
        cursor_pos = editor.index(tk.INSERT)
        
        line_num = int(cursor_pos.split('.')[0])
        cursor_col = int(cursor_pos.split('.')[1])

        if cursor_col == 0:
            return None
            
        if cursor_col >= 3:
            check_start = f"{line_num}.{cursor_col - 3}"
            last_four_chars = editor.get(check_start, cursor_pos)
            
            if last_four_chars == "   ": 
                editor.delete(check_start, cursor_pos)
                editor.edit_separator()
                return "break"
        return None
        
    def handle_ctrl_backspace(self, event=None):
        if not self.current_file_name:
            return
            
        editor = self.editors[self.current_file_name]
        cursor_pos = editor.index(tk.INSERT)
        
        line_start = editor.index(f"{cursor_pos} linestart")
        text_before_cursor = editor.get(line_start, cursor_pos)

        if not text_before_cursor.strip():
            delete_start = line_start
        else:
            pos = cursor_pos
            in_word = False
            
            while True:
                prev_pos = editor.index(f"{pos} - 1 char")
                if prev_pos == line_start:
                    delete_start = line_start
                    break
                char = editor.get(prev_pos, pos)
                
                if char.isspace():
                    if in_word:
                        delete_start = pos
                        break
                    pos = prev_pos
                else:
                    in_word = True
                    pos = prev_pos
            if not 'delete_start' in locals():
                delete_start = line_start
                
        if delete_start != cursor_pos:
            editor.delete(delete_start, cursor_pos)
            editor.edit_separator()
            return "break"
        
        return None
        
    def handle_enter_key(self, event=None):
        if not self.current_file_name:
            return
            
        editor = self.editors[self.current_file_name]
        current_pos = editor.index(tk.INSERT)
        current_line_num = int(current_pos.split('.')[0])
    
        current_line_start = f"{current_line_num}.0"
        current_line_end = f"{current_line_num}.end"
        current_line_text = editor.get(current_line_start, current_line_end)
        
        indent_level = 0
        for char in current_line_text:
            if char == ' ':
                indent_level += 1
            elif char == '\t':
                indent_level += 4
            else:
                break
        trimmed_line = current_line_text.strip()
        needs_extra_indent = False
        
        if trimmed_line.endswith(':') or trimmed_line.endswith('{'):
            if not trimmed_line.startswith('#'):
                needs_extra_indent = True
                
        editor.insert(tk.INSERT, "\n")
        if needs_extra_indent:
            indent_level += 4
        if indent_level > 0:
            spaces = " " * indent_level
            editor.insert(tk.INSERT, spaces)
        editor.edit_separator()
        return "break"
    
    def indent_selection(self, event=None):
        try:
            sel_start = self.editors[self.current_file_name].index("sel.first")
            sel_end = self.editors[self.current_file_name].index("sel.last")
            start_line = int(sel_start.split('.')[0])
            end_line = int(sel_end.split('.')[0])
            for line in range(start_line, end_line + 1):
                self.editors[self.current_file_name].insert(f"{line}.0", "    ")
            new_start = f"{start_line}.{int(sel_start.split('.')[1]) + 4}"
            new_end = f"{end_line}.{int(sel_end.split('.')[1]) + 4}"
            self.editors[self.current_file_name].tag_add("sel", new_start, new_end)
            
        except:
            self.editors[self.current_file_name].insert(tk.INSERT, "    ")
        self.editors[self.current_file_name].edit_separator()
        return "break"
    
    def unindent_selection(self, event=None):
        try:
            sel_start = self.editors[self.current_file_name].index("sel.first")
            sel_end = self.editors[self.current_file_name].index("sel.last")
            start_line = int(sel_start.split('.')[0])
            end_line = int(sel_end.split('.')[0])
            for line in range(start_line, end_line + 1):
                line_start = f"{line}.0"
                if self.editors[self.current_file_name].get(line_start, f"{line}.4") == "    ":
                    self.editors[self.current_file_name].delete(line_start, f"{line}.4")
            self.editors[self.current_file_name].tag_add("sel", sel_start, sel_end)
            
        except:
            cursor_pos = self.editors[self.current_file_name].index(tk.INSERT)
            line_start = self.editors[self.current_file_name].index(f"{cursor_pos} linestart")
            if self.editors[self.current_file_name].get(line_start, f"{line_start}+4c") == "    ":
                self.editors[self.current_file_name].delete(line_start, f"{line_start}+4c")
        self.editors[self.current_file_name].edit_separator()
        return "break"
    
    def update_status(self, e=None):
        self.update_current_file_name()
        
        pos = self.editors[self.current_file_name].index(tk.INSERT)
        self.status.configure(text=f"Строка: {pos}")
        self.editors[self.current_file_name].tag_configure("keyword", foreground="#569CD6", font=("Consolas", 14, "bold"))
        
    def save(self, e=None):
        self.update_current_file_name()
        text = self.editors[self.current_file_name].get("1.0", "end-1c")
        with open(self.editors_paths[self.current_file_name], "w", encoding="utf-8") as f:
            f.write(text)
        self.status.configure(text=f"Сохранено в {self.editors_paths[self.current_file_name]}")
    
    def open_file(self, file_path=None, e=None):
        if not file_path:
            file_path = filedialog.askopenfilename(
                title="Выберите файл",
                filetypes=[
                    ("Языки программирования", "*.json *.py *.cpp *.h *.cs"),
                    ("Текстовые файлы", "*.txt"),
                    ("Все файлы", "*.*")])
            
        file_name = file_path.split('/')[-1]
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                self.add_tab(file_name, file_path)
                self.editors[file_name].insert("1.0", f.read())
            self.update_status()
            self.status.configure(text=f"Загружено из {file_path}")
        except:
            self.status.configure(text="Файл не найден")
    
    def new_file(self, e=None):
        file_path = filedialog.asksaveasfilename(
            title="Создать файл",
            filetypes=[
                ("Языки программирования", "*.json *.py *.cpp *.h *.cs"),
                ("Текстовые файлы", "*.txt"),
                ("Все файлы", "*.*")
            ])
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("")  
            self.open_file(file_path)