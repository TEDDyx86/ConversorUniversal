"""
Settings Tab - Configurações e Preferências do Aplicativo
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
import os
import sys
import webbrowser


class SettingsTab(ctk.CTkFrame):
    """Aba de configurações globais da aplicação"""
    
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Diretores padrão
        self.default_downloads = str(Path.home() / "Downloads" / "VideoDownloader")
        self.default_images = str(Path.home() / "Downloads" / "ImageConverter")
        self.default_pdfs = str(Path.home() / "Downloads" / "PDFTools")
        
        # Variáveis de controle
        self.downloads_folder_var = ctk.StringVar(value=self.default_downloads)
        self.images_folder_var = ctk.StringVar(value=self.default_images)
        self.pdfs_folder_var = ctk.StringVar(value=self.default_pdfs)
        self.theme_var = ctk.StringVar(value="dark")
        self.auto_open_var = ctk.BooleanVar(value=True)
        
        self._create_ui()
        
    def _create_ui(self):
        """Cria interface gráfica de configurações"""
        scroll = ctk.CTkScrollableFrame(self)
        scroll.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        scroll.grid_columnconfigure(0, weight=1)
        
        # Título
        ctk.CTkLabel(
            scroll,
            text="⚙️ Configurações Gerais",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 20))
        
        # --- SEÇÃO 1: Pastas Padrão ---
        folders_card = ctk.CTkFrame(scroll)
        folders_card.pack(fill="x", padx=10, pady=10)
        folders_card.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            folders_card,
            text="📂 Pastas Padrão de Saída",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=15, pady=(15, 10))
        
        # Vídeos
        ctk.CTkLabel(folders_card, text="Vídeos / Áudios:", font=ctk.CTkFont(size=12)).grid(row=1, column=0, sticky="w", padx=15, pady=8)
        ctk.CTkEntry(folders_card, textvariable=self.downloads_folder_var, height=34).grid(row=1, column=1, sticky="ew", padx=5, pady=8)
        ctk.CTkButton(folders_card, text="📁", command=lambda: self._browse_folder(self.downloads_folder_var), width=40, height=34).grid(row=1, column=2, padx=(5, 15), pady=8)
        
        # Imagens
        ctk.CTkLabel(folders_card, text="Imagens Convertidas:", font=ctk.CTkFont(size=12)).grid(row=2, column=0, sticky="w", padx=15, pady=8)
        ctk.CTkEntry(folders_card, textvariable=self.images_folder_var, height=34).grid(row=2, column=1, sticky="ew", padx=5, pady=8)
        ctk.CTkButton(folders_card, text="📁", command=lambda: self._browse_folder(self.images_folder_var), width=40, height=34).grid(row=2, column=2, padx=(5, 15), pady=8)
        
        # PDFs
        ctk.CTkLabel(folders_card, text="Ferramentas PDF:", font=ctk.CTkFont(size=12)).grid(row=3, column=0, sticky="w", padx=15, pady=8)
        ctk.CTkEntry(folders_card, textvariable=self.pdfs_folder_var, height=34).grid(row=3, column=1, sticky="ew", padx=5, pady=8)
        ctk.CTkButton(folders_card, text="📁", command=lambda: self._browse_folder(self.pdfs_folder_var), width=40, height=34).grid(row=3, column=2, padx=(5, 15), pady=(8, 15))
        
        # --- SEÇÃO 2: Apresentação & Tema ---
        theme_card = ctk.CTkFrame(scroll)
        theme_card.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            theme_card,
            text="🎨 Apresentação e Comportamento",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))
        
        theme_sub = ctk.CTkFrame(theme_card, fg_color="transparent")
        theme_sub.pack(fill="x", padx=15, pady=5)
        
        ctk.CTkLabel(theme_sub, text="Modo de Aparência:", font=ctk.CTkFont(size=12)).pack(side="left", padx=(0, 15))
        
        theme_combo = ctk.CTkComboBox(
            theme_sub,
            values=["Dark (Escuro)", "Light (Claro)", "System (Sistema)"],
            command=self._change_theme,
            width=160,
            height=34
        )
        theme_combo.pack(side="left")
        theme_combo.set("Dark (Escuro)")
        
        ctk.CTkCheckBox(
            theme_card,
            text="Abrir pasta de saída automaticamente ao concluir tarefas",
            variable=self.auto_open_var,
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=15, pady=(15, 15))
        
        # --- SEÇÃO 3: Informações do Sistema & Recursos ---
        info_card = ctk.CTkFrame(scroll)
        info_card.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            info_card,
            text="ℹ️ Sobre o Sistema & Dependências",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))
        
        info_text = (
            f"• Python: {sys.version.split()[0]}\n"
            f"• Interface: CustomTkinter v6.0.0\n"
            f"• Video Engine: yt-dlp (Suporte a +1000 sites)\n"
            f"• Image Engine: Pillow (PIL)\n"
            f"• PDF Engine: PyMuPDF / PyPDF\n"
            f"• Sistema Operacional: Windows"
        )
        
        ctk.CTkLabel(
            info_card,
            text=info_text,
            font=ctk.CTkFont(family="Consolas", size=11),
            justify="left",
            text_color="gray"
        ).pack(anchor="w", padx=15, pady=(0, 15))
        
        # Botões de Ação
        btn_sub = ctk.CTkFrame(info_card, fg_color="transparent")
        btn_sub.pack(fill="x", padx=15, pady=(0, 15))
        
        ctk.CTkButton(
            btn_sub,
            text="🌐 Documentação yt-dlp",
            command=lambda: webbrowser.open("https://github.com/yt-dlp/yt-dlp"),
            height=32,
            font=ctk.CTkFont(size=11)
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            btn_sub,
            text="🖼️ Documentação Pillow",
            command=lambda: webbrowser.open("https://pillow.readthedocs.io"),
            height=32,
            font=ctk.CTkFont(size=11)
        ).pack(side="left")
        
    def _browse_folder(self, var: ctk.StringVar):
        """Abre diálogo para seleção de diretório"""
        folder = filedialog.askdirectory(initialdir=var.get())
        if folder:
            var.set(folder)
            
    def _change_theme(self, choice: str):
        """Altera o tema visual da aplicação"""
        if "Dark" in choice:
            ctk.set_appearance_mode("dark")
        elif "Light" in choice:
            ctk.set_appearance_mode("light")
        else:
            ctk.set_appearance_mode("system")
