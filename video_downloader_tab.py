"""
Video Downloader - Interface Gráfica
Aba para download de vídeos do YouTube e outras plataformas
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import threading
import os
import webbrowser
from typing import Optional, Callable, List, Dict, Any

from downloader import (
    VideoDownloader,
    VideoInfo,
    DownloadProgress,
    format_duration,
    format_filesize,
    format_view_count,
    estimate_format_size,
)


class VideoDownloaderTab(ctk.CTkFrame):
    """Aba de download de vídeos"""
    
    def __init__(self, parent, status_callback: Callable[[str], None] = None):
        super().__init__(parent, fg_color="transparent")
        
        self.parent = parent
        self.status_callback = status_callback
        
        # Instância do downloader
        self.downloader = VideoDownloader()
        self.downloader.set_progress_callback(self._on_download_progress)
        
        # Variáveis
        self.url_var = ctk.StringVar()
        self.output_folder_var = ctk.StringVar(value=self.downloader.download_folder)
        self.format_var = ctk.StringVar(value="best")
        self.audio_only_var = ctk.BooleanVar(value=False)
        self.custom_name_var = ctk.StringVar()
        self.quality_var = ctk.StringVar(value="best")
        
        # Estado
        self.video_info: Optional[VideoInfo] = None
        self.available_formats: List[Dict] = []
        self.is_downloading = False
        self.download_thread: Optional[threading.Thread] = None
        
        # Grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self._create_ui()
        
    def _create_ui(self):
        """Cria interface"""
        # ========== TOP BAR ==========
        top_bar = ctk.CTkFrame(self, height=60, corner_radius=0)
        top_bar.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        top_bar.grid_columnconfigure(1, weight=1)
        top_bar.grid_propagate(False)
        
        ctk.CTkLabel(
            top_bar,
            text="🎬 Video Downloader",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=15)
        
        # Pasta de saída rápida
        folder_frame = ctk.CTkFrame(top_bar, fg_color="transparent")
        folder_frame.grid(row=0, column=2, sticky="e", padx=20)
        
        ctk.CTkButton(
            folder_frame,
            text="📂 Pasta",
            command=self._choose_output_folder,
            width=90,
            height=32
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            folder_frame,
            text="🌐 Abrir Navegador",
            command=lambda: webbrowser.open("https://youtube.com"),
            width=110,
            height=32
        ).pack(side="left", padx=5)
        
        # ========== MAIN CONTENT ==========
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=1, column=0, sticky="nsew", padx=15, pady=15)
        main.grid_columnconfigure(0, weight=2)  # Input + info
        main.grid_columnconfigure(1, weight=1)  # Opções + progresso
        main.grid_rowconfigure(0, weight=1)
        
        # Painel esquerdo - URL e Info do vídeo
        self._create_input_panel(main)
        
        # Painel direito - Opções e Progresso
        self._create_options_panel(main)
        
    def _create_input_panel(self, parent):
        """Painel de entrada de URL e informações do vídeo"""
        panel = ctk.CTkFrame(parent)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(2, weight=1)
        
        # --- URL Input ---
        url_frame = ctk.CTkFrame(panel)
        url_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=15)
        url_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            url_frame,
            text="🔗 Link do Vídeo / Playlist",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=15, pady=(15, 10))
        
        self.url_entry = ctk.CTkEntry(
            url_frame,
            textvariable=self.url_var,
            placeholder_text="Cole a URL do YouTube, Vimeo, Twitter, Instagram, TikTok, etc...",
            height=40,
            font=ctk.CTkFont(size=13)
        )
        self.url_entry.grid(row=1, column=0, columnspan=3, sticky="ew", padx=15, pady=(0, 10))
        self.url_entry.bind("<Return>", lambda e: self._start_download())
        self.url_var.trace_add("write", self._on_url_change)
        
        ctk.CTkButton(
            url_frame,
            text="📋 Colar Link",
            command=self._paste_url,
            height=40,
            width=100,
            font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=1, column=3, padx=(0, 15), pady=(0, 10))
        
        # --- Video Info Display ---
        self.info_frame = ctk.CTkFrame(panel)
        self.info_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 10))
        self.info_frame.grid_columnconfigure(1, weight=1)
        self.info_frame.grid_remove()  # Escondido inicialmente
        
        self.thumbnail_label = ctk.CTkLabel(self.info_frame, text="", width=160, height=90)
        self.thumbnail_label.grid(row=0, column=0, rowspan=4, padx=15, pady=15)
        
        self.title_label = ctk.CTkLabel(
            self.info_frame,
            text="",
            font=ctk.CTkFont(size=14, weight="bold"),
            wraplength=400,
            justify="left"
        )
        self.title_label.grid(row=0, column=1, sticky="w", padx=10, pady=(15, 5))
        
        self.meta_label = ctk.CTkLabel(
            self.info_frame,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="gray",
            justify="left"
        )
        self.meta_label.grid(row=1, column=1, sticky="w", padx=10)
        
        # Formatos disponíveis
        self.format_frame = ctk.CTkFrame(self.info_frame, fg_color="transparent")
        self.format_frame.grid(row=2, column=1, sticky="ew", padx=10, pady=10)
        self.format_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            self.format_frame,
            text="🎬 Formato:",
            font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=(0, 10))
        
        self.format_combo = ctk.CTkComboBox(
            self.format_frame,
            variable=self.format_var,
            values=["best - Melhor qualidade"],
            height=32,
            font=ctk.CTkFont(size=11),
            dropdown_font=ctk.CTkFont(size=11)
        )
        self.format_combo.grid(row=0, column=1, sticky="ew")
        
        # --- Log/Console ---
        log_frame = ctk.CTkFrame(panel)
        log_frame.grid(row=2, column=0, sticky="nsew", padx=15, pady=(0, 15))
        log_frame.grid_columnconfigure(0, weight=1)
        log_frame.grid_rowconfigure(1, weight=1)
        
        log_header = ctk.CTkFrame(log_frame, fg_color="transparent")
        log_header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 0))
        log_header.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            log_header,
            text="📋 Log de Atividade",
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, sticky="w")
        
        ctk.CTkButton(
            log_header,
            text="🗑️ Limpar",
            command=self._clear_log,
            width=60,
            height=24,
            font=ctk.CTkFont(size=10)
        ).grid(row=0, column=2, sticky="e")
        
        self.log_text = ctk.CTkTextbox(
            log_frame,
            font=ctk.CTkFont(family="Consolas", size=11),
            height=200
        )
        self.log_text.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.log_text.configure(state="disabled")
        
    def _create_options_panel(self, parent):
        """Painel de opções e progresso"""
        panel = ctk.CTkFrame(parent)
        panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        panel.grid_columnconfigure(0, weight=1)
        
        # --- Opções de Download ---
        options_frame = ctk.CTkFrame(panel)
        options_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        options_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            options_frame,
            text="⚙️ Opções de Download",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(15, 15))
        
        # Áudio apenas
        ctk.CTkCheckBox(
            options_frame,
            text="🎵 Apenas áudio (MP3)",
            variable=self.audio_only_var,
            command=self._on_audio_only_toggle,
            font=ctk.CTkFont(size=12)
        ).grid(row=1, column=0, sticky="w", padx=15, pady=8)
        
        # Qualidade
        ctk.CTkLabel(options_frame, text="Qualidade Selecionada:", font=ctk.CTkFont(size=12)).grid(
            row=2, column=0, sticky="w", padx=15, pady=(15, 5)
        )
        
        self.quality_combo = ctk.CTkComboBox(
            options_frame,
            variable=self.quality_var,
            values=["best - Melhor", "1080p - Full HD", "720p - HD", "480p - SD", "360p - Baixa", "worst - Menor"],
            height=32,
            font=ctk.CTkFont(size=11),
            command=self._update_size_label
        )
        self.quality_combo.grid(row=3, column=0, sticky="ew", padx=15, pady=(0, 5))
        
        # Previsão de Tamanho
        self.size_estimate_label = ctk.CTkLabel(
            options_frame,
            text="📊 Previsão de Tamanho: --",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#2CC985"
        )
        self.size_estimate_label.grid(row=4, column=0, sticky="w", padx=15, pady=(0, 10))
        
        # Nome personalizado
        ctk.CTkLabel(options_frame, text="Nome do arquivo (opcional):", font=ctk.CTkFont(size=12)).grid(
            row=5, column=0, sticky="w", padx=15, pady=(10, 5)
        )
        
        ctk.CTkEntry(
            options_frame,
            textvariable=self.custom_name_var,
            placeholder_text="Deixe vazio para usar título original",
            height=32,
            font=ctk.CTkFont(size=11)
        ).grid(row=6, column=0, sticky="ew", padx=15, pady=(0, 15))
        
        # Pasta de saída
        folder_frame = ctk.CTkFrame(options_frame, fg_color="transparent")
        folder_frame.grid(row=6, column=0, sticky="ew", padx=15, pady=(0, 15))
        folder_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(folder_frame, text="📂 Pasta de saída:", font=ctk.CTkFont(size=12)).grid(
            row=0, column=0, sticky="w"
        )
        
        path_entry_frame = ctk.CTkFrame(folder_frame, fg_color="transparent")
        path_entry_frame.grid(row=1, column=0, sticky="ew", pady=5)
        path_entry_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkEntry(
            path_entry_frame,
            textvariable=self.output_folder_var,
            height=32,
            font=ctk.CTkFont(size=11)
        ).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        ctk.CTkButton(
            path_entry_frame,
            text="📁",
            command=self._choose_output_folder,
            width=36,
            height=32
        ).grid(row=0, column=1)
        
        # --- Progresso ---
        progress_frame = ctk.CTkFrame(panel)
        progress_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=10)
        progress_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            progress_frame,
            text="📊 Progresso",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(15, 10))
        
        # Barra de progresso
        self.progress_bar = ctk.CTkProgressBar(progress_frame, height=12)
        self.progress_bar.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 10))
        self.progress_bar.set(0)
        
        # Info de progresso
        self.progress_info = ctk.CTkLabel(
            progress_frame,
            text="Aguardando...",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.progress_info.grid(row=2, column=0, sticky="w", padx=15, pady=(0, 5))
        
        self.speed_label = ctk.CTkLabel(
            progress_frame,
            text="",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#2CC985"
        )
        self.speed_label.grid(row=3, column=0, sticky="w", padx=15, pady=(0, 5))
        
        self.eta_label = ctk.CTkLabel(
            progress_frame,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.eta_label.grid(row=4, column=0, sticky="w", padx=15, pady=(0, 15))
        
        # --- Botões de Ação ---
        btn_frame = ctk.CTkFrame(panel, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)
        
        self.download_btn = ctk.CTkButton(
            btn_frame,
            text="⬇️ BAIXAR VÍDEO",
            command=self._start_download,
            height=48,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#2CC985",
            hover_color="#25A36B"
        )
        self.download_btn.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        self.cancel_btn = ctk.CTkButton(
            btn_frame,
            text="❌ CANCELAR",
            command=self._cancel_download,
            height=48,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#E04B4B",
            hover_color="#C0392B",
            state="disabled"
        )
        self.cancel_btn.grid(row=0, column=1, sticky="ew", padx=(5, 0))
        
        # Botão playlist
        self.playlist_btn = ctk.CTkButton(
            panel,
            text="📑 BAIXAR PLAYLIST COMPLETA",
            command=self._download_playlist,
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#8B5CF6",
            hover_color="#7C3AED"
        )
        self.playlist_btn.grid(row=3, column=0, sticky="ew", padx=10, pady=(0, 10))
        
        # Abrir pasta
        ctk.CTkButton(
            panel,
            text="📂 Abrir Pasta de Downloads",
            command=self._open_download_folder,
            height=36,
            font=ctk.CTkFont(size=11)
        ).grid(row=4, column=0, sticky="ew", padx=10, pady=(0, 10))
        
    def _paste_url(self):
        """Cola URL do clipboard e aciona prévia automática"""
        try:
            url = self.clipboard_get()
            if url:
                self.url_var.set(url.strip())
                self._log(f"📋 URL colada: {url[:80]}...")
                self._auto_fetch_info()
        except Exception:
            pass

    def _on_url_change(self, *args):
        """Dispara auto-detecção em segundo plano com debounce"""
        if hasattr(self, '_auto_timer') and self._auto_timer:
            try:
                self.after_cancel(self._auto_timer)
            except Exception:
                pass
        self._auto_timer = self.after(600, self._auto_fetch_info)

    def _auto_fetch_info(self):
        """Identifica informações do vídeo silenciosamente em segundo plano"""
        url = self.url_var.get().strip()
        if not (url.startswith("http://") or url.startswith("https://")):
            return
            
        self._log(f"🔍 Identificando link em segundo plano...")
        
        def fetch():
            try:
                info = self.downloader.get_video_info(url)
                self.after(0, lambda: self._show_video_info(info))
            except Exception as e:
                self.after(0, lambda: self._log("ℹ️ Link pronto para download direto"))
                
        threading.Thread(target=fetch, daemon=True).start()
        
    def _show_video_info(self, info: VideoInfo):
        """Mostra informações do vídeo"""
        self.video_info = info
        
        # Atualizar UI
        self.title_label.configure(text=info.title)
        
        meta = f"👤 {info.uploader}  •  ⏱️ {format_duration(info.duration)}  •  👁️ {format_view_count(info.view_count)} visualizações"
        self.meta_label.configure(text=meta)
        
        # Formatos específicos
        format_options = ["best - Melhor qualidade (automático)"]
        self.available_formats = []
        seen_res = set()
        
        for f in info.formats:
            if f.get('vcodec') != 'none' and f.get('height'):
                res = f"{f['height']}p"
                if res not in seen_res:
                    seen_res.add(res)
                    note = f.get('format_note', '')
                    ext = f.get('ext', 'mp4')
                    bytes_est = estimate_format_size(f, info.formats, info.duration)
                    size_str = format_filesize(bytes_est)
                    label = f"{res} ({ext}) - {note} - {size_str}"
                    format_options.append(label)
                    self.available_formats.append({
                        'label': label,
                        'format_id': f.get('format_id'),
                        'height': f.get('height'),
                        'ext': ext,
                        'bytes': bytes_est
                    })
        
        # Áudio apenas
        for f in info.formats:
            if f.get('acodec') != 'none' and f.get('vcodec') == 'none':
                ext = f.get('ext', 'm4a')
                bitrate = f.get('abr', 0)
                bytes_est = estimate_format_size(f, info.formats, info.duration)
                size_str = format_filesize(bytes_est)
                label = f"🎵 Áudio apenas ({ext}) - {bitrate}kbps - {size_str}"
                format_options.append(label)
                self.available_formats.append({
                    'label': label,
                    'format_id': f.get('format_id'),
                    'audio_only': True,
                    'ext': ext,
                    'bytes': bytes_est
                })
                break
        
        self.format_combo.configure(values=format_options, command=self._on_format_combo_change)
        self.format_var.set(format_options[0])
        
        # Calcular estimativas para qualidades padrão
        quality_presets = [
            ("best", "best - Melhor", None),
            ("1080p", "1080p - Full HD", 1080),
            ("720p", "720p - HD", 720),
            ("480p", "480p - SD", 480),
            ("360p", "360p - Baixa", 360),
            ("worst", "worst - Menor", 0)
        ]
        
        new_quality_values = []
        self.quality_sizes = {}
        
        for q_id, q_label, target_h in quality_presets:
            est_b = 0
            if target_h is not None and target_h > 0:
                for f in info.formats:
                    if f.get('height') and f.get('height') <= target_h:
                        est_b = estimate_format_size(f, info.formats, info.duration)
                        break
            elif q_id == "best":
                for f in info.formats:
                    b = estimate_format_size(f, info.formats, info.duration)
                    if b > est_b:
                        est_b = b
            elif q_id == "worst":
                valid_sizes = [estimate_format_size(f, info.formats, info.duration) for f in info.formats if f.get('vcodec') != 'none']
                est_b = min(valid_sizes) if valid_sizes else 0
                
            size_str = format_filesize(est_b) if est_b > 0 else ""
            display_val = f"{q_label} ({size_str})" if size_str else q_label
            new_quality_values.append(display_val)
            self.quality_sizes[q_label] = size_str
            self.quality_sizes[display_val] = size_str
            
        self.quality_combo.configure(values=new_quality_values)
        if new_quality_values:
            self.quality_var.set(new_quality_values[0])
            
        self._update_size_label()
        
        # Carregar Thumbnail em segundo plano (com fallback silencioso)
        if info.thumbnail:
            self.thumbnail_label.configure(text="🎬", font=ctk.CTkFont(size=24))
            
            def load_thumbnail(url):
                try:
                    import urllib.request
                    import io
                    from PIL import Image
                    
                    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
                    with urllib.request.urlopen(req, timeout=4) as resp:
                        data = resp.read()
                    
                    img = Image.open(io.BytesIO(data))
                    img.thumbnail((160, 90), Image.Resampling.LANCZOS)
                    ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
                    
                    self.after(0, lambda: self._set_thumbnail(ctk_img))
                except Exception:
                    self.after(0, lambda: self.thumbnail_label.configure(text="🎬\nVídeo", font=ctk.CTkFont(size=12)))
                    
            threading.Thread(target=load_thumbnail, args=(info.thumbnail,), daemon=True).start()
        else:
            self.thumbnail_label.configure(text="🎬\nVídeo", font=ctk.CTkFont(size=14))
        
        # Mostrar frame de info
        self.info_frame.grid()
        
        self.download_btn.configure(state="normal", text="⬇️ BAIXAR VÍDEO")
        self._log(f"✅ Info obtida: {info.title[:60]}...")

    def _set_thumbnail(self, ctk_img):
        """Define a imagem da thumbnail na UI"""
        self._thumbnail_ref = ctk_img
        self.thumbnail_label.configure(image=ctk_img, text="")
        
    def _on_format_combo_change(self, value: str):
        """Atualiza a previsão quando o usuário escolhe um formato específico"""
        self._update_size_label()

    def _update_size_label(self, selected_val=None):
        """Atualiza a label de previsão de tamanho"""
        if self.audio_only_var.get():
            if self.video_info:
                best_audio_b = 0
                for f in self.video_info.formats:
                    if f.get('acodec') != 'none' and f.get('vcodec') == 'none':
                        b = estimate_format_size(f, self.video_info.formats, self.video_info.duration)
                        if b > best_audio_b:
                            best_audio_b = b
                            
                if not best_audio_b and self.video_info.duration:
                    best_audio_b = int(192 * 1000 * self.video_info.duration / 8)
                    
                sz_str = format_filesize(best_audio_b)
                self.size_estimate_label.configure(text=f"📊 Previsão de Tamanho (Áudio MP3): {sz_str}")
            else:
                self.size_estimate_label.configure(text="📊 Previsão de Tamanho: Áudio MP3")
            return

        selected_quality = self.quality_var.get()
        selected_format = self.format_var.get()

        if selected_format and "best -" not in selected_format:
            for fmt in getattr(self, 'available_formats', []):
                if fmt['label'] == selected_format:
                    sz = format_filesize(fmt.get('bytes', 0))
                    self.size_estimate_label.configure(text=f"📊 Previsão de Tamanho: {sz}")
                    return

        if hasattr(self, 'quality_sizes') and selected_quality in self.quality_sizes:
            sz = self.quality_sizes[selected_quality]
            if sz:
                self.size_estimate_label.configure(text=f"📊 Previsão de Tamanho Estimado: {sz}")
                return

        self.size_estimate_label.configure(text="📊 Previsão de Tamanho: Qualidade padrão (Best)")
        
    def _fetch_error(self, error: str):
        """Erro silencioso ou leve ao buscar info"""
        self.download_btn.configure(state="normal", text="⬇️ BAIXAR VÍDEO")
        self._log(f"⚠️ Aviso de prévia: {error}")
        
    def _on_audio_only_toggle(self):
        """Toggle modo apenas áudio"""
        if self.audio_only_var.get():
            self.format_combo.configure(state="disabled")
            self.quality_combo.configure(state="disabled")
        else:
            self.format_combo.configure(state="normal")
            self.quality_combo.configure(state="normal")
        self._update_size_label()
            
    def _choose_output_folder(self):
        """Escolhe pasta de download"""
        folder = filedialog.askdirectory(
            title="Selecionar Pasta de Download",
            initialdir=self.output_folder_var.get()
        )
        if folder:
            self.output_folder_var.set(folder)
            self.downloader.download_folder = folder
            self._log(f"📂 Pasta alterada: {folder}")
            
    def _open_download_folder(self):
        """Abre pasta de downloads"""
        folder = self.output_folder_var.get()
        if os.path.exists(folder):
            os.startfile(folder)
        else:
            messagebox.showwarning("Aviso", "Pasta não existe")
            
    def _start_download(self):
        """Inicia download diretamente (sem precisar de Obter Info prévio)"""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Aviso", "Digite ou cole uma URL antes de baixar")
            return
            
        if self.is_downloading:
            return
            
        # Determinar formato
        format_id = None
        audio_only = self.audio_only_var.get()
        quality = self.quality_var.get().split(" - ")[0]
        
        if not audio_only and hasattr(self, 'available_formats'):
            selected_format = self.format_var.get()
            for fmt in getattr(self, 'available_formats', []):
                if fmt['label'] == selected_format and not fmt.get('audio_only'):
                    format_id = fmt['format_id']
                    break
        
        # Atualizar pasta
        self.downloader.download_folder = self.output_folder_var.get()
        Path(self.output_folder_var.get()).mkdir(parents=True, exist_ok=True)
        
        # UI
        self.is_downloading = True
        self.download_btn.configure(state="disabled", text="⏳ BAIXANDO...")
        self.cancel_btn.configure(state="normal")
        self.progress_bar.set(0)
        self.progress_info.configure(text="Iniciando download...")
        self.speed_label.configure(text="")
        self.eta_label.configure(text="")
        
        title_log = self.video_info.title[:60] if self.video_info else url[:60]
        self._log(f"⬇️ Iniciando download: {title_log}...")
        
        def download():
            try:
                result = self.downloader.download_video(
                    url,
                    format_id=format_id,
                    audio_only=audio_only,
                    quality=quality,
                    custom_filename=self.custom_name_var.get().strip() or None
                )
                self.after(0, lambda: self._download_finished(result))
            except Exception as e:
                self.after(0, lambda: self._download_error(str(e)))
                
        self.download_thread = threading.Thread(target=download, daemon=True)
        self.download_thread.start()
        
    def _download_playlist(self):
        """Baixa playlist completa"""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Aviso", "Digite a URL da playlist")
            return
            
        if "playlist" not in url.lower() and "list=" not in url.lower():
            if not messagebox.askyesno("Confirmar", "Esta URL não parece ser uma playlist. Continuar mesmo assim?"):
                return
                
        if self.is_downloading:
            return
            
        audio_only = self.audio_only_var.get()
        quality = self.quality_var.get().split(" - ")[0]
        
        self.downloader.download_folder = self.output_folder_var.get()
        Path(self.output_folder_var.get()).mkdir(parents=True, exist_ok=True)
        
        self.is_downloading = True
        self.playlist_btn.configure(state="disabled", text="⏳ BAIXANDO PLAYLIST...")
        self.cancel_btn.configure(state="normal")
        self.progress_bar.set(0)
        self.progress_info.configure(text="Iniciando download da playlist...")
        
        def download():
            try:
                result = self.downloader.download_playlist(
                    url,
                    audio_only=audio_only,
                    quality=quality,
                    progress_callback=lambda p: self.after(0, lambda: self._on_download_progress(p))
                )
                self.after(0, lambda: self._playlist_finished(result))
            except Exception as e:
                self.after(0, lambda: self._download_error(str(e)))
                
        threading.Thread(target=download, daemon=True).start()
        
    def _cancel_download(self):
        """Cancela download"""
        self.downloader.cancel()
        self._log("❌ Cancelando download...")
        
    def _on_download_progress(self, progress: DownloadProgress):
        """Atualiza progresso"""
        self.progress_bar.set(progress.percent / 100)
        self.progress_info.configure(text=f"{progress.filename} - {progress.percent:.1f}%")
        self.speed_label.configure(text=f"📥 {progress.speed}  •  📦 {progress.downloaded} / {progress.total}")
        self.eta_label.configure(text=f"⏱️ Tempo estimado: {progress.eta}")
        
        if progress.status == 'finished':
            self.progress_info.configure(text=f"✅ Concluído: {progress.filename}")
            
    def _download_finished(self, result: Dict):
        """Download finalizado"""
        self.is_downloading = False
        self.download_btn.configure(state="normal", text="⬇️ BAIXAR VÍDEO")
        self.cancel_btn.configure(state="disabled")
        self.playlist_btn.configure(state="normal", text="📑 BAIXAR PLAYLIST COMPLETA")
        
        if result['success']:
            self.progress_bar.set(1)
            self.progress_info.configure(text="✅ Download concluído!")
            self.speed_label.configure(text="")
            self.eta_label.configure(text="")
            
            self._log(f"✅ Salvo: {result['filepath']}")
            
            if messagebox.askyesno("Sucesso", f"Download concluído!\n\nArquivo: {result['filepath']}\n\nAbrir pasta?"):
                self._open_download_folder()
        else:
            self.progress_bar.set(0)
            self.progress_info.configure(text="❌ Falhou")
            self._log(f"❌ Erro: {result['message']}")
            messagebox.showerror("Erro no Download", result['message'])
            
    def _playlist_finished(self, result: Dict):
        """Playlist finalizada"""
        self.is_downloading = False
        self.playlist_btn.configure(state="normal", text="📑 BAIXAR PLAYLIST COMPLETA")
        self.cancel_btn.configure(state="disabled")
        
        if result['success']:
            self.progress_bar.set(1)
            self.progress_info.configure(text="✅ Playlist baixada!")
            self._log("✅ Playlist concluída")
            messagebox.showinfo("Sucesso", "Playlist baixada com sucesso!")
        else:
            self._log(f"❌ Erro: {result['message']}")
            messagebox.showerror("Erro", result['message'])
            
    def _download_error(self, error: str):
        """Erro no download"""
        self.is_downloading = False
        self.download_btn.configure(state="normal", text="⬇️ BAIXAR VÍDEO")
        self.playlist_btn.configure(state="normal", text="📑 BAIXAR PLAYLIST COMPLETA")
        self.cancel_btn.configure(state="disabled")
        self.progress_bar.set(0)
        self.progress_info.configure(text="❌ Erro")
        self._log(f"❌ Erro: {error}")
        messagebox.showerror("Erro", f"Erro no download:\n{error}")
        
    def _log(self, message: str):
        """Adiciona mensagem ao log"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"[{timestamp}] {message}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")
        
        if self.status_callback:
            self.status_callback(message)
            
    def _clear_log(self):
        """Limpa log"""
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")


# Teste standalone
if __name__ == "__main__":
    import customtkinter as ctk
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    root = ctk.CTk()
    root.title("Video Downloader Test")
    root.geometry("1000x700")
    
    tab = VideoDownloaderTab(root)
    tab.pack(fill="both", expand=True)
    
    root.mainloop()