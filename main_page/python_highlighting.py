import tkinter as tk
import re

class HighlightedText(tk.Text):
    def __init__(self, *args, language='python', **kwargs):
        kwargs.setdefault('font', ('Consolas', 10))
        kwargs.setdefault('wrap', 'none')
        kwargs.setdefault('undo', True)
        
        super().__init__(*args, **kwargs)
        
        self.language = language
        self.setup_tags()
        self.setup_bindings()
        self.setup_patterns()
        
        self._last_text_hash = None
        self._highlight_job = None
        
        self.configure(
            bg='#2B2B2B',
            fg='#A9B7C6',
            insertbackground='white',
            selectbackground='#214283'
        )
    
    def setup_tags(self):
        """Настройка тегов для подсветки"""
        tags_config = {
            'keyword': {'foreground': '#CC7832', 'font': ('Consolas', 10, 'bold')},
            'string': {'foreground': '#6A8759'},
            'comment': {'foreground': '#808080', 'font': ('Consolas', 10, 'italic')},
            'multiline_comment': {'foreground': '#808080', 'font': ('Consolas', 10, 'italic')},
            'function': {'foreground': '#FFC66D'},
            'class': {'foreground': '#4EC9B0'},
            'number': {'foreground': '#6897BB'},
            'operator': {'foreground': '#A9B7C6'},
            'builtin': {'foreground': '#94558D'},
            'decorator': {'foreground': '#BBB529'},
            'punctuation': {'foreground': '#CCCCCC'},
            'namespace_keyword': {'foreground': '#CC7832', 'font': ('Consolas', 10, 'bold')},
            
            'type': {'foreground': '#4FC1FF'},
            'attribute': {'foreground': '#FF6EA9'},
            'access_modifier': {'foreground': '#C586C0', 'font': ('Consolas', 10, 'bold')},
            'xml_comment': {'foreground': '#57A64A', 'font': ('Consolas', 10, 'italic')},
        }
        
        for tag, config in tags_config.items():
            self.tag_configure(tag, **config)
    
    def setup_patterns(self):
        """Настройка регулярных выражений для выбранного языка"""
        if self.language == 'python':
            self._setup_python_patterns()
        elif self.language == 'csharp':
            self._setup_csharp_patterns()
        else:
            self._setup_python_patterns()
    
    def _setup_python_patterns(self):
        """Настройка паттернов для Python"""
        self.keywords = [
            'False', 'None', 'True', 'and', 'as', 'assert', 'async', 'await',
            'break', 'class', 'continue', 'def', 'del', 'elif', 'else', 'except',
            'finally', 'for', 'from', 'global', 'if', 'import', 'in', 'is',
            'lambda', 'nonlocal', 'not', 'or', 'pass', 'raise', 'return',
            'try', 'while', 'with', 'yield'
        ]
        
        self.namespace_keywords = ['import', 'from', 'as']
        
        self.builtins = [
            'abs', 'all', 'any', 'ascii', 'bin', 'bool', 'breakpoint', 'bytearray',
            'bytes', 'callable', 'chr', 'classmethod', 'compile', 'complex',
            'delattr', 'dict', 'dir', 'divmod', 'enumerate', 'eval', 'exec',
            'filter', 'float', 'format', 'frozenset', 'getattr', 'globals',
            'hasattr', 'hash', 'help', 'hex', 'id', 'input', 'int', 'isinstance',
            'issubclass', 'iter', 'len', 'list', 'locals', 'map', 'max', 'memoryview',
            'min', 'next', 'object', 'oct', 'open', 'ord', 'pow', 'print',
            'property', 'range', 'repr', 'reversed', 'round', 'set', 'setattr',
            'slice', 'sorted', 'staticmethod', 'str', 'sum', 'super', 'tuple',
            'type', 'vars', 'zip', '__import__'
        ]
        
        self.patterns = {
            'comment': re.compile(r'#.*'),
            'multiline_string': re.compile(r'(\'\'\'[\s\S]*?\'\'\'|\"\"\"[\s\S]*?\"\"\")'),
            'string': re.compile(r'(\'[^\'\\]*(?:\\.[^\'\\]*)*\'|"[^"\\]*(?:\\.[^"\\]*)*")'),
            'number': re.compile(r'\b(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?\b|\b0[xX][0-9a-fA-F]+\b|\b0[oO][0-7]+\b|\b0[bB][01]+\b'),
            'decorator': re.compile(r'^\s*@\w+', re.MULTILINE),
            'class': re.compile(r'\bclass\s+(\w+)'),
            'function': re.compile(r'\bdef\s+(\w+)\s*\(|\blambda\b'),
            'keyword': re.compile(r'\b(' + '|'.join(self.keywords) + r')\b'),
            'namespace_keyword': re.compile(r'\b(' + '|'.join(self.namespace_keywords) + r')\b'),
            'builtin': re.compile(r'\b(' + '|'.join(self.builtins) + r')\b'),
            'operator': re.compile(r'([\+\-\*/%=&|\^~<>!]=?|\*\*?|//?|<<?|>>?|:=|@|\.\.\.)'),
            'punctuation': re.compile(r'[{}[\](),.:;]'),
        }
        
        self.tag_order = [
            'multiline_string',
            'string',
            'comment',
            'decorator',
            'class',
            'function',
            'namespace_keyword',
            'keyword',
            'builtin',
            'number',
            'operator',
            'punctuation',
        ]
    
    def _setup_csharp_patterns(self):
        """Настройка паттернов для C#"""
        self.keywords = [
            'public', 'private', 'protected', 'internal', 'protected internal', 
            'private protected',
            'abstract', 'async', 'await', 'const', 'event', 'extern', 'in', 
            'out', 'override', 'readonly', 'sealed', 'static', 'unsafe', 
            'virtual', 'volatile',
            'if', 'else', 'switch', 'case', 'default', 'do', 'for', 'foreach', 
            'while', 'break', 'continue', 'goto', 'return', 'yield',
            'try', 'catch', 'finally', 'throw',
            'namespace', 'using', 'class', 'struct', 'enum', 'interface', 
            'record', 'delegate',
            'bool', 'byte', 'sbyte', 'char', 'decimal', 'double', 'float', 
            'int', 'uint', 'long', 'ulong', 'short', 'ushort', 'object', 
            'string', 'dynamic', 'var',
            'as', 'is', 'new', 'sizeof', 'stackalloc', 'typeof', 'nameof', 
            'default', 'delegate', 'unchecked', 'checked', 'lock', 'operator', 
            'params', 'ref', 'this', 'base', 'get', 'set', 'init', 'value', 
            'when', 'where', 'partial', 'global', 'notnull',
            'true', 'false', 'null'
        ]
        
        self.access_modifiers = [
            'public', 'private', 'protected', 'internal'
        ]
        
        self.builtins = [
            'Action', 'Func', 'Predicate', 'Comparer', 'Converter', 'EventHandler',
            'String', 'Int32', 'Int64', 'Double', 'Single', 'Decimal', 'Boolean',
            'Char', 'Byte', 'SByte', 'Int16', 'UInt16', 'UInt32', 'UInt64',
            'Object', 'Array', 'List', 'Dictionary', 'HashSet', 'Queue', 'Stack',
            'Tuple', 'ValueTuple', 'DateTime', 'TimeSpan', 'Guid', 'Math',
            'Console', 'Environment', 'GC', 'AppDomain', 'Assembly', 'Type',
            'Task', 'ValueTask', 'CancellationToken', 'Parallel', 'Thread',
            'File', 'Directory', 'Path', 'Stream', 'MemoryStream', 'StreamReader',
            'StreamWriter', 'XmlDocument', 'JsonSerializer'
        ]
        
        self.patterns = {
            'comment': re.compile(r'//.*'),
            'multiline_comment': re.compile(r'/\*[\s\S]*?\*/'),
            'xml_comment': re.compile(r'///.*'),
            'string': re.compile(r'@"[^"]*"|"[^"\\]*(?:\\.[^"\\]*)*"|\'[^\'\\]*(?:\\.[^\'\\]*)*\''),
            'interpolated_string': re.compile(r'\$@"[^"]*"|\$"[^"\\{]*(\{[^}]*\}[^"\\{]*)*"'),
            'number': re.compile(r'\b(?:\d+\.?\d*|\.\d+)(?:[fFdDmM]?|[eE][+-]?\d+[fFdDmM]?)?\b|\b0[xX][0-9a-fA-F]+[uUlL]?\b|\b0[bB][01]+[uUlL]?\b'),
            'attribute': re.compile(r'\[\s*[A-Za-z_][\w\.]*'),
            'class': re.compile(r'\b(class|struct|interface|record|enum)\s+(\w+)'),
            'function': re.compile(r'\b(?:public|private|protected|internal|static|virtual|override|abstract|async)?\s+(?:[\w<>\.]+\s+)?(\w+)\s*\('),
            'namespace': re.compile(r'\bnamespace\s+([\w\.]+)'),
            'namespace_keyword': re.compile(r'\busing\s'),
            'keyword': re.compile(r'\b(' + '|'.join(self.keywords) + r')\b'),
            'access_modifier': re.compile(r'\b(' + '|'.join(self.access_modifiers) + r')\b'),
            'type': re.compile(r'\b(' + '|'.join([
                'bool', 'byte', 'sbyte', 'char', 'decimal', 'double', 'float', 
                'int', 'uint', 'long', 'ulong', 'short', 'ushort', 'object', 
                'string', 'dynamic', 'var', 'void'
            ]) + r')\b'),
            'builtin': re.compile(r'\b(' + '|'.join(self.builtins) + r')\b'),
            'operator': re.compile(r'([\+\-\*/%=&|\^~<>!]=?|\*\*?|//?|<<?|>>?|=>|\.\.\.|\?\?\.?|\?\.|\?[:!])'),
            'punctuation': re.compile(r'[{}[\](),.;]'),
            'linq_keyword': re.compile(r'\b(from|where|select|group|into|orderby|join|let|in|on|equals|by|ascending|descending)\b'),
        }
        
        self.tag_order = [
            'xml_comment',
            'multiline_comment',
            'comment',
            'interpolated_string',
            'string',
            'attribute',
            'namespace_keyword',
            'access_modifier',
            'type',
            'class',
            'function',
            'linq_keyword',
            'keyword',
            'builtin',
            'number',
            'operator',
            'punctuation',
        ]
        
        if 'linq_keyword' not in self.tag_names():
            self.tag_configure('linq_keyword', foreground='#DCDCAA', font=('Consolas', 10, 'bold'))
        if 'namespace' not in self.tag_names():
            self.tag_configure('namespace', foreground='#4EC9B0')
        if 'interpolated_string' not in self.tag_names():
            self.tag_configure('interpolated_string', foreground='#6A8759')
    
    def setup_bindings(self):
        self.bind('<<Modified>>', self._on_modified)
        self.bind('<KeyRelease>', self._schedule_highlight)
    
    def _schedule_highlight(self, event=None):
        if self._highlight_job:
            self.after_cancel(self._highlight_job)
        self._highlight_job = self.after(150, self.highlight)
    
    def _on_modified(self, event=None):
        if self.edit_modified():
            self._schedule_highlight()
            self.edit_modified(False)
    
    def _clear_tags(self):
        for tag in self.tag_names():
            if tag not in ('sel',):
                self.tag_remove(tag, '1.0', tk.END)
    
    def highlight(self, full_refresh=False):
        try:
            current_text = self.get('1.0', tk.END)
            if not full_refresh:
                import hashlib
                current_hash = hashlib.md5(current_text.encode()).hexdigest()
                if current_hash == self._last_text_hash:
                    return
                self._last_text_hash = current_hash
            
            cursor_pos = self.index(tk.INSERT)
            scroll_pos = self.yview()
            selections = []
        
            try:
                sel_start = self.index(tk.SEL_FIRST)
                sel_end = self.index(tk.SEL_LAST)
                selections.append((sel_start, sel_end))
            except:
                pass
            
            self._clear_tags()
            self._apply_highlighting(current_text)
        
            self.mark_set(tk.INSERT, cursor_pos)
            self.yview_moveto(scroll_pos[0])
        
            for start, end in selections:
                self.tag_add('sel', start, end)
                
        except Exception as e:
            print(f"Highlight error: {e}")
    
    def _apply_highlighting(self, text):
        """Применение подсветки к тексту"""
        text_length = len(text)
        highlighted = [False] * text_length
        for tag_name in self.tag_order:
            if tag_name not in self.patterns:
                continue
            pattern = self.patterns[tag_name]

            if tag_name in ['multiline_string', 'multiline_comment']:
                for match in pattern.finditer(text):
                    start = match.start()
                    end = match.end()
                    
                    if not any(highlighted[start:end]):
                        actual_tag = 'string' if tag_name == 'multiline_string' else 'comment'
                        self._add_tag(start, end, actual_tag)
                        for i in range(start, end):
                            if i < len(highlighted):
                                highlighted[i] = True
                continue
            
            if tag_name == 'xml_comment':
                for match in pattern.finditer(text):
                    start = match.start()
                    end = match.end()
                    
                    if not any(highlighted[start:end]):
                        self._add_tag(start, end, 'xml_comment')
                        for i in range(start, end):
                            if i < len(highlighted):
                                highlighted[i] = True
                continue
            
            if tag_name == 'interpolated_string':
                for match in pattern.finditer(text):
                    start = match.start()
                    end = match.end()
                    
                    if not any(highlighted[start:end]):
                        self._add_tag(start, end, 'string')
                        for i in range(start, end):
                            if i < len(highlighted):
                                highlighted[i] = True
                continue
            
            for match in pattern.finditer(text):
                if match.groups():
                    for group_num in range(1, len(match.groups()) + 1):
                        if match.group(group_num):
                            start = match.start(group_num)
                            end = match.end(group_num)
                            break
                    else:
                        continue
                else:
                    start = match.start()
                    end = match.end()
                
                if start < text_length and end <= text_length:
                    if not any(highlighted[start:end]):
                        word = text[start:end]
                        if self.language == 'csharp':
                            if tag_name == 'keyword' and word in ['from', 'where', 'select', 'group', 'into', 'orderby', 'join', 'let', 'in', 'on', 'equals', 'by', 'ascending', 'descending']:
                                self._add_tag(start, end, 'linq_keyword')
                            elif tag_name == 'keyword' and word in self.access_modifiers:
                                self._add_tag(start, end, 'access_modifier')
                            elif tag_name == 'keyword' and word in ['bool', 'byte', 'sbyte', 'char', 'decimal', 'double', 'float', 'int', 'uint', 'long', 'ulong', 'short', 'ushort', 'object', 'string', 'dynamic', 'var', 'void']:
                                self._add_tag(start, end, 'type')
                            else:
                                self._add_tag(start, end, tag_name)
                        else:
                            if tag_name == 'keyword' and word in self.namespace_keywords:
                                self._add_tag(start, end, 'namespace_keyword')
                            else:
                                self._add_tag(start, end, tag_name)

                        for i in range(start, end):
                            if i < len(highlighted):
                                highlighted[i] = True
    
    def _add_tag(self, char_start, char_end, tag_name):
        """Добавление тега по позициям символов"""
        try:
            text_before = self.get('1.0', 'end-1c')
            lines_before_start = text_before[:char_start].split('\n')
            start_line = len(lines_before_start)
            start_col = len(lines_before_start[-1]) if lines_before_start else 0
            lines_before_end = text_before[:char_end].split('\n')
            end_line = len(lines_before_end)
            end_col = len(lines_before_end[-1]) if lines_before_end else 0
            
            start_idx = f"{start_line}.{start_col}"
            end_idx = f"{end_line}.{end_col}"
            
            self.tag_add(tag_name, start_idx, end_idx)
        except Exception as e:
            pass
    
    def change_language(self, language):
        """Изменение языка программирования"""
        supported_languages = ['python', 'csharp']
        
        if language not in supported_languages:
            print(f"Язык {language} пока что не поддерживается. Мб будет позже. Доступные языки: {supported_languages}")
            return False
            
        self.language = language
        self.setup_patterns()
        self.highlight(full_refresh=True)
        return True
    
    def set_theme(self, bg_color, fg_color, tags_colors):
        self.configure(bg=bg_color, fg=fg_color, insertbackground=fg_color)
        for tag, color in tags_colors.items():
            self.tag_configure(tag, foreground=color)
        self.highlight(full_refresh=True)

def create_highlighted_text(parent, file_path=None, **kwargs):
    if file_path:
        ext = file_path.lower().split('.')[-1]
        if ext in ['cs']:
            language = 'csharp'
        elif ext in ['py']:
            language = 'python'
        else:
            language = 'python'
    else:
        language = kwargs.get('language', 'python')
    
    return HighlightedText(parent, language=language, **kwargs)