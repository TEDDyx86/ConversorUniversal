"""
Image Converter Tab - Versão Frame-based para usar nas abas
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
import threading
from typing import List, Optional, Callable

from converter import (
    ImageConverter,
    ConversionProgress,
    get_supported_output_formats,
    get_format_description,
    validate_image_file,
)


class ImageConverterTab(ctk.CTkFrame):
    """Aba de conversão de imagens (versão Frame)"""
    
    def __init__(self, parent, status_callback: Callable[[str], None] = None):
        super().__init__(parent, fg_color="transparent")
        self.status_callback = status_callback
        
        # Instância do conversor
        self.converter = ImageConverter()
        
        # Variáveis
        self.selected_files: List[str] = []
        self.output_format_var = ctk.StringVar(value="PNG")
        self.quality_var = ctk.IntVar(value=95)
        self.dpi_var = ctk.StringVar(value="300")
        self.merge_pdf_var = ctk.BooleanVar(value=False)
        self.pdf_name_var = ctk.StringVar(value="")
        self.pdf_page_size_var = ctk.StringVar(value="A4")
        self.pdf_margin_var = ctk.IntVar(value=20)
        self.resize_var = ctk.BooleanVar(value=False)
        self.resize_width_var = ctk.StringVar(value="1920")
        self.resize_height_var = ctk.StringVar(value="1080")
        self.maintain_aspect_var = ctk.BooleanVar(value=True)
        self.output_folder_var = ctk.StringVar(value=self.converter.output_folder)
        
        # Estado
        self.is_converting = False
        self.conversion_thread: Optional[threading.Thread] = None
        
        # Grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self._create_ui()
        
    def _create_ui(self):
        """Cria interface"""
        # Layout principal: 2 colunas
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main.grid_columnconfigure(0, weight=2)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(0, weight=1)
        
        # === PAINEL ESQUERDO: ARQUIVOS ==
        self.left = ctk.CTkFrame(main)
        self.left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.left.grid_columnconfigure(0, weight=1)
        self.left.grid_rowconfigure(1, weight=1)
        left = self.left

        # Toolbar
        toolbar = ctk.CTkFrame(self.left, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkLabel(
            toolbar,
            text="📋 Arquivos para Conversão",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(side="left", padx=10, pady=10)
        
        self.file_count_label = ctk.CTkLabel(
            toolbar,
            text="0 arquivos",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.file_count_label.pack(side="right", padx=10)
        
        btn_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        btn_frame.pack(side="right", padx=10)
        
        ctk.CTkButton(
            btn_frame,
            text="➕ Adicionar",
            command=self._add_files_dialog,
            height=32,
            width=100
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            btn_frame,
            text="🗑️ Limpar",
            command=self._clear_files,
            height=32,
            width=80,
            fg_color="#E04B4B",
            hover_color="#C0392B"
        ).pack(side="left", padx=2)
        
        # Área de drop + lista
        self.drop_frame = ctk.CTkFrame(left, border_width=2, border_color="#3A7EBF")
        self.drop_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.drop_frame.grid_columnconfigure(0, weight=1)
        self.drop_frame.grid_rowconfigure(0, weight=1)
        
        # Drop label (quando vazio)
        self.drop_label = ctk.CTkLabel(
            self.drop_frame,
            text="📁\nArraste arquivos aqui\nou clique em 'Adicionar'",
            font=ctk.CTkFont(size=16),
            text_color="gray"
        )
        self.drop_label.grid(row=0, column=0, sticky="nsew")
        
        # Treeview (quando tem arquivos)
        self._create_file_tree()
        
        # Drag & drop
        self._setup_drag_drop()
        
        # === PAINEL DIREITO: CONFIGURAÇÕES ===
        right = ctk.CTkScrollableFrame(main, width=380)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right.grid_columnconfigure(0, weight=1)
        
        self._create_settings_panel(right)
        
    def _create_file_tree(self):
            """Cria treeview para lista de arquivos"""
            import tkinter.ttk as ttk

            self.tree_frame = ctk.CTkFrame(self.drop_frame, fg_color="transparent")
            self.tree_frame.grid_columnconfigure(0, weight=1)
            self.tree_frame.grid_rowconfigure(0, weight=1)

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

            self.file_tree.heading("preview", text="🖼", anchor="center")
            self.file_tree.heading("name", text="Nome", anchor="w")
            self.file_tree.heading("format", text="Formato", anchor="center")
            self.file_tree.heading("size", text="Tamanho", anchor="center")
            self.file_tree.heading("dimensions", text="Dimensões", anchor="center")
            self.file_tree.heading("status", text="Status", anchor="center")

            self.file_tree.column("preview", width=40, anchor="center", stretch=False)
            self.file_tree.column("name", width=200, anchor="w", stretch=True)
            self.file_tree.column("format", width=80, anchor="center", stretch=False)
            self.file_tree.column("size", width=100, anchor="center", stretch=False)
            self.file_tree.column("dimensions", width=120, anchor="center", stretch=False)
            self.file_tree.column("status", width=100, anchor="center", stretch=False)

            scrollbar = ctk.CTkScrollbar(self.tree_frame, command=self.file_tree.yview)
            self.file_tree.configure(yscrollcommand=scrollbar.set)

            self.file_tree.grid(row=0, column=0, sticky="nsew")
            scrollbar.grid(row=0, column=1, sticky="ns")

            self.file_tree.bind("<Double-1>", lambda e: self._preview_selected())
            self.file_tree.bind("<Delete>", lambda e: self._remove_selected())

            # Botões de ação na lista
            list_actions = ctk.CTkFrame(self.left, fg_color="transparent")
            list_actions.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))

            ctk.CTkButton(list_actions, text="⬆ Subir", command=self._move_up, width=80, height=30).pack(side="left", padx=2)
            ctk.CTkButton(list_actions, text="⬇ Descer", command=self._move_down, width=80, height=30).pack(side="left", padx=2)
            ctk.CTkButton(list_actions, text="🗑 Remover", command=self._remove_selected, width=80, height=30, fg_color="#E04B4B").pack(side="left", padx=2)
            ctk.CTkButton(list_actions, text="🔍 Preview", command=self._preview_selected, width=90, height=30).pack(side="right", padx=2)
        
    def _setup_drag_drop(self):
        # Drag and drop disabled for simplicity; using button to add files
        pass
            
    def _on_drop(self, event):
        self._on_drag_leave(event)
        files = self._parse_drop(event.data)
        self._add_files(files)
        
    def _on_drag_enter(self, event):
        self.drop_frame.configure(border_color="#2CC985", border_width=3)
        if not self.selected_files:
            self.drop_label.configure(text="📥 Solte os arquivos aqui")
            
    def _on_drag_leave(self, event):
        self.drop_frame.configure(border_color="#3A7EBF", border_width=2)
        if not self.selected_files:
            self.drop_label.configure(text="📁\nArraste arquivos aqui\nou clique em 'Adicionar'")
            
    def _parse_drop(self, data: str) -> List[str]:
        files = []
        for part in data.split('} {'):
            part = part.strip('{}')
            if Path(part).exists():
                files.append(part)
        if not files and Path(data.strip('{}')).exists():
            files.append(data.strip('{}'))
        return files
        
    def _create_settings_panel(self, parent):
        """Painel de configurações à direita"""
        # Formato de saída
        fmt_frame = ctk.CTkFrame(parent)
        fmt_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(fmt_frame, text="📄 Formato de Saída", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=15, pady=(15, 5))
        
        self.format_combo = ctk.CTkComboBox(
            fmt_frame,
            values=get_supported_output_formats(),
            variable=self.output_format_var,
            command=self._on_format_change,
            height=36,
            font=ctk.CTkFont(size=13)
        )
        self.format_combo.pack(fill="x", padx=15, pady=(0, 10))
        
        self.format_desc = ctk.CTkLabel(fmt_frame, text=get_format_description("PNG"), text_color="gray", font=ctk.CTkFont(size=11))
        self.format_desc.pack(anchor="w", padx=15, pady=(0, 15))
        
        # PDF merge
        self.pdf_merge_check = ctk.CTkCheckBox(
            fmt_frame,
            text="📄 Juntar em PDF multipágina",
            variable=self.merge_pdf_var,
            font=ctk.CTkFont(size=12)
        )
        self.pdf_merge_check.pack(anchor="w", padx=15, pady=(0, 15))
        
        # Qualidade
        qual_frame = ctk.CTkFrame(parent)
        qual_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(qual_frame, text="🎨 Qualidade / DPI", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=15, pady=(15, 10))
        
        # Quality slider
        ctk.CTkLabel(qual_frame, text="Qualidade (JPEG/WebP):", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=15)
        
        q_frame = ctk.CTkFrame(qual_frame, fg_color="transparent")
        q_frame.pack(fill="x", padx=15, pady=(0, 10))
        q_frame.grid_columnconfigure(0, weight=1)
        
        self.quality_slider = ctk.CTkSlider(q_frame, from_=10, to=100, variable=self.quality_var, command=self._on_quality_change)
        self.quality_slider.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        self.quality_label = ctk.CTkLabel(q_frame, text="95%", font=ctk.CTkFont(size=13, weight="bold"), width=50)
        self.quality_label.grid(row=0, column=1)
        
        # DPI
        ctk.CTkLabel(qual_frame, text="DPI (PDF/TIFF):", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=15, pady=(10, 0))
        
        ctk.CTkComboBox(
            qual_frame,
            values=["72", "150", "200", "300", "600"],
            variable=self.dpi_var,
            height=32,
            width=120
        ).pack(anchor="w", padx=15, pady=(5, 15))
        
        # Redimensionamento
        resize_frame = ctk.CTkFrame(parent)
        resize_frame.pack(fill="x", padx=10, pady=10)
        
        header = ctk.CTkFrame(resize_frame, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 5))
        
        ctk.CTkLabel(header, text="📏 Redimensionar", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        
        ctk.CTkCheckBox(
            header,
            text="Ativar",
            variable=self.resize_var,
            command=self._on_resize_toggle,
            font=ctk.CTkFont(size=12)
        ).pack(side="right")
        
        dim_frame = ctk.CTkFrame(resize_frame, fg_color="transparent")
        dim_frame.pack(fill="x", padx=15, pady=5)
        
        self.resize_w_entry = ctk.CTkEntry(dim_frame, textvariable=self.resize_width_var, placeholder_text="Largura", width=100, height=32)
        self.resize_w_entry.pack(side="left", padx=(0, 5))
        
        ctk.CTkLabel(dim_frame, text="×", font=ctk.CTkFont(size=18)).pack(side="left", padx=5)
        
        self.resize_h_entry = ctk.CTkEntry(dim_frame, textvariable=self.resize_height_var, placeholder_text="Altura", width=100, height=32)
        self.resize_h_entry.pack(side="left", padx=5)
        
        ctk.CTkLabel(dim_frame, text="px", font=ctk.CTkFont(size=12)).pack(side="left", padx=5)
        
        ctk.CTkCheckBox(
            resize_frame,
            text="Manter proporção",
            variable=self.maintain_aspect_var,
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=15, pady=(5, 15))
        
        # Presets
        preset_frame = ctk.CTkFrame(resize_frame, fg_color="transparent")
        preset_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        ctk.CTkLabel(preset_frame, text="Presets:", font=ctk.CTkFont(size=11)).pack(side="left", padx=(0, 5))
        
        for name, w, h in [("720p", "1280", "720"), ("1080p", "1920", "1080"), ("4K", "3840", "2160"), ("IG Post", "1080", "1080"), ("IG Story", "1080", "1920")]:
            ctk.CTkButton(
                preset_frame,
                text=name,
                command=lambda w=w, h=h: self._set_preset(w, h),
                width=60,
                height=26,
                font=ctk.CTkFont(size=10)
            ).pack(side="left", padx=2)
        
        self._on_resize_toggle()
        
        # Pasta de saída
        out_frame = ctk.CTkFrame(parent)
        out_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(out_frame, text="📂 Pasta de Saída", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=15, pady=(15, 5))
        
        path_frame = ctk.CTkFrame(out_frame, fg_color="transparent")
        path_frame.pack(fill="x", padx=15, pady=(0, 15))
        path_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkEntry(path_frame, textvariable=self.output_folder_var, height=36).grid(row=0, column=0, sticky="ew", padx=(0, 10))
        ctk.CTkButton(path_frame, text="📁", command=self._choose_output_folder, width=44, height=36).grid(row=0, column=1)
        
        # Botão converter
        self.convert_btn = ctk.CTkButton(
            parent,
            text="🚀 INICIAR CONVERSÃO",
            command=self._start_conversion,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#2CC985",
            hover_color="#25A36B",
            state="disabled"
        )
        self.convert_btn.pack(fill="x", padx=10, pady=20)
        
        # Progress
        self.progress_bar = ctk.CTkProgressBar(parent, height=8)
        self.progress_bar.pack(fill="x", padx=10, pady=(0, 5))
        self.progress_bar.set(0)
        
        self.progress_label = ctk.CTkLabel(parent, text="Aguardando arquivos...", font=ctk.CTkFont(size=12), text_color="gray")
        self.progress_label.pack(anchor="w", padx=10)
        
    def _add_files_dialog(self):
        filetypes = [
            ("Imagens", " ".join(f"*{ext}" for ext in [".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".tif", ".gif", ".ico", ".pdf"])),
            ("Todos", "*.*")
        ]
        files = filedialog.askopenfilenames(title="Selecionar Imagens", filetypes=filetypes)
        if files:
            self._add_files(list(files))
            
    def _add_files(self, filepaths: List[str]):
        added = 0
        for fp in filepaths:
            path = Path(fp)
            if path.is_file() and validate_image_file(str(path)):
                if str(path) not in self.selected_files:
                    self.selected_files.append(str(path))
                    added += 1
            elif path.is_dir():
                for ext in [".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".tif", ".gif", ".ico", ".pdf"]:
                    for f in path.rglob(f"*{ext}"):
                        if validate_image_file(str(f)) and str(f) not in self.selected_files:
                            self.selected_files.append(str(f))
                            added += 1
                            
        if added:
            self._update_file_list()
            self._set_status(f"✅ {added} arquivo(s) adicionado(s)")
        else:
            self._set_status("⚠️ Nenhum arquivo válido encontrado")
            
    def _clear_files(self):
        if self.selected_files and messagebox.askyesno("Confirmar", "Remover todos os arquivos?"):
            self.selected_files.clear()
            self._update_file_list()
            self._set_status("🗑️ Lista limpa")
            
    def _update_file_list(self):
        if self.selected_files:
            self.drop_label.grid_remove()
            self.tree_frame.grid(row=0, column=0, sticky="nsew")
            
            # Limpar tree
            for item in self.file_tree.get_children():
                self.file_tree.delete(item)
                
            # Adicionar arquivos
            for i, fp in enumerate(self.selected_files):
                try:
                    info = self.converter.get_image_info(fp)
                    self.file_tree.insert("", "end", values=(
                        "🖼",
                        info.filename,
                        info.format,
                        info.filesize_str,
                        f"{info.size[0]}×{info.size[1]}",
                        "✅ Pronto"
                    ), tags=(str(i),))
                except Exception as e:
                    self.file_tree.insert("", "end", values=(
                        "❌",
                        Path(fp).name,
                        "Erro",
                        "-",
                        "-",
                        f"Erro: {e}"
                    ), tags=(str(i),))
        else:
            self.tree_frame.grid_remove()
            self.drop_label.grid(row=0, column=0, sticky="nsew")
            
        self.file_count_label.configure(text=f"{len(self.selected_files)} arquivo(s)")
        self.convert_btn.configure(state="normal" if self.selected_files and not self.is_converting else "disabled")
        
    def _remove_selected(self):
        selection = self.file_tree.selection()
        if selection:
            indices = sorted([self.file_tree.index(item) for item in selection], reverse=True)
            for idx in indices:
                if idx < len(self.selected_files):
                    self.selected_files.pop(idx)
            self._update_file_list()
            
    def _move_up(self):
        selection = self.file_tree.selection()
        if selection:
            idx = self.file_tree.index(selection[0])
            if idx > 0:
                self.selected_files[idx], self.selected_files[idx-1] = self.selected_files[idx-1], self.selected_files[idx]
                self._update_file_list()
                self.file_tree.selection_set(self.file_tree.get_children()[idx-1])
                
    def _move_down(self):
        selection = self.file_tree.selection()
        if selection:
            idx = self.file_tree.index(selection[0])
            if idx < len(self.selected_files) - 1:
                self.selected_files[idx], self.selected_files[idx+1] = self.selected_files[idx+1], self.selected_files[idx]
                self._update_file_list()
                self.file_tree.selection_set(self.file_tree.get_children()[idx+1])
                
    def _preview_selected(self):
        selection = self.file_tree.selection()
        if selection:
            idx = self.file_tree.index(selection[0])
            if idx < len(self.selected_files):
                self._show_preview(self.selected_files[idx])
                
    def _show_preview(self, filepath: str):
        from PIL import Image
        preview = ctk.CTkToplevel(self)
        preview.title(f"🖼️ Preview - {Path(filepath).name}")
        preview.geometry("600x500")
        preview.transient(self)
        
        try:
            with Image.open(filepath) as img:
                img.thumbnail((550, 450), Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
                
                label = ctk.CTkLabel(preview, image=ctk_img, text="")
                label.pack(padx=20, pady=20)
                
                info = f"{img.format} • {img.size[0]}×{img.size[1]} • {img.mode}"
                ctk.CTkLabel(preview, text=info, font=ctk.CTkFont(size=11), text_color="gray").pack(pady=(0, 15))
        except Exception as e:
            ctk.CTkLabel(preview, text=f"Erro ao carregar preview:\n{e}", text_color="red").pack(pady=50)
            
    def _on_format_change(self, value: str):
        self.format_desc.configure(text=get_format_description(value))
        
    def _on_quality_change(self, value):
        self.quality_label.configure(text=f"{int(float(value))}%")
        
    def _on_resize_toggle(self):
        state = "normal" if self.resize_var.get() else "disabled"
        self.resize_w_entry.configure(state=state)
        self.resize_h_entry.configure(state=state)
        
    def _set_preset(self, w: str, h: str):
        self.resize_width_var.set(w)
        self.resize_height_var.set(h)
        if not self.resize_var.get():
            self.resize_var.set(True)
            self._on_resize_toggle()
            
    def _choose_output_folder(self):
        folder = filedialog.askdirectory(initialdir=self.output_folder_var.get())
        if folder:
            self.output_folder_var.set(folder)
            self.converter.output_folder = folder
            
    def _start_conversion(self):
        if not self.selected_files or self.is_converting:
            return
            
        self.is_converting = True
        self.convert_btn.configure(state="disabled", text="⏳ CONVERTENDO...")
        self.progress_bar.set(0)
        self.progress_label.configure(text="Iniciando...")
        
        self.converter.output_folder = self.output_folder_var.get()
        Path(self.converter.output_folder).mkdir(parents=True, exist_ok=True)
        
        self.conversion_thread = threading.Thread(target=self._run_conversion, daemon=True)
        self.conversion_thread.start()
        
    def _run_conversion(self):
        try:
            fmt = self.output_format_var.get().upper()
            quality = self.quality_var.get()
            dpi = (int(self.dpi_var.get()), int(self.dpi_var.get()))
            
            resize = None
            if self.resize_var.get():
                try:
                    resize = (int(self.resize_width_var.get()), int(self.resize_height_var.get()))
                except ValueError:
                    self.after(0, lambda: self._conversion_error("Dimensões inválidas"))
                    return
                    
            maintain_aspect = self.maintain_aspect_var.get()
            
            is_pdf_merge = (fmt == "PDF" and self.merge_pdf_var.get())
            
            if is_pdf_merge:
                result = self.converter.convert_to_pdf(
                    self.selected_files,
                    output_name=self.pdf_name_var.get() or None,
                    dpi=dpi,
                    page_size=self.pdf_page_size_var.get(),
                    margin=self.pdf_margin_var.get()
                )
                self.after(0, lambda: self._conversion_finished(result, is_pdf=True))
            else:
                def progress_cb(p: ConversionProgress):
                    self.after(0, lambda: self._update_progress(p))
                    
                self.converter.set_progress_callback(progress_cb)
                result = self.converter.convert_batch(
                    self.selected_files,
                    fmt,
                    quality=quality,
                    dpi=dpi,
                    resize=resize,
                    maintain_aspect=maintain_aspect
                )
                self.after(0, lambda: self._conversion_finished(result, is_pdf=False))
                
        except Exception as e:
            self.after(0, lambda: self._conversion_error(str(e)))
            
    def _update_progress(self, p: ConversionProgress):
        self.progress_bar.set(p.percent / 100)
        self.progress_label.configure(text=f"{p.current}/{p.total} - {p.current_file} ({p.percent:.0f}%)")
        self._set_status(f"⏳ Convertendo: {p.current_file}")
        
    def _conversion_finished(self, result: dict, is_pdf: bool):
        self.is_converting = False
        self.convert_btn.configure(state="normal", text="🚀 INICIAR CONVERSÃO")
        self.progress_bar.set(1)
        self.progress_label.configure(text="Concluído!")
        
        if is_pdf:
            if result.get('success'):
                msg = f"✅ PDF criado com {result['pages']} página(s)"
                if result.get('skipped'):
                    msg += f" ({len(result['skipped'])} ignorado(s))"
                self._set_status(msg)
                messagebox.showinfo("Sucesso", f"PDF salvo em:\n{result['output_path']}")
            else:
                self._set_status(f"❌ Erro: {result.get('error')}")
                messagebox.showerror("Erro", result.get('error', 'Erro desconhecido'))
        else:
            success = len(result.get('success', []))
            failed = len(result.get('failed', []))
            skipped = len(result.get('skipped', []))
            
            msg = f"✅ Concluído: {success} sucesso"
            if failed:
                msg += f", {failed} falhou"
            if skipped:
                msg += f", {skipped} ignorado"
            self._set_status(msg)
            
            if failed:
                errors = "\n".join([f"{f['file']}: {f['error']}" for f in result['failed'][:5]])
                messagebox.showwarning("Parcial", f"{success} convertido(s), {failed} falhou(ram):\n\n{errors}")
            elif success:
                messagebox.showinfo("Sucesso", f"{success} arquivo(s) convertido(s) com sucesso!")
                
    def _conversion_error(self, error: str):
        self.is_converting = False
        self.convert_btn.configure(state="normal", text="🚀 INICIAR CONVERSÃO")
        self.progress_bar.set(0)
        self.progress_label.configure(text="Erro")
        self._set_status(f"❌ Erro: {error}")
        messagebox.showerror("Erro na Conversão", error)
        
    def _set_status(self, msg: str):
        if self.status_callback:
            self.status_callback(msg)
            
    def _get_settings_panel(self):
        """Retorna o painel de configurações para uso externo se necessário"""
        pass