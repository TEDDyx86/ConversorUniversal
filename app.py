"""
Conversor Universal - Aplicação Principal
Combina: Conversor de Imagens + Video Downloader + Ferramentas PDF
Interface moderna com CustomTkinter (tema escuro)
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import os
import sys
from pathlib import Path

# Importar módulos de abas
from image_converter_tab import ImageConverterTab
from video_downloader_tab import VideoDownloaderTab
from pdf_tools_tab import PDFToolsTab
from settings_tab import SettingsTab


class MainApp(ctk.CTk):
    """Aplicação principal com abas"""
    
    def __init__(self):
        super().__init__()
        
        # Configuração da janela
        self.title("🛠️ Conversor Universal - Vídeos, Imagens & PDFs")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        
        # Tema inicial
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Configurar ícone se existir
        self._setup_icon()
        
        # Layout principal
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Criar UI
        self._create_header()
        self._create_tabs()
        self._create_status_bar()
        
    def _setup_icon(self):
        """Configura ícone padrão da janela e barra de tarefas"""
        try:
            base_dir = getattr(sys, '_MEIPASS', Path(__file__).parent)
            icon_path = Path(base_dir) / "assets" / "icon.ico"
            if not icon_path.exists():
                icon_path = Path(__file__).parent / "assets" / "icon.ico"
                
            if icon_path.exists():
                self.iconbitmap(str(icon_path))
        except Exception:
            pass
            
    def _create_header(self):
        """Cabeçalho com título e controles globais"""
        header = ctk.CTkFrame(self, height=60, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        header.grid_columnconfigure(1, weight=1)
        header.grid_propagate(False)
        
        # Título
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="w", padx=20, pady=10)
        
        ctk.CTkLabel(
            title_frame,
            text="🛠️",
            font=ctk.CTkFont(size=28)
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkLabel(
            title_frame,
            text="Conversor Universal",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(side="left")
        
        ctk.CTkLabel(
            title_frame,
            text="|  Vídeos  ·  Imagens  ·  PDFs",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(side="left", padx=(10, 0))
        
        # Controles globais à direita
        controls_frame = ctk.CTkFrame(header, fg_color="transparent")
        controls_frame.grid(row=0, column=2, sticky="e", padx=20, pady=10)
        
        # Tema toggle
        self.theme_var = ctk.StringVar(value="dark")
        theme_switch = ctk.CTkSwitch(
            controls_frame,
            text="🌙/☀️ Tema",
            variable=self.theme_var,
            onvalue="dark",
            offvalue="light",
            command=self._toggle_theme,
            font=ctk.CTkFont(size=11)
        )
        theme_switch.pack(side="left", padx=10)
        
        # Sobre
        ctk.CTkButton(
            controls_frame,
            text="ℹ️ Sobre",
            command=self._show_about,
            width=80,
            height=32,
            font=ctk.CTkFont(size=11)
        ).pack(side="left", padx=5)
        
        # Sair
        ctk.CTkButton(
            controls_frame,
            text="✕ Sair",
            command=self.destroy,
            width=80,
            height=32,
            font=ctk.CTkFont(size=11),
            fg_color="#E04B4B",
            hover_color="#C0392B"
        ).pack(side="left", padx=5)
        
    def _create_tabs(self):
        """Cria abas principais"""
        self.tabview = ctk.CTkTabview(
            self,
            corner_radius=10,
            border_width=1,
            border_color="#3A7EBF"
        )
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        
        # Adicionar abas
        self.tabview.add("🎬  Vídeos")
        self.tabview.add("🖼️  Imagens")
        self.tabview.add("📄  PDF Tools")
        self.tabview.add("⚙️  Configurações")
        
        # Estilo das abas
        self.tabview._segmented_button.configure(
            font=ctk.CTkFont(size=13, weight="bold"),
            height=40
        )
        
        # Conteúdo das abas
        self._create_videos_tab()
        self._create_images_tab()
        self._create_pdf_tab()
        self._create_settings_tab()
        
    def _create_videos_tab(self):
        """Aba de download de vídeos"""
        tab = self.tabview.tab("🎬  Vídeos")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        
        self.video_tab = VideoDownloaderTab(tab, status_callback=self._update_status)
        self.video_tab.grid(row=0, column=0, sticky="nsew")

    def _create_images_tab(self):
        """Aba de conversão de imagens"""
        tab = self.tabview.tab("🖼️  Imagens")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        
        self.image_tab = ImageConverterTab(tab, status_callback=self._update_status)
        self.image_tab.grid(row=0, column=0, sticky="nsew")
        
    def _create_pdf_tab(self):
        """Aba de ferramentas PDF"""
        tab = self.tabview.tab("📄  PDF Tools")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        
        self.pdf_tab = PDFToolsTab(tab, status_callback=self._update_status)
        self.pdf_tab.grid(row=0, column=0, sticky="nsew")
        
    def _create_settings_tab(self):
        """Aba de configurações"""
        tab = self.tabview.tab("⚙️  Configurações")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        
        self.settings_tab = SettingsTab(tab)
        self.settings_tab.grid(row=0, column=0, sticky="nsew")
        
    def _create_status_bar(self):
        """Barra de status inferior"""
        status_bar = ctk.CTkFrame(self, height=28, corner_radius=0)
        status_bar.grid(row=2, column=0, sticky="ew", padx=0, pady=0)
        status_bar.grid_columnconfigure(0, weight=1)
        status_bar.grid_propagate(False)
        
        self.status_label = ctk.CTkLabel(
            status_bar,
            text="✅ Aplicação pronta para uso",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.status_label.grid(row=0, column=0, sticky="w", padx=15)
        
        self.version_label = ctk.CTkLabel(
            status_bar,
            text="v2.0.0  |  Conversor Universal  |  yt-dlp & Pillow",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        self.version_label.grid(row=0, column=1, sticky="e", padx=15)
        
    def _update_status(self, message: str):
        """Atualiza barra de status"""
        self.status_label.configure(text=message)
        
    def _toggle_theme(self):
        """Alterna tema claro/escuro"""
        new_theme = "light" if self.theme_var.get() == "dark" else "dark"
        self.theme_var.set(new_theme)
        ctk.set_appearance_mode(new_theme)
        
    def _show_about(self):
        """Diálogo de sobre"""
        about_text = """🛠️ Conversor Universal v2.0.0

Ferramenta completa para automação de mídia:
• 🎬 Video Downloader (YouTube, TikTok, Instagram, Twitter, Vimeo, +1000 sites)
• 🖼️ Conversor de Imagens (PNG, JPG, PDF, WebP, TIFF, BMP, ICO, GIF)
• 📄 Ferramentas PDF (Merge, Split, Compress, Imagens→PDF)
• ⚙️ Configurações e temas personalizáveis

Tecnologias: CustomTkinter, yt-dlp, Pillow, PyMuPDF
Desenvolvido com Python ❤️"""
        
        messagebox.showinfo("Sobre - Conversor Universal", about_text)


if __name__ == "__main__":
    app = MainApp()
    app.mainloop()