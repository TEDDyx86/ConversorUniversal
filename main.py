"""
Conversor Universal de Imagens - Interface Gráfica Moderna
Interface construída com CustomTkinter (tema escuro moderno)
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
import threading
import os
from pathlib import Path
from typing import List, Optional, Callable
from datetime import datetime

from converter import (
    ImageConverter,
    ConversionProgress,
    ImageInfo,
    get_supported_input_formats,
    get_supported_output_formats,
    get_format_description,
    validate_image_file,
    OUTPUT_FORMATS,
    OUTPUT_EXTENSIONS,
    SUPPORTED_FORMATS,
)

# Configuração do tema
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ImageConverterApp(ctk.CTk):
    """Aplicação principal do Conversor de Imagens"""
    
    def __init__(self):
        super().__init__()
        
        # Configuração da janela
        self.title("🖼️ Conversor Universal de Imagens")
        self.geometry("1100x750")
        self.minsize(900, 650)
        
        # Configurar ícone se existir
        self._setup_icon()
        
        # Instância do conversor
        self.converter = ImageConverter()
        self.converter.set_progress_callback(self._on_conversion_progress)
        
        # Variáveis de estado
        self.selected_files: List[str] = []
        self.conversion_thread: Optional[threading.Thread] = None
        self.is_converting = False
        
        # Variáveis de configuração
        self.output_format_var = ctk.StringVar(value="PNG")
        self.quality_var = ctk.IntVar(value=95)
        self.dpi_var = ctk.StringVar(value="300")
        self.resize_var = ctk.BooleanVar(value=False)
        self.resize_width_var = ctk.StringVar(value="1920")
        self.resize_height_var = ctk.StringVar(value="1080")
        self.maintain_aspect_var = ctk.BooleanVar(value=True)
        self.output_folder_var = ctk.StringVar(value=self.converter.output_folder)
        self.merge_pdf_var = ctk.BooleanVar(value=False)
        self.pdf_name_var = ctk.StringVar(value="")
        self.pdf_page_size_var = ctk.StringVar(value="A4")
        self.pdf_margin_var = ctk.IntVar(value=20)
        
        # Criar interface
        self._create_ui()
        self._setup_drag_drop()
        
        # Atualizar lista de arquivos
        self._update_file_list()
        
    def _setup_icon(self):
        """Configura ícone da janela"""
        try:
            icon_path = Path(__file__).parent / "assets" / "icon.ico"
            if icon_path.exists():
                self.iconbitmap(str(icon_path))
        except:
            pass
    
    def _create_ui(self):
        """Cria a interface do usuário"""
        # Grid principal
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # ========== HEADER ==========
        self._create_header()
        
        # ========== MAIN CONTENT ==========
        self._create_main_content()
        
        # ========== FOOTER / STATUS BAR ==========
        self._create_status_bar()
        
    def _create_header(self):
        """Cria cabeçalho com título e ações principais"""
        header = ctk.CTkFrame(self, height=80, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        header.grid_columnconfigure(1, weight=1)
        header.grid_propagate(False)
        
        # Logo + Título
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="w", padx=20, pady=10)
        
        ctk.CTkLabel(
            title_frame,
            text="🖼️",
            font=ctk.CTkFont(size=32)
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkLabel(
            title_frame,
            text="Conversor Universal de Imagens",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(side="left")
        
        # Botões de ação rápida
        actions_frame = ctk.CTkFrame(header, fg_color="transparent")
        actions_frame.grid(row=0, column=2, sticky="e", padx=20, pady=10)
        
        ctk.CTkButton(
            actions_frame,
            text="📁 Adicionar Arquivos",
            command=self._add_files,
            height=36,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#2CC985",
            hover_color="#25A36B"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            actions_frame,
            text="📂 Abrir Pasta Saída",
            command=self._open_output_folder,
            height=36,
            font=ctk.CTkFont(size=13)
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            actions_frame,
            text="🗑️ Limpar Lista",
            command=self._clear_files,
            height=36,
            font=ctk.CTkFont(size=13),
            fg_color="#E04B4B",
            hover_color="#C0392B"
        ).pack(side="left", padx=5)
        
    def _create_main_content(self):
        """Cria área principal com painel esquerdo (arquivos) e direito (configurações)"""
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=1, column=0, sticky="nsew", padx=15, pady=15)
        main.grid_columnconfigure(0, weight=2)  # Lista de arquivos
        main.grid_columnconfigure(1, weight=1)  # Configurações
        main.grid_rowconfigure(0, weight=1)
        
        # Painel esquerdo - Arquivos
        self._create_file_panel(main)
        
        # Painel direito - Configurações
        self._create_settings_panel(main)
        
    def _create_file_panel(self, parent):
        """Cria painel de arquivos (esquerda)"""
        file_frame = ctk.CTkFrame(parent)
        file_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        file_frame.grid_columnconfigure(0, weight=1)
        file_frame.grid_rowconfigure(1, weight=1)
        
        # Toolbar
        toolbar = ctk.CTkFrame(file_frame, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        toolbar.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            toolbar,
            text="📋 Arquivos para Conversão",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, sticky="w")
        
        self.file_count_label = ctk.CTkLabel(
            toolbar,
            text="0 arquivos",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.file_count_label.grid(row=0, column=2, sticky="e")
        
        # Área de drop + lista
        self.drop_frame = ctk.CTkFrame(file_frame, border_width=2, border_color="#3A7EBF")
        self.drop_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.drop_frame.grid_columnconfigure(0, weight=1)
        self.drop_frame.grid_rowconfigure(0, weight=1)
        
        # Label de drop zone (quando vazio)
        self.drop_label = ctk.CTkLabel(
            self.drop_frame,
            text="📁\nArraste arquivos aqui\nou clique em 'Adicionar Arquivos'",
            font=ctk.CTkFont(size=16),
            text_color="gray"
        )
        self.drop_label.grid(row=0, column=0, sticky="nsew")
        
        # Treeview para lista de arquivos (escondido inicialmente)
        self._create_file_treeview()
        
        # Botões de ação na lista
        list_actions = ctk.CTkFrame(file_frame, fg_color="transparent")
        list_actions.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        
        ctk.CTkButton(
            list_actions,
            text="⬆ Subir",
            command=self._move_up,
            width=80,
            height=30
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            list_actions,
            text="⬇ Descer",
            command=self._move_down,
            width=80,
            height=30
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            list_actions,
            text="🗑 Remover",
            command=self._remove_selected,
            width=80,
            height=30,
            fg_color="#E04B4B",
            hover_color="#C0392B"
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            list_actions,
            text="🔍 Visualizar",
            command=self._preview_selected,
            width=90,
            height=30
        ).pack(side="right", padx=2)
        
    def _create_file_treeview(self):
        """Cria Treeview para lista de arquivos"""
        # Frame container
        self.tree_frame = ctk.CTkFrame(self.drop_frame, fg_color="transparent")
        self.tree_frame.grid_columnconfigure(0, weight=1)
        self.tree_frame.grid_rowconfigure(0, weight=1)
        
        # Treeview com scrollbar
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Custom.Treeview",
            background="#2B2B2B",
            foreground="#FFFFFF",
            fieldbackground="#2B2B2B",
            borderwidth=0,
            rowheight=32
        )
        style.configure(
            "Custom.Treeview.Heading",
            background="#1F1F1F",
            foreground="#FFFFFF",
            font=('Segoe UI', 11, 'bold'),
            borderwidth=0
        )
        style.map("Custom.Treeview", background=[('selected', '#3A7EBF')])
        
        self.file_tree = ttk.Treeview(
            self.tree_frame,
            columns=("preview", "name", "format", "size", "dimensions", "status"),
            show="headings",
            style="Custom.Treeview",
            selectmode="extended"
        )
        
        # Configurar colunas
        self.file_tree.heading("preview", text="🖼", anchor="center")
        self.file_tree.heading("name", text="Nome do Arquivo", anchor="w")
        self.file_tree.heading("format", text="Formato", anchor="center")
        self.file_tree.heading("size", text="Tamanho", anchor="center")
        self.file_tree.heading("dimensions", text="Dimensões", anchor="center")
        self.file_tree.heading("status", text="Status", anchor="center")
        
        self.file_tree.column("preview", width=40, anchor="center", stretch=False)
        self.file_tree.column("name", width=250, anchor="w", stretch=True)
        self.file_tree.column("format", width=80, anchor="center", stretch=False)
        self.file_tree.column("size", width=100, anchor="center", stretch=False)
        self.file_tree.column("dimensions", width=120, anchor="center", stretch=False)
        self.file_tree.column("status", width=100, anchor="center", stretch=False)
        
        # Scrollbar
        scrollbar = ctk.CTkScrollbar(self.tree_frame, command=self.file_tree.yview)
        self.file_tree.configure(yscrollcommand=scrollbar.set)
        
        self.file_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Bind events
        self.file_tree.bind("<Double-1>", lambda e: self._preview_selected())
        self.file_tree.bind("<Delete>", lambda e: self._remove_selected())
        
        # Inicialmente escondido
        # self.tree_frame.grid(row=0, column=0, sticky="nsew")
        
    def _create_settings_panel(self, parent):
        """Cria painel de configurações (direita)"""
        settings_frame = ctk.CTkFrame(parent)
        settings_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        settings_frame.grid_columnconfigure(0, weight=1)
        settings_frame.grid_rowconfigure(1, weight=1)
        
        # Título
        ctk.CTkLabel(
            settings_frame,
            text="⚙️ Configurações de Conversão",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, sticky="ew", padx=15, pady=15)
        
        # Scrollable frame para configurações
        self.settings_scroll = ctk.CTkScrollableFrame(settings_frame)
        self.settings_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.settings_scroll.grid_columnconfigure(0, weight=1)
        
        # Criar seções
        self._create_format_section()
        self._create_quality_section()
        self._create_resize_section()
        self._create_pdf_section()
        self._create_output_section()
        self._create_convert_button()
        
    def _create_format_section(self):
        """Seção de formato de saída"""
        frame = ctk.CTkFrame(self.settings_scroll)
        frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            frame,
            text="📄 Formato de Saída",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=15, pady=(15, 5))
        
        # ComboBox de formatos
        format_values = get_supported_output_formats()
        self.format_combo = ctk.CTkComboBox(
            frame,
            values=format_values,
            variable=self.output_format_var,
            command=self._on_format_change,
            height=36,
            font=ctk.CTkFont(size=13),
            dropdown_font=ctk.CTkFont(size=12)
        )
        self.format_combo.grid(row=1, column=0, columnspan=2, sticky="ew", padx=15, pady=(0, 10))
        
        # Descrição do formato
        self.format_desc_label = ctk.CTkLabel(
            frame,
            text=get_format_description("PNG"),
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.format_desc_label.grid(row=2, column=0, columnspan=2, sticky="w", padx=15, pady=(0, 15))
        
        # Checkbox PDF multipágina
        self.merge_pdf_check = ctk.CTkCheckBox(
            frame,
            text="📄 Juntar em PDF multipágina",
            variable=self.merge_pdf_var,
            command=self._on_pdf_merge_toggle,
            font=ctk.CTkFont(size=12)
        )
        self.merge_pdf_check.grid(row=3, column=0, columnspan=2, sticky="w", padx=15, pady=(0, 15))
        
    def _create_quality_section(self):
        """Seção de qualidade/DPI"""
        frame = ctk.CTkFrame(self.settings_scroll)
        frame.grid(row=1, column=0, sticky="ew", padx=10, pady=10)
        frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            frame,
            text="🎨 Qualidade e DPI",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=15, pady=(15, 10))
        
        # Qualidade (JPEG/WebP)
        ctk.CTkLabel(frame, text="Qualidade:", font=ctk.CTkFont(size=12)).grid(
            row=1, column=0, sticky="w", padx=15, pady=5
        )
        
        quality_frame = ctk.CTkFrame(frame, fg_color="transparent")
        quality_frame.grid(row=1, column=1, sticky="ew", padx=15, pady=5)
        quality_frame.grid_columnconfigure(0, weight=1)
        
        self.quality_slider = ctk.CTkSlider(
            quality_frame,
            from_=10,
            to=100,
            variable=self.quality_var,
            command=self._on_quality_change,
            height=20
        )
        self.quality_slider.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        self.quality_label = ctk.CTkLabel(
            quality_frame,
            text="95%",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=45
        )
        self.quality_label.grid(row=0, column=1)
        
        # DPI
        ctk.CTkLabel(frame, text="DPI (PDF/TIFF):", font=ctk.CTkFont(size=12)).grid(
            row=2, column=0, sticky="w", padx=15, pady=5
        )
        
        dpi_combo = ctk.CTkComboBox(
            frame,
            values=["72", "150", "200", "300", "600"],
            variable=self.dpi_var,
            height=32,
            width=120,
            font=ctk.CTkFont(size=12)
        )
        dpi_combo.grid(row=2, column=1, sticky="w", padx=15, pady=5)
        
        ctk.CTkLabel(frame, text="(72=web, 300=impressão)", font=ctk.CTkFont(size=10), text_color="gray").grid(
            row=3, column=0, columnspan=2, sticky="w", padx=15, pady=(0, 15)
        )
        
    def _create_resize_section(self):
        """Seção de redimensionamento"""
        frame = ctk.CTkFrame(self.settings_scroll)
        frame.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
        frame.grid_columnconfigure(1, weight=1)
        
        # Header com checkbox
        header_frame = ctk.CTkFrame(frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=15, pady=(15, 5))
        header_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            header_frame,
            text="📏 Redimensionar",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, sticky="w")
        
        ctk.CTkCheckBox(
            header_frame,
            text="Ativar",
            variable=self.resize_var,
            command=self._on_resize_toggle,
            font=ctk.CTkFont(size=12)
        ).grid(row=0, column=1, sticky="e")
        
        # Dimensões
        dim_frame = ctk.CTkFrame(frame, fg_color="transparent")
        dim_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=15, pady=5)
        dim_frame.grid_columnconfigure(1, weight=1)
        dim_frame.grid_columnconfigure(3, weight=1)
        
        self.resize_width_entry = ctk.CTkEntry(
            dim_frame,
            textvariable=self.resize_width_var,
            placeholder_text="Largura",
            width=100,
            height=32,
            font=ctk.CTkFont(size=12)
        )
        self.resize_width_entry.grid(row=0, column=0, padx=(0, 5))
        
        ctk.CTkLabel(dim_frame, text="×", font=ctk.CTkFont(size=18)).grid(row=0, column=1, padx=5)
        
        self.resize_height_entry = ctk.CTkEntry(
            dim_frame,
            textvariable=self.resize_height_var,
            placeholder_text="Altura",
            width=100,
            height=32,
            font=ctk.CTkFont(size=12)
        )
        self.resize_height_entry.grid(row=0, column=2, padx=5)
        
        ctk.CTkLabel(dim_frame, text="px", font=ctk.CTkFont(size=12)).grid(row=0, column=3, sticky="w")
        
        # Manter proporção
        ctk.CTkCheckBox(
            frame,
            text="Manter proporção original",
            variable=self.maintain_aspect_var,
            font=ctk.CTkFont(size=12)
        ).grid(row=2, column=0, columnspan=2, sticky="w", padx=15, pady=(5, 15))
        
        # Presets rápidos
        presets_frame = ctk.CTkFrame(frame, fg_color="transparent")
        presets_frame.grid(row=3, column=0, columnspan=2, sticky="ew", padx=15, pady=(0, 15))
        
        ctk.CTkLabel(presets_frame, text="Presets:", font=ctk.CTkFont(size=11)).pack(side="left", padx=(0, 5))
        
        presets = [
            ("HD 720p", "1280", "720"),
            ("Full HD", "1920", "1080"),
            ("4K", "3840", "2160"),
            ("Instagram", "1080", "1080"),
            ("Story", "1080", "1920"),
        ]
        
        for name, w, h in presets:
            ctk.CTkButton(
                presets_frame,
                text=name,
                command=lambda w=w, h=h: self._set_preset(w, h),
                width=70,
                height=26,
                font=ctk.CTkFont(size=10)
            ).pack(side="left", padx=2)
        
        # Inicialmente desabilitado
        self._on_resize_toggle()
        
    def _create_pdf_section(self):
        """Seção de configurações PDF"""
        frame = ctk.CTkFrame(self.settings_scroll)
        frame.grid(row=3, column=0, sticky="ew", padx=10, pady=10)
        frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            frame,
            text="📄 Configurações PDF",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=15, pady=(15, 10))
        
        # Nome do arquivo PDF
        ctk.CTkLabel(frame, text="Nome do arquivo:", font=ctk.CTkFont(size=12)).grid(
            row=1, column=0, sticky="w", padx=15, pady=5
        )
        
        ctk.CTkEntry(
            frame,
            textvariable=self.pdf_name_var,
            placeholder_text="Deixe vazio para nome automático",
            height=32,
            font=ctk.CTkFont(size=12)
        ).grid(row=1, column=1, sticky="ew", padx=15, pady=5)
        
        # Tamanho da página
        ctk.CTkLabel(frame, text="Tamanho da página:", font=ctk.CTkFont(size=12)).grid(
            row=2, column=0, sticky="w", padx=15, pady=5
        )
        
        ctk.CTkComboBox(
            frame,
            values=["A4", "A3", "A5", "Letter", "Legal"],
            variable=self.pdf_page_size_var,
            height=32,
            width=150,
            font=ctk.CTkFont(size=12)
        ).grid(row=2, column=1, sticky="w", padx=15, pady=5)
        
        # Margem
        ctk.CTkLabel(frame, text="Margem (mm):", font=ctk.CTkFont(size=12)).grid(
            row=3, column=0, sticky="w", padx=15, pady=5
        )
        
        margin_frame = ctk.CTkFrame(frame, fg_color="transparent")
        margin_frame.grid(row=3, column=1, sticky="w", padx=15, pady=5)
        
        ctk.CTkSlider(
            margin_frame,
            from_=0,
            to=50,
            variable=self.pdf_margin_var,
            width=150,
            height=20
        ).pack(side="left", padx=(0, 10))
        
        self.margin_label = ctk.CTkLabel(
            margin_frame,
            text="20 mm",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=50
        )
        self.margin_label.pack(side="left")
        
        self.pdf_margin_var.trace("w", lambda *args: self.margin_label.configure(text=f"{self.pdf_margin_var.get()} mm"))
        
        ctk.CTkLabel(frame, text="(Configurações aplicam apenas quando 'Juntar em PDF' está ativo)", 
                     font=ctk.CTkFont(size=10), text_color="gray").grid(
            row=4, column=0, columnspan=2, sticky="w", padx=15, pady=(0, 15)
        )
        
    def _create_output_section(self):
        """Seção de pasta de saída"""
        frame = ctk.CTkFrame(self.settings_scroll)
        frame.grid(row=4, column=0, sticky="ew", padx=10, pady=10)
        frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            frame,
            text="📂 Pasta de Saída",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(15, 10))
        
        path_frame = ctk.CTkFrame(frame, fg_color="transparent")
        path_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 15))
        path_frame.grid_columnconfigure(0, weight=1)
        
        self.output_path_entry = ctk.CTkEntry(
            path_frame,
            textvariable=self.output_folder_var,
            height=36,
            font=ctk.CTkFont(size=12)
        )
        self.output_path_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        ctk.CTkButton(
            path_frame,
            text="📁",
            command=self._choose_output_folder,
            width=44,
            height=36,
            font=ctk.CTkFont(size=16)
        ).grid(row=0, column=1)
        
    def _create_convert_button(self):
        """Botão principal de conversão"""
        frame = ctk.CTkFrame(self.settings_scroll, fg_color="transparent")
        frame.grid(row=5, column=0, sticky="ew", padx=10, pady=20)
        frame.grid_columnconfigure(0, weight=1)
        
        self.convert_btn = ctk.CTkButton(
            frame,
            text="🚀 INICIAR CONVERSÃO",
            command=self._start_conversion,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#2CC985",
            hover_color="#25A36B"
        )
        self.convert_btn.grid(row=0, column=0, sticky="ew")
        
        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(frame, height=8)
        self.progress_bar.grid(row=1, column=0, sticky="ew", pady=(10, 5))
        self.progress_bar.set(0)
        
        self.progress_label = ctk.CTkLabel(
            frame,
            text="Aguardando...",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.progress_label.grid(row=2, column=0, sticky="w")
        
    def _create_status_bar(self):
        """Barra de status inferior"""
        status_bar = ctk.CTkFrame(self, height=30, corner_radius=0)
        status_bar.grid(row=2, column=0, sticky="ew", padx=0, pady=0)
        status_bar.grid_columnconfigure(0, weight=1)
        status_bar.grid_propagate(False)
        
        self.status_label = ctk.CTkLabel(
            status_bar,
            text="✅ Pronto para converter",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.status_label.grid(row=0, column=0, sticky="w", padx=15)
        
        self.version_label = ctk.CTkLabel(
            status_bar,
            text="v1.0.0 | Conversor Universal de Imagens",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        self.version_label.grid(row=0, column=1, sticky="e", padx=15)
        
    def _setup_drag_drop(self):
            # Drag and drop disabled for simplicity; using button to add files
            pass
        
    # ========== EVENT HANDLERS ==========
    
    def _on_drop(self, event):
        """Arquivos soltos na área de drop"""
        self._on_drag_leave(event)
        files = self._parse_drop_files(event.data)
        self._add_files(files)
        
    def _on_drag_enter(self, event):
        """Drag enter visual feedback"""
        self.drop_frame.configure(border_color="#2CC985", border_width=3)
        self.drop_label.configure(text="📥 Solte os arquivos aqui")
        
    def _on_drag_leave(self, event):
        """Drag leave visual feedback"""
        self.drop_frame.configure(border_color="#3A7EBF", border_width=2)
        if not self.selected_files:
            self.drop_label.configure(text="📁\nArraste arquivos aqui\nou clique em 'Adicionar Arquivos'")
        
    def _parse_drop_files(self, data: str) -> List[str]:
        """Parseia arquivos do drag and drop"""
        files = []
        # Windows drag and drop format
        for part in data.split('} {'):
            part = part.strip('{}')
            if os.path.exists(part):
                files.append(part)
        # Fallback
        if not files and os.path.exists(data.strip('{}')):
            files.append(data.strip('{}'))
        return files
        
    def _add_files(self, filepaths: List[str]):
        """Adiciona arquivos à lista"""
        valid_files = []
        invalid_count = 0
        
        for fp in filepaths:
            path = Path(fp)
            if path.is_file() and validate_image_file(str(path)):
                if str(path) not in self.selected_files:
                    valid_files.append(str(path))
            elif path.is_dir():
                # Escanear diretório
                for ext in get_supported_input_formats():
                    for f in path.rglob(f"*{ext}"):
                        if validate_image_file(str(f)) and str(f) not in self.selected_files:
                            valid_files.append(str(f))
            else:
                invalid_count += 1
                
        self.selected_files.extend(valid_files)
        self._update_file_list()
        
        if valid_files:
            self._set_status(f"✅ {len(valid_files)} arquivo(s) adicionado(s)")
        if invalid_count:
            self._set_status(f"⚠️ {invalid_count} arquivo(s) ignorado(s) (formato não suportado)")
            
    def _add_files_dialog(self):
        """Abre dialog para adicionar arquivos"""
        filetypes = [
            ("Imagens", " ".join(f"*{ext}" for ext in get_supported_input_formats())),
            ("Todos os arquivos", "*.*")
        ]
        files = filedialog.askopenfilenames(
            title="Selecionar Imagens",
            filetypes=filetypes
        )
        if files:
            self._add_files(list(files))
            
    def _choose_output_folder(self):
        """Escolhe pasta de saída"""
        folder = filedialog.askdirectory(
            title="Selecionar Pasta de Saída",
            initialdir=self.output_folder_var.get()
        )
        if folder:
            self.output_folder_var.set(folder)
            self.converter.output_folder = folder
            
    def _open_output_folder(self):
        """Abre pasta de saída no explorador"""
        folder = self.output_folder_var.get()
        if os.path.exists(folder):
            os.startfile(folder)
        else:
            messagebox.showwarning("Aviso", "Pasta de saída não existe")
            
    def _clear_files(self):
        """Limpa lista de arquivos"""
        if self.selected_files:
            if messagebox.askyesno("Confirmar", "Remover todos os arquivos da lista?"):
                self.selected_files.clear()
                self._update_file_list()
                self._set_status("🗑️ Lista limpa")
                
    def _remove_selected(self):
        """Remove arquivos selecionados"""
        selection = self.file_tree.selection()
        if selection:
            indices = [self.file_tree.index(item) for item in selection]
            for idx in sorted(indices, reverse=True):
                if idx < len(self.selected_files):
                    self.selected_files.pop(idx)
            self._update_file_list()
            
    def _move_up(self):
        """Move arquivo selecionado para cima"""
        selection = self.file_tree.selection()
        if selection:
            idx = self.file_tree.index(selection[0])
            if idx > 0:
                self.selected_files[idx], self.selected_files[idx-1] = self.selected_files[idx-1], self.selected_files[idx]
                self._update_file_list()
                # Reselecionar
                self.file_tree.selection_set(self.file_tree.get_children()[idx-1])
                
    def _move_down(self):
        """Move arquivo selecionado para baixo"""
        selection = self.file_tree.selection()
        if selection:
            idx = self.file_tree.index(selection[0])
            if idx < len(self.selected_files) - 1:
                self.selected_files[idx], self.selected_files[idx+1] = self.selected_files[idx+1], self.selected_files[idx]
                self._update_file_list()
                self.file_tree.selection_set(self.file_tree.get_children()[idx+1])
                
    def _preview_selected(self):
        """Visualiza arquivo selecionado"""
        selection = self.file_tree.selection()
        if selection:
            idx = self.file_tree.index(selection[0])
            if idx < len(self.selected_files):
                self._show_preview(self.selected_files[idx])
                
    def _show_preview(self, filepath: str):
        """Mostra preview da imagem"""
        preview_window = ctk.CTkToplevel(self)
        preview_window.title(f"🖼️ Preview - {Path(filepath).name}")
        preview_window.geometry("600x500")
        preview_window.transient(self)
        
        try:
            with Image.open(filepath) as img:
                # Redimensionar para caber na janela
                img.thumbnail((550, 450), Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
                
                label = ctk.CTkLabel(preview_window, image=ctk_img, text="")
                label.pack(padx=20, pady=20)
                
                # Info
                info_text = f"{img.format} • {img.size[0]}×{img.size[1]} • {img.mode}"
                ctk.CTkLabel(preview_window, text=info_text, font=ctk.CTkFont(size=11), text_color="gray").pack(pady=(0, 15))
        except Exception as e:
            ctk.CTkLabel(preview_window, text=f"Erro ao carregar preview:\n{e}", text_color="red").pack(pady=50)
            
    def _update_file_list(self):
        """Atualiza a treeview com arquivos"""
        # Mostrar/esconder drop label vs tree
        if self.selected_files:
            self.drop_label.grid_remove()
            self.tree_frame.grid(row=0, column=0, sticky="nsew")
        else:
            self.tree_frame.grid_remove()
            self.drop_label.grid(row=0, column=0, sticky="nsew")
            
        # Limpar tree
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
            
        # Adicionar arquivos
        for i, filepath in enumerate(self.selected_files):
            try:
                info = self.converter.get_image_info(filepath)
                status = "✅ Pronto"
                self.file_tree.insert("", "end", values=(
                    "🖼",
                    info.filename,
                    info.format,
                    info.filesize_str,
                    f"{info.size[0]}×{info.size[1]}",
                    status
                ), tags=(str(i),))
            except Exception as e:
                self.file_tree.insert("", "end", values=(
                    "❌",
                    Path(filepath).name,
                    "Erro",
                    "-",
                    "-",
                    f"Erro: {e}"
                ), tags=(str(i),))
                
        # Atualizar contador
        self.file_count_label.configure(text=f"{len(self.selected_files)} arquivo(s)")
        
        # Ativar/desativar botão converter
        if self.selected_files and not self.is_converting:
            self.convert_btn.configure(state="normal")
        else:
            self.convert_btn.configure(state="disabled")
            
    def _on_format_change(self, value: str):
        """Mudança de formato de saída"""
        self.format_desc_label.configure(text=get_format_description(value))
        self._update_pdf_options_visibility()
        
    def _on_pdf_merge_toggle(self):
        """Toggle PDF multipágina"""
        self._update_pdf_options_visibility()
        
    def _update_pdf_options_visibility(self):
        """Mostra/esconde opções PDF"""
        is_pdf = self.output_format_var.get().upper() == "PDF"
        is_merge = self.merge_pdf_var.get()
        
        # PDF multipágina só faz sentido se formato for PDF e checkbox marcado
        # As opções já estão sempre visíveis, só mudam o label
        pass
        
    def _on_quality_change(self, value):
        """Mudança no slider de qualidade"""
        self.quality_label.configure(text=f"{int(float(value))}%")
        
    def _on_resize_toggle(self):
        """Toggle redimensionamento"""
        state = "normal" if self.resize_var.get() else "disabled"
        self.resize_width_entry.configure(state=state)
        self.resize_height_entry.configure(state=state)
        
    def _set_preset(self, width: str, height: str):
        """Define preset de resolução"""
        self.resize_width_var.set(width)
        self.resize_height_var.set(height)
        if not self.resize_var.get():
            self.resize_var.set(True)
            self._on_resize_toggle()
            
    def _start_conversion(self):
        """Inicia conversão em thread separada"""
        if not self.selected_files:
            messagebox.showwarning("Aviso", "Adicione arquivos para converter")
            return
            
        if self.is_converting:
            return
            
        # Validar pasta de saída
        output_folder = self.output_folder_var.get()
        if not output_folder:
            messagebox.showwarning("Aviso", "Selecione uma pasta de saída")
            return
            
        Path(output_folder).mkdir(parents=True, exist_ok=True)
        self.converter.output_folder = output_folder
        
        # Preparar parâmetros
        output_format = self.output_format_var.get().upper()
        quality = self.quality_var.get()
        dpi = (int(self.dpi_var.get()), int(self.dpi_var.get()))
        
        resize = None
        if self.resize_var.get():
            try:
                resize = (int(self.resize_width_var.get()), int(self.resize_height_var.get()))
            except ValueError:
                messagebox.showerror("Erro", "Dimensões inválidas para redimensionamento")
                return
                
        maintain_aspect = self.maintain_aspect_var.get()
        
        # Iniciar thread
        self.is_converting = True
        self.convert_btn.configure(state="disabled", text="⏳ CONVERTENDO...")
        self.progress_bar.set(0)
        self.progress_label.configure(text="Iniciando...")
        
        self.conversion_thread = threading.Thread(
            target=self._run_conversion,
            args=(output_format, quality, dpi, resize, maintain_aspect),
            daemon=True
        )
        self.conversion_thread.start()
        
    def _run_conversion(
        self,
        output_format: str,
        quality: int,
        dpi: tuple,
        resize: tuple,
        maintain_aspect: bool
    ):
        """Executa conversão em background"""
        try:
            is_pdf_merge = (output_format == "PDF" and self.merge_pdf_var.get())
            
            if is_pdf_merge:
                # PDF multipágina
                result = self.converter.convert_to_pdf(
                    self.selected_files,
                    output_name=self.pdf_name_var.get() or None,
                    dpi=dpi,
                    page_size=self.pdf_page_size_var.get(),
                    margin=self.pdf_margin_var.get()
                )
                self._conversion_finished(result)
            else:
                # Conversão normal em lote
                def progress_callback(progress: ConversionProgress):
                    self.after(0, lambda: self._on_conversion_progress(progress))
                    
                self.converter.set_progress_callback(progress_callback)
                result = self.converter.convert_batch(
                    self.selected_files,
                    output_format,
                    quality=quality,
                    dpi=dpi,
                    resize=resize,
                    maintain_aspect=maintain_aspect
                )
                self._conversion_finished(result)
                
        except Exception as e:
            self.after(0, lambda: self._conversion_error(str(e)))
            
    def _on_conversion_progress(self, progress: ConversionProgress):
        """Atualiza UI com progresso"""
        self.progress_bar.set(progress.percent / 100)
        self.progress_label.configure(
            text=f"{progress.current}/{progress.total} - {progress.current_file} ({progress.percent:.0f}%)"
        )
        self._set_status(f"⏳ Convertendo: {progress.current_file}")
        
    def _conversion_finished(self, result: dict):
        """Conversão finalizada"""
        self.is_converting = False
        self.convert_btn.configure(state="normal", text="🚀 INICIAR CONVERSÃO")
        self.progress_bar.set(1)
        self.progress_label.configure(text="Concluído!")
        
        success_count = len(result.get('success', []))
        failed_count = len(result.get('failed', []))
        skipped_count = len(result.get('skipped', []))
        
        if is_pdf_merge := ('pages' in result):
            msg = f"✅ PDF criado com {result['pages']} página(s)"
            if skipped_count:
                msg += f" ({skipped_count} ignorado(s))"
            self._set_status(msg)
            messagebox.showinfo("Sucesso", f"PDF salvo em:\n{result['output_path']}")
        else:
            msg = f"✅ Concluído: {success_count} sucesso"
            if failed_count:
                msg += f", {failed_count} falhou"
            if skipped_count:
                msg += f", {skipped_count} ignorado"
            self._set_status(msg)
            
            if failed_count:
                errors = "\n".join([f"{f['file']}: {f['error']}" for f in result['failed'][:5]])
                messagebox.showwarning(
                    "Conversão Parcial",
                    f"{success_count} convertido(s), {failed_count} falhou(ram):\n\n{errors}"
                )
            elif success_count:
                messagebox.showinfo("Sucesso", f"{success_count} arquivo(s) convertido(s) com sucesso!")
                
        # Abrir pasta de saída
        if success_count > 0 or is_pdf_merge:
            if messagebox.askyesno("Abrir pasta", "Deseja abrir a pasta de saída?"):
                self._open_output_folder()
                
    def _conversion_error(self, error: str):
        """Erro na conversão"""
        self.is_converting = False
        self.convert_btn.configure(state="normal", text="🚀 INICIAR CONVERSÃO")
        self.progress_bar.set(0)
        self.progress_label.configure(text="Erro")
        self._set_status(f"❌ Erro: {error}")
        messagebox.showerror("Erro na Conversão", error)
        
    def _set_status(self, text: str):
        """Atualiza barra de status"""
        self.status_label.configure(text=text)
        
    # ========== WRAPPERS PARA BOTÕES DO HEADER ==========
    
    def _add_files(self):
        self._add_files_dialog()
        
    def _clear_files(self):
        self._clear_files()


def main():
    """Ponto de entrada principal"""
    app = ImageConverterApp()
    app.mainloop()


if __name__ == "__main__":
    main()