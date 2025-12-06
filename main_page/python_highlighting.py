import tkinter as tk
import re
import json
import os
import hashlib

class SyntaxConfig:
    """Класс для загрузки конфигурации подсветки"""
    
    @staticmethod
    def load_config(config_path=None):
        """Загрузка конфигурации из JSON файла"""
        if config_path is None:
            config_path = 'syntax_config.json'
            
        if not os.path.exists(config_path):
            print('Config not finded... Using default config')
            default_config = {
                "themes": {
                    "dark": {
                        "bg": "#2B2B2B",
                        "fg": "#A9B7C6",
                        "insert_bg": "white",
                        "select_bg": "#214283"
                    }
                },
                "languages": {
                    "python": {
                        "patterns": {},
                        "tag_order": []
                    }
                },
                "tags": {
                    "default": {}
                }
            }
            return default_config
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {
                "themes": {
                    "dark": {
                        "bg": "#2B2B2B",
                        "fg": "#A9B7C6",
                        "insert_bg": "white",
                        "select_bg": "#214283"
                    }
                },
                "languages": {
                    "python": {
                        "patterns": {},
                        "tag_order": []
                    }
                },
                "tags": {
                    "default": {}
                }
            }

class HighlightedText(tk.Text):
    def __init__(self, parent, language='python', theme='dark', **kwargs):
        kwargs['font'] = kwargs.get('font', ('Consolas', 10))
        kwargs['wrap'] = kwargs.get('wrap', 'none')
        kwargs['undo'] = kwargs.get('undo', True)
        
        super().__init__(parent, **kwargs)
        
        self.language = language
        self.theme = theme
        self.config_manager = SyntaxConfig()
        self._config = self.config_manager.load_config()
        self._setup_theme()
        self._setup_tags()
        self._setup_patterns()
        self._last_text_hash = None
        self._highlight_job = None
        self._setup_bindings()
    
    def _setup_theme(self):
        """Настройка темы редактора"""
        themes = self._config.get('themes', {})
        theme_config = themes.get(self.theme, themes.get('dark', {
            "bg": "#2B2B2B",
            "fg": "#A9B7C6",
            "insert_bg": "white",
            "select_bg": "#214283"
        }))
        
        self.configure(
            bg=theme_config['bg'],
            fg=theme_config['fg'],
            insertbackground=theme_config['insert_bg'],
            selectbackground=theme_config['select_bg']
        )
    
    def _setup_tags(self):
        """Настройка тегов для подсветки"""
        tags_config = self._config.get('tags', {}).get('default', {})
        
        for tag, config in tags_config.items():
            font_config = ()
            if 'font' in config:
                font_parts = config['font']
                if isinstance(font_parts, list):
                    font_config = tuple(font_parts)
                else:
                    font_config = font_parts

            tag_config = {}
            if 'foreground' in config:
                tag_config['foreground'] = config['foreground']
            if font_config:
                tag_config['font'] = font_config
            self.tag_configure(tag, **tag_config)
    
    def _setup_patterns(self):
        """Настройка паттернов для выбранного языка"""
        languages = self._config.get('languages', {})
        lang_config = languages.get(self.language, languages.get('python', {}))
        
        self.patterns = {}
        self.tag_order = lang_config.get('tag_order', [])
        
        patterns_config = lang_config.get('patterns', {})
        for tag_name, pattern_info in patterns_config.items():
            regex_str = pattern_info.get('regex', '')
            flags_list = pattern_info.get('flags', [])
            
            if regex_str:
                flags = 0
                for flag_name in flags_list:
                    if hasattr(re, flag_name):
                        flags |= getattr(re, flag_name)
                
                try:
                    self.patterns[tag_name] = re.compile(regex_str, flags)
                except:
                    print(f"Ошибка в регулярном выражении для {tag_name}")
                    continue
    
    def _setup_bindings(self):
        """Настройка привязок клавиш"""
        self.bind('<KeyRelease>', self._schedule_highlight)
        self.bind('<<Modified>>', self._on_modified)
    
    def _schedule_highlight(self, event=None):
        """Планирование обновления подсветки"""
        if self._highlight_job:
            self.after_cancel(self._highlight_job)
        self._highlight_job = self.after(100, self.highlight)
    
    def _on_modified(self, event=None):
        """Обработка события изменения текста"""
        if self.edit_modified():
            self._schedule_highlight()
            self.edit_modified(False)
    
    def _clear_tags(self):
        """Очистка всех тегов подсветки"""
        for tag in self.tag_names():
            if tag not in ('sel',):
                self.tag_remove(tag, '1.0', tk.END)
    
    def highlight(self):
        """Основная функция подсветки"""
        try:
            current_text = self.get('1.0', tk.END)
            current_hash = hashlib.md5(current_text.encode()).hexdigest()
            if current_hash == self._last_text_hash:
                return
            self._last_text_hash = current_hash
            
            cursor_pos = self.index(tk.INSERT)
            scroll_pos = self.yview()

            try:
                sel_start = self.index(tk.SEL_FIRST)
                sel_end = self.index(tk.SEL_LAST)
                has_selection = True
            except:
                has_selection = False

            self._clear_tags()
            self._apply_highlighting(current_text)
            self.mark_set(tk.INSERT, cursor_pos)
            self.yview_moveto(scroll_pos[0])

            if has_selection:
                self.tag_add('sel', sel_start, sel_end)
                
        except Exception as e:
            print(f"Ошибка при подсветке: {e}")
    
    def _apply_highlighting(self, text):
        """Применение подсветки к тексту"""
        text_length = len(text)
        for tag_name in self.tag_order:
            if tag_name not in self.patterns:
                continue
                
            pattern = self.patterns[tag_name]
            is_multiline = any(x in tag_name for x in ['multiline', 'string'])
            
            if is_multiline:
                for match in pattern.finditer(text):
                    start = match.start()
                    end = match.end()
                    self._add_tag(start, end, tag_name if tag_name != 'multiline_string' else 'string')

        for tag_name in self.tag_order:
            if tag_name not in self.patterns:
                continue
                
            pattern = self.patterns[tag_name]
            if any(x in tag_name for x in ['multiline', 'string']):
                continue
            
            for match in pattern.finditer(text):
                start = match.start()
                end = match.end()
                
                if start >= text_length or end > text_length:
                    continue
                
                self._add_tag(start, end, tag_name)
    
    def _add_tag(self, char_start, char_end, tag_name):
        """Добавление тега по позициям символов"""
        try:
            text_before = self.get('1.0', 'end-1c')
            if char_start >= len(text_before):
                return
            
            lines_before_start = text_before[:char_start].split('\n')
            start_line = len(lines_before_start)
            start_col = len(lines_before_start[-1]) if lines_before_start else 0
            
            lines_before_end = text_before[:char_end].split('\n')
            end_line = len(lines_before_end)
            end_col = len(lines_before_end[-1]) if lines_before_end else 0

            start_idx = f"{start_line}.{start_col}"
            end_idx = f"{end_line}.{end_col}"
            
            self.tag_add(tag_name, start_idx, end_idx)
        except:
            pass 
    
    def change_language(self, language):
        """Изменение языка программирования"""
        languages = self._config.get('languages', {})
        
        if language in languages:
            self.language = language
            self._setup_patterns()
            self.highlight()
            return True
        
        print(f"Язык {language} не найден в конфигурации")
        return False
    
    def set_text(self, text):
        """Установка текста"""
        self.delete('1.0', tk.END)
        self.insert('1.0', text)
        self.highlight()




