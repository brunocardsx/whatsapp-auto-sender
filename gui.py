#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import json
import sys
from pathlib import Path
from datetime import datetime
from processador import processar_arquivo, detectar_nicho
from whatsapp_bot import WhatsAppBot

class ModernButton(tk.Button):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.config(
            relief=tk.FLAT,
            borderwidth=0,
            cursor="hand2",
            font=("Segoe UI", 10, "bold")
        )
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.original_bg = kwargs.get('bg', '#3498db')
        self.hover_bg = self.get_hover_color()
    
    def on_enter(self, e):
        self['background'] = self.hover_bg
    
    def on_leave(self, e):
        self['background'] = self.original_bg
    
    def get_hover_color(self):
        colors = {
            '#27ae60': '#2ecc71',
            '#3498db': '#5dade2',
            '#e74c3c': '#ec7063',
            '#95a5a6': '#bdc3c7',
            '#2c3e50': '#34495e',
            '#9b59b6': '#bb6bd9',
            '#f39c12': '#f5b041',
            '#16a085': '#1abc9c'
        }
        return colors.get(self.original_bg, self.original_bg)

class WhatsAppBotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("WhatsApp Bot Pro • Dark Mode")
        self.root.geometry("1000x650")
        self.root.minsize(900, 600)
        self.root.resizable(True, True)
        
        # Dark mode colors
        self.colors = {
            'bg': '#0d1117',
            'bg_secondary': '#161b22',
            'bg_tertiary': '#21262d',
            'card': '#1c2128',
            'card_hover': '#2d333b',
            'text': '#c9d1d9',
            'text_secondary': '#8b949e',
            'accent_blue': '#58a6ff',
            'accent_green': '#3fb950',
            'accent_red': '#f85149',
            'accent_purple': '#bc8cff',
            'accent_orange': '#ffa657',
            'accent_cyan': '#39c5cf',
            'border': '#30363d',
            'hover': '#388bfd20'
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        self.arquivo_selecionado = None
        self.bot_rodando = False
        self.bot_thread = None
        self.bot_instance = None  # Guarda instância do bot
        
        # Mensagens padrão
        self.msg_com_site = """Oi, tudo bem?

Sou Bruno, especialista em sites para {nicho}. 

Visitei o site de vocês e percebi algumas oportunidades de melhorar a experiência dos visitantes e atrair mais clientes.

Preparei algumas sugestões rápidas. Quer que eu compartilhe? É sem compromisso!

Abraço,
Bruno Cardoso"""
        
        self.msg_sem_site = """Oi, tudo bem?

Sou Bruno, crio sites para {nicho}.

Estava procurando profissionais na região e encontrei vocês no Google Maps.

Notei que vocês não têm site ainda. Muitos clientes hoje pesquisam online antes de decidir onde ir/comprar, e isso pode estar custando vendas.

Posso te mostrar como um site simples poderia trazer mais clientes? É rápido e sem compromisso.

Abraço,
Bruno Cardoso"""
        
        self.setup_styles()
        self.setup_ui()
        self.carregar_historicos()
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Notebook
        style.configure('Dark.TNotebook', 
                       background=self.colors['bg_secondary'],
                       borderwidth=0,
                       tabmargins=[10, 10, 10, 0])
        
        style.configure('Dark.TNotebook.Tab',
                       background=self.colors['bg_tertiary'],
                       foreground=self.colors['text_secondary'],
                       padding=[25, 12],
                       borderwidth=0,
                       font=('Segoe UI', 10, 'bold'))
        
        style.map('Dark.TNotebook.Tab',
                 background=[('selected', self.colors['card'])],
                 foreground=[('selected', self.colors['accent_blue'])],
                 expand=[('selected', [1, 1, 1, 0])])
        
        # Combobox
        style.configure('Dark.TCombobox',
                       fieldbackground=self.colors['bg_tertiary'],
                       background=self.colors['bg_tertiary'],
                       foreground=self.colors['text'],
                       arrowcolor=self.colors['text'],
                       borderwidth=1,
                       relief=tk.FLAT)
        
        # Treeview
        style.configure('Dark.Treeview',
                       background=self.colors['card'],
                       foreground=self.colors['text'],
                       fieldbackground=self.colors['card'],
                       borderwidth=0,
                       font=('Segoe UI', 9))
        
        style.configure('Dark.Treeview.Heading',
                       background=self.colors['bg_tertiary'],
                       foreground=self.colors['accent_blue'],
                       borderwidth=0,
                       font=('Segoe UI', 10, 'bold'))
        
        style.map('Dark.Treeview',
                 background=[('selected', self.colors['accent_blue'])],
                 foreground=[('selected', self.colors['bg'])])
    
    def create_gradient_header(self, parent):
        """Header compacto"""
        header = tk.Frame(parent, bg=self.colors['bg_secondary'], height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        # Linha neon no topo
        neon_top = tk.Frame(header, bg=self.colors['accent_blue'], height=2)
        neon_top.pack(fill=tk.X)
        
        content = tk.Frame(header, bg=self.colors['bg_secondary'])
        content.pack(expand=True, fill=tk.BOTH, padx=20)
        
        # Logo e título compacto
        left_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        left_frame.pack(side=tk.LEFT, pady=10)
        
        # Ícone menor
        tk.Label(
            left_frame,
            text="🤖",
            font=("Segoe UI Emoji", 24),
            bg=self.colors['bg_secondary']
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        # Título
        title_frame = tk.Frame(left_frame, bg=self.colors['bg_secondary'])
        title_frame.pack(side=tk.LEFT)
        
        tk.Label(
            title_frame,
            text="WhatsApp Bot Pro",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text']
        ).pack(anchor=tk.W)
        
        tk.Label(
            title_frame,
            text="v2.0 Dark Edition",
            font=("Segoe UI", 8),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_secondary']
        ).pack(anchor=tk.W)
        
        # Status compacto
        right_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        right_frame.pack(side=tk.RIGHT, pady=10)
        
        led_canvas = tk.Canvas(right_frame, width=8, height=8, bg=self.colors['bg_secondary'], highlightthickness=0)
        led_canvas.pack(side=tk.LEFT, padx=(0, 6))
        led_canvas.create_oval(1, 1, 7, 7, fill=self.colors['accent_green'], outline=self.colors['accent_green'])
        
        tk.Label(
            right_frame,
            text="Online",
            font=("Segoe UI", 9, "bold"),
            bg=self.colors['bg_secondary'],
            fg=self.colors['accent_green']
        ).pack(side=tk.LEFT)
        
        return header
    
    def setup_ui(self):
        # Header
        self.create_gradient_header(self.root)
        
        # Container principal
        container = tk.Frame(self.root, bg=self.colors['bg'])
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # Notebook
        self.notebook = ttk.Notebook(container, style='Dark.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Abas
        self.tab_enviar = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(self.tab_enviar, text="  📤  Enviar Mensagens  ")
        self.setup_tab_enviar()
        
        self.tab_logs = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(self.tab_logs, text="  📊  Dashboard  ")
        self.setup_tab_logs()
        
        self.tab_mensagens = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(self.tab_mensagens, text="  ✉️  Mensagens  ")
        self.setup_tab_mensagens()
        
        self.tab_config = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(self.tab_config, text="  ⚙️  Configurações  ")
        self.setup_tab_config()
    
    def create_neon_card(self, parent, accent_color=None):
        """Card com borda neon"""
        if not accent_color:
            accent_color = self.colors['border']
        
        # Container com borda
        border_frame = tk.Frame(parent, bg=accent_color, bd=0)
        border_frame.pack(fill=tk.X, pady=10)
        
        # Card interno
        card = tk.Frame(border_frame, bg=self.colors['card'], bd=0)
        card.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        return card
    
    def create_stat_card(self, parent, icon, title, value, color):
        """Card de estatística compacto"""
        card_border = tk.Frame(parent, bg=color)
        card_border.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        card = tk.Frame(card_border, bg=self.colors['card'])
        card.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Ícone menor
        icon_label = tk.Label(
            card,
            text=icon,
            font=("Segoe UI Emoji", 24),
            bg=self.colors['card'],
            fg=color
        )
        icon_label.pack(pady=(10, 5))
        
        # Valor
        value_label = tk.Label(
            card,
            text=value,
            font=("Segoe UI", 18, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        )
        value_label.pack()
        
        # Título
        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 8),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        ).pack(pady=(2, 10))
        
        return value_label
    
    def setup_tab_enviar(self):
        # Card 1: Seleção de arquivo
        card1 = self.create_neon_card(self.tab_enviar, self.colors['accent_blue'])
        
        header1 = tk.Frame(card1, bg=self.colors['card'])
        header1.pack(fill=tk.X, padx=15, pady=(12, 8))
        
        tk.Label(
            header1,
            text="📁  Arquivo de Dados",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT)
        
        tk.Label(
            header1,
            text="JSON/CSV",
            font=("Segoe UI", 8),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        ).pack(side=tk.RIGHT)
        
        file_frame = tk.Frame(card1, bg=self.colors['card'])
        file_frame.pack(fill=tk.X, padx=15, pady=(0, 12))
        
        self.label_arquivo = tk.Label(
            file_frame,
            text="Nenhum arquivo selecionado",
            font=("Segoe UI", 9),
            bg=self.colors['card'],
            fg=self.colors['text_secondary'],
            anchor=tk.W
        )
        self.label_arquivo.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        ModernButton(
            file_frame,
            text="📂 Selecionar",
            command=self.selecionar_arquivo,
            bg=self.colors['accent_blue'],
            fg=self.colors['bg'],
            padx=20,
            pady=8,
            font=("Segoe UI", 9, "bold")
        ).pack(side=tk.RIGHT)
        
        # Card 2: Stats (4 cards inline)
        stats_container = tk.Frame(self.tab_enviar, bg=self.colors['bg'])
        stats_container.pack(fill=tk.X, pady=10)
        
        self.stat_cards = []
        stats_data = [
            ("🎯", "Nicho", "N/A", self.colors['accent_blue']),
            ("📦", "Total", "0", self.colors['accent_purple']),
            ("✅", "Com Site", "0", self.colors['accent_green']),
            ("❌", "Sem Site", "0", self.colors['accent_red'])
        ]
        
        for icon, title, value, color in stats_data:
            value_label = self.create_stat_card(stats_container, icon, title, value, color)
            self.stat_cards.append(value_label)
        
        # Card 3: Configurações compacto
        card3 = self.create_neon_card(self.tab_enviar, self.colors['accent_purple'])
        
        header3 = tk.Frame(card3, bg=self.colors['card'])
        header3.pack(fill=tk.X, padx=15, pady=(10, 8))
        
        tk.Label(
            header3,
            text="⚙️  Configurações",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack()
        
        config_container = tk.Frame(card3, bg=self.colors['card'])
        config_container.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        # Nicho
        nicho_box = tk.Frame(config_container, bg=self.colors['bg_tertiary'])
        nicho_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(
            nicho_box,
            text="🎯 Nicho",
            font=("Segoe UI", 9, "bold"),
            bg=self.colors['bg_tertiary'],
            fg=self.colors['text']
        ).pack(anchor=tk.W, padx=10, pady=(8, 3))
        
        self.nicho_var = tk.StringVar(value="auto")
        nicho_combo = ttk.Combobox(
            nicho_box,
            textvariable=self.nicho_var,
            values=["auto", "arquitetos", "contadores", "advogados", "médicos", "dentistas", "restaurantes", "academias", "clínicas", "pet shops", "✏️ customizado"],
            font=("Segoe UI", 9),
            style='Dark.TCombobox'
        )
        nicho_combo.pack(fill=tk.X, padx=10, pady=(0, 8))
        nicho_combo.bind("<<ComboboxSelected>>", self.on_nicho_changed)
        
        # Limite
        limite_box = tk.Frame(config_container, bg=self.colors['bg_tertiary'])
        limite_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        tk.Label(
            limite_box,
            text="📊 Limite",
            font=("Segoe UI", 9, "bold"),
            bg=self.colors['bg_tertiary'],
            fg=self.colors['text']
        ).pack(anchor=tk.W, padx=10, pady=(8, 3))
        
        self.limite_var = tk.IntVar(value=80)
        limite_frame = tk.Frame(limite_box, bg=self.colors['bg_tertiary'])
        limite_frame.pack(fill=tk.X, padx=10, pady=(0, 8))
        
        tk.Spinbox(
            limite_frame,
            from_=10,
            to=200,
            textvariable=self.limite_var,
            font=("Segoe UI", 9),
            bg=self.colors['card'],
            fg=self.colors['text'],
            buttonbackground=self.colors['bg_tertiary'],
            relief=tk.FLAT,
            bd=0,
            width=12
        ).pack(fill=tk.X)
        
        # Card 4: Botões compactos
        card4 = tk.Frame(self.tab_enviar, bg=self.colors['bg'])
        card4.pack(fill=tk.X, pady=8)
        
        buttons_frame = tk.Frame(card4, bg=self.colors['bg'])
        buttons_frame.pack()
        
        self.btn_iniciar = ModernButton(
            buttons_frame,
            text="🚀 INICIAR",
            command=self.iniciar_bot,
            bg=self.colors['accent_green'],
            fg=self.colors['bg'],
            padx=40,
            pady=10,
            font=("Segoe UI", 10, "bold"),
            state=tk.DISABLED
        )
        self.btn_iniciar.pack(side=tk.LEFT, padx=5)
        
        self.btn_parar = ModernButton(
            buttons_frame,
            text="⏹️ PARAR",
            command=self.parar_bot,
            bg=self.colors['accent_red'],
            fg=self.colors['bg'],
            padx=40,
            pady=10,
            font=("Segoe UI", 10, "bold"),
            state=tk.DISABLED
        )
        self.btn_parar.pack(side=tk.LEFT, padx=5)
        
        ModernButton(
            buttons_frame,
            text="🔧 Fechar Chrome",
            command=self.fechar_chrome,
            bg=self.colors['accent_orange'],
            fg=self.colors['bg'],
            padx=25,
            pady=10,
            font=("Segoe UI", 9, "bold")
        ).pack(side=tk.LEFT, padx=5)
        
        # Card 5: Console com mais espaço
        card5 = self.create_neon_card(self.tab_enviar, self.colors['accent_cyan'])
        
        header5 = tk.Frame(card5, bg=self.colors['card'])
        header5.pack(fill=tk.X, padx=15, pady=(10, 6))
        
        tk.Label(
            header5,
            text="📟 Console",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT)
        
        tk.Label(
            header5,
            text="logs em tempo real",
            font=("Segoe UI", 8),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        ).pack(side=tk.RIGHT)
        
        console_container = tk.Frame(card5, bg=self.colors['card'])
        console_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        self.console = scrolledtext.ScrolledText(
            console_container,
            font=("Consolas", 9),
            bg='#0a0e14',
            fg='#00ff41',
            insertbackground='#00ff41',
            relief=tk.FLAT,
            bd=0,
            height=15,
            wrap=tk.WORD
        )
        self.console.pack(fill=tk.BOTH, expand=True)
        self.console_log("✨ Sistema pronto\n")
    
    def setup_tab_logs(self):
        # Dashboard cards
        dashboard_container = tk.Frame(self.tab_logs, bg=self.colors['bg'])
        dashboard_container.pack(fill=tk.X, pady=(0, 15))
        
        self.dashboard_cards = []
        dashboard_data = [
            ("📬", "Enviados", "0", self.colors['accent_green']),
            ("❌", "Erros", "0", self.colors['accent_red']),
            ("📊", "Taxa Sucesso", "0%", self.colors['accent_blue']),
            ("📋", "Total", "0", self.colors['accent_purple'])
        ]
        
        for icon, title, value, color in dashboard_data:
            value_label = self.create_stat_card(dashboard_container, icon, title, value, color)
            self.dashboard_cards.append(value_label)
        
        # Card de filtros
        card_filtro = self.create_neon_card(self.tab_logs, self.colors['accent_orange'])
        
        filter_header = tk.Frame(card_filtro, bg=self.colors['card'])
        filter_header.pack(fill=tk.X, padx=25, pady=(20, 15))
        
        tk.Label(
            filter_header,
            text="🔍  Filtros",
            font=("Segoe UI", 13, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT)
        
        filter_content = tk.Frame(card_filtro, bg=self.colors['card'])
        filter_content.pack(fill=tk.X, padx=25, pady=(0, 20))
        
        tk.Label(
            filter_content,
            text="Nicho:",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.log_nicho_var = tk.StringVar(value="todos")
        self.log_nicho_combo = ttk.Combobox(
            filter_content,
            textvariable=self.log_nicho_var,
            values=["todos"],
            state="readonly",
            font=("Segoe UI", 10),
            width=20,
            style='Dark.TCombobox'
        )
        self.log_nicho_combo.pack(side=tk.LEFT, padx=5)
        self.log_nicho_combo.bind("<<ComboboxSelected>>", lambda e: self.atualizar_logs())
        
        ModernButton(
            filter_content,
            text="🔄  Atualizar",
            command=self.atualizar_logs,
            bg=self.colors['accent_orange'],
            fg=self.colors['bg'],
            padx=25,
            pady=10
        ).pack(side=tk.LEFT, padx=15)
        
        # Card de histórico
        card_hist = self.create_neon_card(self.tab_logs, self.colors['accent_cyan'])
        
        hist_header = tk.Frame(card_hist, bg=self.colors['card'])
        hist_header.pack(fill=tk.X, padx=25, pady=(20, 10))
        
        tk.Label(
            hist_header,
            text="📋  Histórico de Envios",
            font=("Segoe UI", 13, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT)
        
        tk.Label(
            hist_header,
            text="Últimos 500 registros",
            font=("Segoe UI", 9),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        ).pack(side=tk.RIGHT)
        
        tree_container = tk.Frame(card_hist, bg=self.colors['card'])
        tree_container.pack(fill=tk.BOTH, expand=True, padx=25, pady=(0, 20))
        
        scrollbar = ttk.Scrollbar(tree_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree_historico = ttk.Treeview(
            tree_container,
            columns=("nome", "telefone", "data", "status"),
            show="headings",
            yscrollcommand=scrollbar.set,
            height=12,
            style='Dark.Treeview'
        )
        self.tree_historico.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tree_historico.yview)
        
        self.tree_historico.heading("nome", text="Nome do Contato")
        self.tree_historico.heading("telefone", text="Telefone")
        self.tree_historico.heading("data", text="Data e Hora")
        self.tree_historico.heading("status", text="Status")
        
        self.tree_historico.column("nome", width=400)
        self.tree_historico.column("telefone", width=150)
        self.tree_historico.column("data", width=180)
        self.tree_historico.column("status", width=120)
    
    def setup_tab_mensagens(self):
        # Card mensagem SEM site
        card1 = self.create_neon_card(self.tab_mensagens, self.colors['accent_red'])
        
        header1 = tk.Frame(card1, bg=self.colors['card'])
        header1.pack(fill=tk.X, padx=25, pady=(20, 10))
        
        tk.Label(
            header1,
            text="❌  Mensagem para Clientes SEM Site",
            font=("Segoe UI", 13, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT)
        
        tk.Label(
            header1,
            text="{nicho} será substituído automaticamente",
            font=("Segoe UI", 9),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        ).pack(side=tk.RIGHT)
        
        text_frame1 = tk.Frame(card1, bg=self.colors['card'])
        text_frame1.pack(fill=tk.BOTH, expand=True, padx=25, pady=(0, 20))
        
        self.text_sem_site = scrolledtext.ScrolledText(
            text_frame1,
            font=("Segoe UI", 10),
            bg=self.colors['bg_tertiary'],
            fg=self.colors['text'],
            insertbackground=self.colors['accent_red'],
            relief=tk.FLAT,
            bd=0,
            height=10,
            wrap=tk.WORD
        )
        self.text_sem_site.pack(fill=tk.BOTH, expand=True)
        self.text_sem_site.insert("1.0", self.msg_sem_site)
        
        # Card mensagem COM site
        card2 = self.create_neon_card(self.tab_mensagens, self.colors['accent_green'])
        
        header2 = tk.Frame(card2, bg=self.colors['card'])
        header2.pack(fill=tk.X, padx=25, pady=(20, 10))
        
        tk.Label(
            header2,
            text="✅  Mensagem para Clientes COM Site",
            font=("Segoe UI", 13, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT)
        
        tk.Label(
            header2,
            text="{nicho} será substituído automaticamente",
            font=("Segoe UI", 9),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        ).pack(side=tk.RIGHT)
        
        text_frame2 = tk.Frame(card2, bg=self.colors['card'])
        text_frame2.pack(fill=tk.BOTH, expand=True, padx=25, pady=(0, 20))
        
        self.text_com_site = scrolledtext.ScrolledText(
            text_frame2,
            font=("Segoe UI", 10),
            bg=self.colors['bg_tertiary'],
            fg=self.colors['text'],
            insertbackground=self.colors['accent_green'],
            relief=tk.FLAT,
            bd=0,
            height=10,
            wrap=tk.WORD
        )
        self.text_com_site.pack(fill=tk.BOTH, expand=True)
        self.text_com_site.insert("1.0", self.msg_com_site)
        
        # Botões de ação
        buttons_frame = tk.Frame(self.tab_mensagens, bg=self.colors['bg'])
        buttons_frame.pack(pady=15)
        
        ModernButton(
            buttons_frame,
            text="💾  Salvar Mensagens",
            command=self.salvar_mensagens,
            bg=self.colors['accent_blue'],
            fg=self.colors['bg'],
            padx=30,
            pady=12
        ).pack(side=tk.LEFT, padx=5)
        
        ModernButton(
            buttons_frame,
            text="🔄  Restaurar Padrão",
            command=self.restaurar_mensagens_padrao,
            bg=self.colors['accent_orange'],
            fg=self.colors['bg'],
            padx=30,
            pady=12
        ).pack(side=tk.LEFT, padx=5)
        
        ModernButton(
            buttons_frame,
            text="👁️  Preview",
            command=self.preview_mensagens,
            bg=self.colors['accent_purple'],
            fg=self.colors['bg'],
            padx=30,
            pady=12
        ).pack(side=tk.LEFT, padx=5)
    
    def salvar_mensagens(self):
        self.msg_sem_site = self.text_sem_site.get("1.0", tk.END).strip()
        self.msg_com_site = self.text_com_site.get("1.0", tk.END).strip()
        
        # Salva em arquivo JSON
        config = {
            "msg_sem_site": self.msg_sem_site,
            "msg_com_site": self.msg_com_site
        }
        
        Path("config").mkdir(exist_ok=True)
        with open("config/mensagens.json", "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        messagebox.showinfo("Sucesso", "✅ Mensagens salvas com sucesso!")
        self.console_log("💾 Mensagens personalizadas salvas\n")
    
    def restaurar_mensagens_padrao(self):
        if messagebox.askyesno("Confirmar", "Restaurar mensagens padrão?"):
            # Mensagens padrão originais
            default_sem = """Oi, tudo bem?

Sou Bruno, crio sites para {nicho}.

Estava procurando profissionais na região e encontrei vocês no Google Maps.

Notei que vocês não têm site ainda. Muitos clientes hoje pesquisam online antes de decidir onde ir/comprar, e isso pode estar custando vendas.

Posso te mostrar como um site simples poderia trazer mais clientes? É rápido e sem compromisso.

Abraço,
Bruno Cardoso"""
            
            default_com = """Oi, tudo bem?

Sou Bruno, especialista em sites para {nicho}. 

Visitei o site de vocês e percebi algumas oportunidades de melhorar a experiência dos visitantes e atrair mais clientes.

Preparei algumas sugestões rápidas. Quer que eu compartilhe? É sem compromisso!

Abraço,
Bruno Cardoso"""
            
            self.text_sem_site.delete("1.0", tk.END)
            self.text_sem_site.insert("1.0", default_sem)
            
            self.text_com_site.delete("1.0", tk.END)
            self.text_com_site.insert("1.0", default_com)
            
            self.msg_sem_site = default_sem
            self.msg_com_site = default_com
            
            messagebox.showinfo("Sucesso", "✅ Mensagens restauradas!")
    
    def preview_mensagens(self):
        nicho_exemplo = self.nicho_var.get() if self.nicho_var.get() != "auto" else "arquitetos"
        
        preview_window = tk.Toplevel(self.root)
        preview_window.title("Preview das Mensagens")
        preview_window.geometry("600x700")
        preview_window.configure(bg=self.colors['bg'])
        
        # Header
        header = tk.Frame(preview_window, bg=self.colors['card'])
        header.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Label(
            header,
            text="👁️  Preview das Mensagens",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack(pady=15)
        
        # Preview SEM site
        frame1 = tk.Frame(preview_window, bg=self.colors['card'])
        frame1.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
        
        tk.Label(
            frame1,
            text="❌  SEM Site",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['card'],
            fg=self.colors['accent_red']
        ).pack(anchor=tk.W, padx=15, pady=(15, 5))
        
        msg_sem = self.text_sem_site.get("1.0", tk.END).strip().replace("{nicho}", nicho_exemplo)
        
        tk.Label(
            frame1,
            text=msg_sem,
            font=("Segoe UI", 10),
            bg=self.colors['bg_tertiary'],
            fg=self.colors['text'],
            justify=tk.LEFT,
            wraplength=500
        ).pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Preview COM site
        frame2 = tk.Frame(preview_window, bg=self.colors['card'])
        frame2.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        tk.Label(
            frame2,
            text="✅  COM Site",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['card'],
            fg=self.colors['accent_green']
        ).pack(anchor=tk.W, padx=15, pady=(15, 5))
        
        msg_com = self.text_com_site.get("1.0", tk.END).strip().replace("{nicho}", nicho_exemplo)
        
        tk.Label(
            frame2,
            text=msg_com,
            font=("Segoe UI", 10),
            bg=self.colors['bg_tertiary'],
            fg=self.colors['text'],
            justify=tk.LEFT,
            wraplength=500
        ).pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Botão fechar
        ModernButton(
            preview_window,
            text="Fechar",
            command=preview_window.destroy,
            bg=self.colors['accent_blue'],
            fg=self.colors['bg'],
            padx=40,
            pady=10
        ).pack(pady=10)
    
    def setup_tab_config(self):
        # Card timing
        card1 = self.create_neon_card(self.tab_config, self.colors['accent_blue'])
        
        header1 = tk.Frame(card1, bg=self.colors['card'])
        header1.pack(fill=tk.X, padx=25, pady=(20, 15))
        
        tk.Label(
            header1,
            text="⏱️  Configurações de Timing",
            font=("Segoe UI", 13, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack()
        
        configs = [
            ("Delay entre mensagens:", 25, 15, 60, "segundos"),
            ("Pausa a cada:", 20, 10, 50, "mensagens"),
            ("Duração da pausa:", 5, 1, 15, "minutos")
        ]
        
        self.delay_var = tk.IntVar(value=25)
        self.pausa_intervalo_var = tk.IntVar(value=20)
        self.pausa_duracao_var = tk.IntVar(value=5)
        variables = [self.delay_var, self.pausa_intervalo_var, self.pausa_duracao_var]
        
        for i, (label, default, min_val, max_val, unit) in enumerate(configs):
            item_box = tk.Frame(card1, bg=self.colors['bg_tertiary'])
            item_box.pack(fill=tk.X, padx=25, pady=8)
            
            label_frame = tk.Frame(item_box, bg=self.colors['bg_tertiary'])
            label_frame.pack(fill=tk.X, padx=15, pady=12)
            
            tk.Label(
                label_frame,
                text=label,
                font=("Segoe UI", 10),
                bg=self.colors['bg_tertiary'],
                fg=self.colors['text']
            ).pack(side=tk.LEFT)
            
            value_frame = tk.Frame(label_frame, bg=self.colors['bg_tertiary'])
            value_frame.pack(side=tk.RIGHT)
            
            tk.Spinbox(
                value_frame,
                from_=min_val,
                to=max_val,
                textvariable=variables[i],
                font=("Segoe UI", 10),
                width=8,
                bg=self.colors['card'],
                fg=self.colors['text'],
                relief=tk.FLAT,
                bd=0
            ).pack(side=tk.LEFT, padx=(0, 5))
            
            tk.Label(
                value_frame,
                text=unit,
                font=("Segoe UI", 9),
                bg=self.colors['bg_tertiary'],
                fg=self.colors['text_secondary']
            ).pack(side=tk.LEFT)
        
        tk.Frame(card1, bg=self.colors['card'], height=20).pack()
        
        # Card segurança
        card2 = self.create_neon_card(self.tab_config, self.colors['accent_red'])
        
        header2 = tk.Frame(card2, bg=self.colors['card'])
        header2.pack(fill=tk.X, padx=25, pady=(20, 15))
        
        tk.Label(
            header2,
            text="🔒  Recomendações de Segurança",
            font=("Segoe UI", 13, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack()
        
        tips = [
            ("⚠️", "Não envie mais de 80-100 mensagens por dia"),
            ("⏸️", "Faça pausas regulares durante o envio"),
            ("📱", "Mantenha o WhatsApp Web sempre conectado"),
            ("🔐", "Escaneie o QR Code apenas no primeiro uso"),
            ("⏱️", "Aguarde 24-48h se receber bloqueio temporário")
        ]
        
        for icon, tip in tips:
            tip_frame = tk.Frame(card2, bg=self.colors['card'])
            tip_frame.pack(fill=tk.X, padx=25, pady=5)
            
            tk.Label(
                tip_frame,
                text=icon,
                font=("Segoe UI Emoji", 14),
                bg=self.colors['card'],
                fg=self.colors['accent_red']
            ).pack(side=tk.LEFT, padx=(0, 10))
            
            tk.Label(
                tip_frame,
                text=tip,
                font=("Segoe UI", 10),
                bg=self.colors['card'],
                fg=self.colors['text_secondary'],
                anchor=tk.W
            ).pack(side=tk.LEFT, fill=tk.X)
        
        tk.Frame(card2, bg=self.colors['card'], height=20).pack()
        
        # Card sobre
        card3 = self.create_neon_card(self.tab_config, self.colors['accent_purple'])
        
        sobre_content = tk.Frame(card3, bg=self.colors['card'])
        sobre_content.pack(expand=True, pady=40)
        
        tk.Label(
            sobre_content,
            text="🤖",
            font=("Segoe UI Emoji", 48),
            bg=self.colors['card']
        ).pack(pady=(0, 15))
        
        tk.Label(
            sobre_content,
            text="WhatsApp Bot Pro",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        ).pack()
        
        tk.Label(
            sobre_content,
            text="v2.0 Dark Edition",
            font=("Segoe UI", 11),
            bg=self.colors['card'],
            fg=self.colors['accent_purple']
        ).pack(pady=5)
        
        tk.Label(
            sobre_content,
            text="Sistema Escalável de Prospecção Automatizada",
            font=("Segoe UI", 10),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        ).pack(pady=15)
        
        tk.Label(
            sobre_content,
            text="Desenvolvido por Bruno Cardoso • 2025",
            font=("Segoe UI", 9),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        ).pack()
    
    def on_nicho_changed(self, event=None):
        """Abre dialog para nicho customizado"""
        if self.nicho_var.get() == "✏️ customizado":
            custom_window = tk.Toplevel(self.root)
            custom_window.title("Nicho Customizado")
            custom_window.geometry("400x200")
            custom_window.configure(bg=self.colors['bg'])
            custom_window.transient(self.root)
            custom_window.grab_set()
            
            tk.Label(
                custom_window,
                text="Digite o nicho customizado:",
                font=("Segoe UI", 12, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text']
            ).pack(pady=20)
            
            entry_frame = tk.Frame(custom_window, bg=self.colors['card'])
            entry_frame.pack(fill=tk.X, padx=30, pady=10)
            
            custom_entry = tk.Entry(
                entry_frame,
                font=("Segoe UI", 11),
                bg=self.colors['bg_tertiary'],
                fg=self.colors['text'],
                relief=tk.FLAT,
                bd=0
            )
            custom_entry.pack(fill=tk.X, padx=15, pady=15)
            custom_entry.focus()
            
            def salvar_custom():
                valor = custom_entry.get().strip()
                if valor:
                    self.nicho_var.set(valor)
                    custom_window.destroy()
                else:
                    messagebox.showwarning("Atenção", "Digite um nicho válido!")
            
            def cancelar():
                self.nicho_var.set("auto")
                custom_window.destroy()
            
            btn_frame = tk.Frame(custom_window, bg=self.colors['bg'])
            btn_frame.pack(pady=10)
            
            ModernButton(
                btn_frame,
                text="✓ Salvar",
                command=salvar_custom,
                bg=self.colors['accent_green'],
                fg=self.colors['bg'],
                padx=30,
                pady=10
            ).pack(side=tk.LEFT, padx=5)
            
            ModernButton(
                btn_frame,
                text="✕ Cancelar",
                command=cancelar,
                bg=self.colors['accent_red'],
                fg=self.colors['bg'],
                padx=30,
                pady=10
            ).pack(side=tk.LEFT, padx=5)
            
            custom_entry.bind("<Return>", lambda e: salvar_custom())
    
    def selecionar_arquivo(self):
        arquivo = filedialog.askopenfilename(
            title="Selecionar arquivo de dados",
            filetypes=[
                ("Arquivos JSON", "*.json"),
                ("Arquivos CSV", "*.csv"),
                ("Todos os arquivos", "*.*")
            ]
        )
        
        if arquivo:
            self.arquivo_selecionado = arquivo
            nome = Path(arquivo).name
            self.label_arquivo.config(text=f"✅  {nome}", fg=self.colors['accent_green'])
            self.btn_iniciar.config(state=tk.NORMAL)
            self.processar_arquivo_info()
    
    def processar_arquivo_info(self):
        try:
            com_site, sem_site = processar_arquivo(self.arquivo_selecionado)
            
            with open(self.arquivo_selecionado, 'r', encoding='utf-8') as f:
                dados = json.load(f) if self.arquivo_selecionado.endswith('.json') else []
            
            nicho = detectar_nicho(dados)
            total = len(com_site) + len(sem_site)
            
            self.stat_cards[0].config(text=nicho.title())
            self.stat_cards[1].config(text=str(total))
            self.stat_cards[2].config(text=str(len(com_site)))
            self.stat_cards[3].config(text=str(len(sem_site)))
            
            if self.nicho_var.get() == "auto":
                self.nicho_var.set(nicho)
            
            self.console_log(f"✅ Processado • {nicho} • {total} contatos\n")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro:\n{str(e)}")
            self.console_log(f"❌ Erro: {str(e)}\n")
    
    def iniciar_bot(self):
        if not self.arquivo_selecionado:
            messagebox.showwarning("Atenção", "Selecione um arquivo!")
            return
        
        self.bot_rodando = True
        self.btn_iniciar.config(state=tk.DISABLED)
        self.btn_parar.config(state=tk.NORMAL)
        
        self.console_log("\n" + "="*70 + "\n")
        self.console_log("🚀 INICIANDO...\n")
        self.console_log("="*70 + "\n\n")
        
        self.bot_thread = threading.Thread(target=self.executar_bot, daemon=True)
        self.bot_thread.start()
    
    def executar_bot(self):
        try:
            com_site, sem_site = processar_arquivo(self.arquivo_selecionado)
            nicho = self.nicho_var.get()
            limite = self.limite_var.get()
            
            self.console_log(f"📊 {len(sem_site)} sem site | {len(com_site)} com site\n")
            self.console_log(f"🎯 {nicho} | Limite: {limite}\n\n")
            
            # Pega mensagens personalizadas
            msg_sem = self.text_sem_site.get("1.0", tk.END).strip()
            msg_com = self.text_com_site.get("1.0", tk.END).strip()
            
            import io
            old_stdout = sys.stdout
            sys.stdout = ConsoleRedirector(self.console_log)
            
            # Cria bot customizado
            bot = WhatsAppBot(nicho=nicho, headless=False)
            self.bot_instance = bot  # Guarda referência
            
            # Sobrescreve método de criar mensagens
            def criar_msg_custom(contato, tem_site=False):
                template = msg_com if tem_site else msg_sem
                return template.replace("{nicho}", nicho)
            
            bot.criar_mensagem = criar_msg_custom
            
            bot.login_whatsapp()
            bot.processar_lista(com_site, sem_site, limite_diario=limite)
            bot.exibir_relatorio()
            bot.fechar()
            self.bot_instance = None
            
            sys.stdout = old_stdout
            
            self.console_log("\n✅ Finalizado!\n")
            self.atualizar_logs()
            
        except Exception as e:
            self.console_log(f"\n❌ {str(e)}\n")
            messagebox.showerror("Erro", str(e))
        finally:
            self.bot_rodando = False
            self.root.after(0, lambda: self.btn_iniciar.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.btn_parar.config(state=tk.DISABLED))
    
    def parar_bot(self):
        if messagebox.askyesno("Confirmar", "Parar o bot? Ele vai finalizar após a mensagem atual."):
            self.bot_rodando = False
            if self.bot_instance:
                self.bot_instance.parar_bot = True  # Sinaliza para parar
            self.console_log("\n⚠️ Parando bot após mensagem atual...\n")
            self.btn_iniciar.config(state=tk.NORMAL)
            self.btn_parar.config(state=tk.DISABLED)
    
    def fechar_chrome(self):
        """Fecha todas as instâncias do Chrome"""
        try:
            import subprocess
            import platform
            
            self.console_log("🔧 Fechando Chrome...\n")
            
            if platform.system() == "Windows":
                subprocess.run(["taskkill", "/F", "/IM", "chrome.exe", "/T"], 
                             capture_output=True, check=False)
                subprocess.run(["taskkill", "/F", "/IM", "chromedriver.exe", "/T"], 
                             capture_output=True, check=False)
            else:
                subprocess.run(["pkill", "-9", "chrome"], 
                             capture_output=True, check=False)
                subprocess.run(["pkill", "-9", "chromedriver"], 
                             capture_output=True, check=False)
            
            self.console_log("✅ Chrome fechado! Aguarde 2 segundos...\n")
            import time
            time.sleep(2)
            self.console_log("✅ Pronto para iniciar o bot!\n")
            
        except Exception as e:
            self.console_log(f"❌ Erro: {e}\n")
            messagebox.showerror("Erro", f"Erro ao fechar Chrome:\n{str(e)}")
    
    def console_log(self, msg):
        self.console.insert(tk.END, msg)
        self.console.see(tk.END)
        self.root.update_idletasks()
    
    def carregar_historicos(self):
        logs_dir = Path("logs")
        if not logs_dir.exists():
            return
        
        nichos = ["todos"]
        for arquivo in logs_dir.glob("historico_*.json"):
            nicho = arquivo.stem.replace("historico_", "")
            nichos.append(nicho)
        
        self.log_nicho_combo.config(values=nichos)
        self.atualizar_logs()
    
    def atualizar_logs(self):
        nicho_filtro = self.log_nicho_var.get()
        
        for item in self.tree_historico.get_children():
            self.tree_historico.delete(item)
        
        logs_dir = Path("logs")
        if not logs_dir.exists():
            return
        
        total_enviados = 0
        total_erros = 0
        registros = []
        
        if nicho_filtro == "todos":
            arquivos = list(logs_dir.glob("historico_*.json"))
        else:
            arquivos = [logs_dir / f"historico_{nicho_filtro}.json"]
        
        for arquivo in arquivos:
            if arquivo.exists():
                with open(arquivo, 'r', encoding='utf-8') as f:
                    hist = json.load(f)
                    for tel, info in hist.items():
                        if info.get('sucesso'):
                            total_enviados += 1
                        else:
                            total_erros += 1
                        registros.append(info)
        
        registros.sort(key=lambda x: x.get('data', ''), reverse=True)
        
        for reg in registros[:500]:
            status = "✅ Enviado" if reg.get('sucesso') else "❌ Erro"
            self.tree_historico.insert("", tk.END, values=(
                reg.get('nome', 'N/A'),
                reg.get('telefone', '-'),
                reg.get('data', '-'),
                status
            ))
        
        total = total_enviados + total_erros
        taxa = (total_enviados / total * 100) if total > 0 else 0
        
        self.dashboard_cards[0].config(text=str(total_enviados))
        self.dashboard_cards[1].config(text=str(total_erros))
        self.dashboard_cards[2].config(text=f"{taxa:.1f}%")
        self.dashboard_cards[3].config(text=str(total))

class ConsoleRedirector:
    def __init__(self, write_func):
        self.write_func = write_func
    
    def write(self, message):
        self.write_func(message)
    
    def flush(self):
        pass

def main():
    root = tk.Tk()
    app = WhatsAppBotGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
