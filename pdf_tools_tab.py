"""
PDF Tools Tab - Ferramentas para manipulação de PDFs
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import threading
from typing import List, Optional, Callable
import os


class PDFToolsTab(ctk.CTkFrame):
    """Aba de ferramentas PDF"""
    
    def __init__(self, parent, status_callback: Callable[[str], None] = None):
        super().__init__(parent, fg_color="transparent")
        self.status_callback = status_callback
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.selected_files: List[str] = []
        self.output_folder = str(Path.home() / "Downloads" / "PDFTools")
        Path(self.output_folder).mkdir(parents=True, exist_ok=True)
        
        self._create_ui()
        
    def _create_ui(self):
        """Cria interface"""
        # Header
        header = ctk.CTkFrame(self, height=60, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        header.grid_columnconfigure(1, weight=1)
        header.grid_propagate(False)
        
        ctk.CTkLabel(
            header,
            text="📄 Ferramentas PDF",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=15)
        
        ctk.CTkLabel(
            header,
            text="Merge • Split • Compress • Imagens→PDF • OCR",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).grid(row=0, column=1, sticky="e", padx=20)
        
        # Main content - tabs para cada ferramenta
        self.tools_tabview = ctk.CTkTabview(self, corner_radius=10)
        self.tools_tabview.grid(row=1, column=0, sticky="nsew", padx=15, pady=15)
        
        # Configurar tabs
        self.tools_tabview.add("🔗 Merge PDFs")
        self.tools_tabview.add("✂️ Split PDF")
        self.tools_tabview.add("🗜️ Comprimir")
        self.tools_tabview.add("🖼️ Imagens → PDF")
        self.tools_tabview.add("📝 OCR / Texto")
        
        # Estilo dos tabs
        self.tools_tabview._segmented_button.configure(
            font=ctk.CTkFont(size=12, weight="bold"),
            height=36
        )
        
        # Criar conteúdo de cada aba
        self._create_merge_tab()
        self._create_split_tab()
        self._create_compress_tab()
        self._create_images_to_pdf_tab()
        self._create_ocr_tab()
        
    def _create_merge_tab(self):
        """Aba de merge PDFs"""
        tab = self.tools_tabview.tab("🔗 Merge PDFs")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        # Controles
        controls = ctk.CTkFrame(tab)
        controls.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        controls.grid_columnconfigure(0, weight=1)
        
        # Toolbar
        toolbar = ctk.CTkFrame(controls, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", padx=15, pady=10)
        
        ctk.CTkLabel(toolbar, text="📋 PDFs para Juntar", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        
        ctk.CTkButton(toolbar, text="➕ Adicionar", command=self._add_pdfs_merge, height=32).pack(side="right", padx=5)
        ctk.CTkButton(toolbar, text="🗑️ Limpar", command=self._clear_merge, height=32, fg_color="#E04B4B").pack(side="right", padx=5)
        ctk.CTkButton(toolbar, text="⬆ Subir", command=self._move_up_merge, height=32, width=80).pack(side="right", padx=5)
        ctk.CTkButton(toolbar, text="⬇ Descer", command=self._move_down_merge, height=32, width=80).pack(side="right", padx=5)
        
        # Lista de arquivos
        self.merge_list = ctk.CTkTextbox(controls, font=ctk.CTkFont(family="Consolas", size=11), height=200)
        self.merge_list.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 10))
        self.merge_list.configure(state="disabled")
        
        # Opções de saída
        out_frame = ctk.CTkFrame(controls)
        out_frame.grid(row=2, column=0, sticky="ew", padx=15, pady=(0, 15))
        out_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(out_frame, text="Nome do arquivo:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=10)
        
        self.merge_output_name = ctk.StringVar(value="merged.pdf")
        ctk.CTkEntry(out_frame, textvariable=self.merge_output_name, height=36).grid(row=0, column=1, sticky="ew", padx=15, pady=10)
        
        ctk.CTkCheckBox(out_frame, text="Manter bookmarks/índice", font=ctk.CTkFont(size=11)).grid(row=1, column=0, columnspan=2, sticky="w", padx=15, pady=(0, 10))
        
        # Botão executar
        ctk.CTkButton(
            tab,
            text="🔗 JUNTAR PDFs",
            command=self._run_merge,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#2CC985",
            hover_color="#25A36B"
        ).grid(row=2, column=0, sticky="ew", padx=15, pady=(0, 15))
        
    def _create_split_tab(self):
        """Aba de split PDF"""
        tab = self.tools_tabview.tab("✂️ Split PDF")
        tab.grid_columnconfigure(0, weight=1)
        
        # Arquivo de entrada
        input_frame = ctk.CTkFrame(tab)
        input_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        input_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(input_frame, text="📄 PDF de Entrada:", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.split_input_file = ctk.StringVar()
        ctk.CTkEntry(input_frame, textvariable=self.split_input_file, height=36).grid(row=0, column=1, sticky="ew", padx=10, pady=15)
        ctk.CTkButton(input_frame, text="📁", command=self._choose_split_input, width=44, height=36).grid(row=0, column=2, padx=15, pady=15)
        
        # Opções de split
        opts_frame = ctk.CTkFrame(tab)
        opts_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkLabel(opts_frame, text="⚙️ Modo de Divisão:", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=15, pady=(15, 10))
        
        self.split_mode = ctk.StringVar(value="pages")
        
        modes = [
            ("pages", "📄 Por intervalo de páginas", "Ex: 1-3, 5, 7-10"),
            ("every", "🔢 A cada N páginas", "Cria um arquivo a cada N páginas"),
            ("range", "✂️ Extrair intervalo", "Extrai apenas páginas X a Y em novo arquivo"),
            ("burst", "💥 Explodir (1 página por arquivo)", "Cria um arquivo para cada página"),
        ]
        
        for val, label, desc in modes:
            rb_frame = ctk.CTkFrame(opts_frame, fg_color="transparent")
            rb_frame.pack(fill="x", padx=15, pady=5)
            
            ctk.CTkRadioButton(
                rb_frame,
                text=label,
                variable=self.split_mode,
                value=val,
                font=ctk.CTkFont(size=12),
                command=self._on_split_mode_change
            ).pack(side="left", padx=10)
            
            ctk.CTkLabel(rb_frame, text=desc, text_color="gray", font=ctk.CTkFont(size=10)).pack(side="left", padx=10)
        
        # Parâmetros dinâmicos
        self.split_params_frame = ctk.CTkFrame(opts_frame, fg_color="transparent")
        self.split_params_frame.pack(fill="x", padx=15, pady=10)
        
        # Botão executar
        ctk.CTkButton(
            tab,
            text="✂️ DIVIDIR PDF",
            command=self._run_split,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#3A7EBF",
            hover_color="#2E6DA4"
        ).grid(row=2, column=0, sticky="ew", padx=15, pady=15)
        
        self._on_split_mode_change()
        
    def _create_compress_tab(self):
        """Aba de compressão PDF"""
        tab = self.tools_tabview.tab("🗜️ Comprimir")
        tab.grid_columnconfigure(0, weight=1)
        
        # Arquivo(s)
        input_frame = ctk.CTkFrame(tab)
        input_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        input_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(input_frame, text="📄 PDF(s) para Comprimir:", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=15)
        
        self.compress_files = ctk.StringVar()
        ctk.CTkEntry(input_frame, textvariable=self.compress_files, height=36).grid(row=0, column=1, sticky="ew", padx=10, pady=15)
        ctk.CTkButton(input_frame, text="📁", command=self._choose_compress_files, width=44, height=36).grid(row=0, column=2, padx=15, pady=15)
        
        # Qualidade
        qual_frame = ctk.CTkFrame(tab)
        qual_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkLabel(qual_frame, text="🎯 Qualidade de Compressão:", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=15, pady=(15, 10))
        
        self.compress_quality = ctk.StringVar(value="medium")
        
        qualities = [
            ("low", "🔴 Baixa (menor arquivo, qualidade baixa)", "~72 DPI, JPEG quality 30"),
            ("medium", "🟡 Média (equilibrado)", "~150 DPI, JPEG quality 60"),
            ("high", "🟢 Alta (melhor qualidade)", "~300 DPI, JPEG quality 85"),
            ("extreme", "⚫ Extrema (mínimo tamanho)", "~72 DPI, JPEG quality 15"),
        ]
        
        for val, label, desc in qualities:
            rb = ctk.CTkFrame(qual_frame, fg_color="transparent")
            rb.pack(fill="x", padx=15, pady=5)
            ctk.CTkRadioButton(rb, text=label, variable=self.compress_quality, value=val, font=ctk.CTkFont(size=11)).pack(side="left", padx=10)
            ctk.CTkLabel(rb, text=desc, text_color="gray", font=ctk.CTkFont(size=10)).pack(side="left", padx=10)
        
        # Opções extras
        extra_frame = ctk.CTkFrame(tab)
        extra_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
        
        self.compress_gray = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(extra_frame, text="🖤 Converter para escala de cinza (menor arquivo)", variable=self.compress_gray, font=ctk.CTkFont(size=11)).pack(anchor="w", padx=15, pady=10)
        
        self.compress_remove_annotations = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(extra_frame, text="🗑️ Remover anotações/formulários", variable=self.compress_remove_annotations, font=ctk.CTkFont(size=11)).pack(anchor="w", padx=15, pady=(0, 10))
        
        # Botão
        ctk.CTkButton(
            tab,
            text="🗜️ COMPRIMIR PDF",
            command=self._run_compress,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#E67E22",
            hover_color="#D35400"
        ).grid(row=3, column=0, sticky="ew", padx=15, pady=15)
        
    def _create_images_to_pdf_tab(self):
        """Aba Imagens → PDF"""
        tab = self.tools_tabview.tab("🖼️ Imagens → PDF")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        # Toolbar
        toolbar = ctk.CTkFrame(tab)
        toolbar.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkLabel(toolbar, text="📋 Imagens para converter", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left", padx=15, pady=10)
        
        ctk.CTkButton(toolbar, text="➕ Adicionar", command=self._add_images_pdf, height=32).pack(side="right", padx=5, pady=5)
        ctk.CTkButton(toolbar, text="🗑️ Limpar", command=self._clear_images_pdf, height=32, fg_color="#E04B4B").pack(side="right", padx=5, pady=5)
        ctk.CTkButton(toolbar, text="⬆", command=self._move_up_images, height=32, width=50).pack(side="right", padx=5, pady=5)
        ctk.CTkButton(toolbar, text="⬇", command=self._move_down_images, height=32, width=50).pack(side="right", padx=5, pady=5)
        
        # Lista
        self.images_pdf_list = ctk.CTkTextbox(tab, font=ctk.CTkFont(family="Consolas", size=11))
        self.images_pdf_list.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.images_pdf_list.configure(state="disabled")
        
        # Opções
        opts = ctk.CTkFrame(tab)
        opts.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
        opts.grid_columnconfigure(1, weight=1)
        opts.grid_columnconfigure(3, weight=1)
        
        ctk.CTkLabel(opts, text="Nome:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=10)
        self.img2pdf_name = ctk.StringVar(value="images.pdf")
        ctk.CTkEntry(opts, textvariable=self.img2pdf_name, height=36).grid(row=0, column=1, sticky="ew", padx=10, pady=10)
        
        ctk.CTkLabel(opts, text="Página:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=2, sticky="w", padx=15, pady=10)
        self.img2pdf_page = ctk.StringVar(value="A4")
        ctk.CTkComboBox(opts, values=["A4", "A3", "A5", "Letter", "Legal"], variable=self.img2pdf_page, width=120, height=36).grid(row=0, column=3, sticky="w", padx=10, pady=10)
        
        # Margem e DPI
        extra = ctk.CTkFrame(opts, fg_color="transparent")
        extra.grid(row=1, column=0, columnspan=4, sticky="ew", padx=15, pady=(0, 15))
        
        ctk.CTkLabel(extra, text="Margem (mm):", font=ctk.CTkFont(size=11)).pack(side="left", padx=(0, 5))
        self.img2pdf_margin = ctk.IntVar(value=20)
        ctk.CTkSlider(extra, from_=0, to=50, variable=self.img2pdf_margin, width=150).pack(side="left", padx=5)
        ctk.CTkLabel(extra, textvariable=self.img2pdf_margin, width=30).pack(side="left")
        
        ctk.CTkLabel(extra, text="  DPI:", font=ctk.CTkFont(size=11)).pack(side="left", padx=(20, 5))
        self.img2pdf_dpi = ctk.StringVar(value="200")
        ctk.CTkComboBox(extra, values=["72", "150", "200", "300", "600"], variable=self.img2pdf_dpi, width=80, height=32).pack(side="left", padx=5)
        
        ctk.CTkCheckBox(extra, text="Ajustar imagem à página", font=ctk.CTkFont(size=11)).pack(side="right", padx=10)
        
        # Botão
        ctk.CTkButton(
            tab,
            text="🖼️➡️📄 CRIAR PDF",
            command=self._run_images_to_pdf,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#8E44AD",
            hover_color="#7D3C98"
        ).grid(row=3, column=0, sticky="ew", padx=15, pady=15)
        
    def _create_ocr_tab(self):
        """Aba OCR / Extração de texto"""
        tab = self.tools_tabview.tab("📝 OCR / Texto")
        tab.grid_columnconfigure(0, weight=1)
        
        # Input
        in_frame = ctk.CTkFrame(tab)
        in_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        in_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(in_frame, text="📄 PDF para OCR:", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=15)
        self.ocr_input = ctk.StringVar()
        ctk.CTkEntry(in_frame, textvariable=self.ocr_input, height=36).grid(row=0, column=1, sticky="ew", padx=10, pady=15)
        ctk.CTkButton(in_frame, text="📁", command=self._choose_ocr_input, width=44, height=36).grid(row=0, column=2, padx=15, pady=15)
        
        # Opções
        opts = ctk.CTkFrame(tab)
        opts.grid(row=1, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkLabel(opts, text="🔧 Opções OCR:", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=15, pady=(15, 10))
        
        self.ocr_lang = ctk.StringVar(value="por")
        lang_frame = ctk.CTkFrame(opts, fg_color="transparent")
        lang_frame.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(lang_frame, text="Idioma:", font=ctk.CTkFont(size=11)).pack(side="left", padx=(0, 10))
        ctk.CTkComboBox(lang_frame, values=["por", "eng", "spa", "fra", "deu", "ita", "por+eng"], variable=self.ocr_lang, width=150, height=32).pack(side="left")
        
        self.ocr_output_format = ctk.StringVar(value="txt")
        fmt_frame = ctk.CTkFrame(opts, fg_color="transparent")
        fmt_frame.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(fmt_frame, text="Saída:", font=ctk.CTkFont(size=11)).pack(side="left", padx=(0, 10))
        ctk.CTkComboBox(fmt_frame, values=["txt", "pdf (searchable)", "docx"], variable=self.ocr_output_format, width=180, height=32).pack(side="left")
        
        self.ocr_deskew = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="📐 Corrigir rotação (deskew)", variable=self.ocr_deskew, font=ctk.CTkFont(size=11)).pack(anchor="w", padx=15, pady=10)
        
        # Botões
        btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="ew", padx=15, pady=15)
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkButton(
            btn_frame,
            text="📝 EXTRAIR TEXTO (sem OCR)",
            command=self._run_extract_text,
            height=45,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#34495E",
            hover_color="#2C3E50"
        ).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        ctk.CTkButton(
            btn_frame,
            text="🔍 OCR COMPLETO (Tesseract)",
            command=self._run_ocr,
            height=45,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#27AE60",
            hover_color="#219653"
        ).grid(row=0, column=1, sticky="ew", padx=(5, 0))
        
        # Área de resultado
        ctk.CTkLabel(tab, text="📋 Resultado / Log:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=3, column=0, sticky="w", padx=15, pady=(10, 0))
        
        self.ocr_result = ctk.CTkTextbox(tab, font=ctk.CTkFont(family="Consolas", size=11), height=150)
        self.ocr_result.grid(row=4, column=0, sticky="ew", padx=15, pady=(0, 15))
        self.ocr_result.configure(state="disabled")
        
    # ========== MERGE METHODS ==========
    
    def _add_pdfs_merge(self):
        files = filedialog.askopenfilenames(title="Selecionar PDFs", filetypes=[("PDF", "*.pdf")])
        if files:
            self.selected_files.extend(files)
            self._update_merge_list()
            
    def _clear_merge(self):
        self.selected_files.clear()
        self._update_merge_list()
        
    def _move_up_merge(self):
        # TODO: implementar com seleção
        pass
        
    def _move_down_merge(self):
        pass
        
    def _update_merge_list(self):
        self.merge_list.configure(state="normal")
        self.merge_list.delete("1.0", "end")
        for i, f in enumerate(self.selected_files, 1):
            self.merge_list.insert("end", f"{i}. {Path(f).name}\n")
        self.merge_list.configure(state="disabled")
        
    def _run_merge(self):
        if len(self.selected_files) < 2:
            messagebox.showwarning("Aviso", "Adicione pelo menos 2 PDFs para juntar")
            return
            
        output = Path(self.output_folder) / self.merge_output_name.get()
        if not output.suffix:
            output = output.with_suffix(".pdf")
            
        self._set_status("🔗 Juntando PDFs...")
        
        def worker():
            try:
                import pypdf
                merger = pypdf.PdfMerger()
                
                for f in self.selected_files:
                    merger.append(f)
                    
                merger.write(str(output))
                merger.close()
                
                self.after(0, lambda: self._merge_done(str(output)))
            except Exception as e:
                self.after(0, lambda: self._merge_error(str(e)))
                
        threading.Thread(target=worker, daemon=True).start()
        
    def _merge_done(self, path: str):
        self._set_status(f"✅ PDF criado: {Path(path).name}")
        messagebox.showinfo("Sucesso", f"PDFs juntados com sucesso!\nSalvo em: {path}")
        
    def _merge_error(self, error: str):
        self._set_status(f"❌ Erro: {error}")
        messagebox.showerror("Erro", error)
        
    # ========== SPLIT METHODS ==========
    
    def _choose_split_input(self):
        f = filedialog.askopenfilename(title="Selecionar PDF", filetypes=[("PDF", "*.pdf")])
        if f:
            self.split_input_file.set(f)
            
    def _on_split_mode_change(self):
        # Limpar frame
        for w in self.split_params_frame.winfo_children():
            w.destroy()
            
        mode = self.split_mode.get()
        
        if mode == "pages":
            ctk.CTkLabel(self.split_params_frame, text="Páginas (ex: 1-3, 5, 7-10):", font=ctk.CTkFont(size=11)).pack(anchor="w", padx=15, pady=(10, 5))
            self.split_pages_entry = ctk.CTkEntry(self.split_params_frame, placeholder_text="1-3, 5, 7-10", height=36)
            self.split_pages_entry.pack(fill="x", padx=15, pady=(0, 10))
            
        elif mode == "every":
            ctk.CTkLabel(self.split_params_frame, text="A cada N páginas:", font=ctk.CTkFont(size=11)).pack(anchor="w", padx=15, pady=(10, 5))
            self.split_every_entry = ctk.CTkEntry(self.split_params_frame, placeholder_text="Ex: 2", height=36)
            self.split_every_entry.pack(fill="x", padx=15, pady=(0, 10))
            
        elif mode == "range":
            ctk.CTkLabel(self.split_params_frame, text="Página inicial:", font=ctk.CTkFont(size=11)).pack(anchor="w", padx=15, pady=(10, 5))
            self.split_start_entry = ctk.CTkEntry(self.split_params_frame, placeholder_text="1", height=36)
            self.split_start_entry.pack(fill="x", padx=15, pady=(0, 5))
            
            ctk.CTkLabel(self.split_params_frame, text="Página final:", font=ctk.CTkFont(size=11)).pack(anchor="w", padx=15, pady=(5, 5))
            self.split_end_entry = ctk.CTkEntry(self.split_params_frame, placeholder_text="5", height=36)
            self.split_end_entry.pack(fill="x", padx=15, pady=(0, 10))
            
        elif mode == "burst":
            ctk.CTkLabel(self.split_params_frame, text="Criará um arquivo para cada página do PDF", text_color="gray", font=ctk.CTkFont(size=11)).pack(anchor="w", padx=15, pady=10)
            
    def _run_split(self):
        if not self.split_input_file.get():
            messagebox.showwarning("Aviso", "Selecione um PDF de entrada")
            return
            
        self._set_status("✂️ Dividindo PDF...")
        
        def worker():
            try:
                import pypdf
                
                reader = pypdf.PdfReader(self.split_input_file.get())
                total_pages = len(reader.pages)
                mode = self.split_mode.get()
                
                if mode == "pages":
                    pages_str = self.split_pages_entry.get()
                    ranges = self._parse_page_ranges(pages_str, total_pages)
                    
                    for i, (start, end) in enumerate(ranges):
                        writer = pypdf.PdfWriter()
                        for p in range(start - 1, end):
                            writer.add_page(reader.pages[p])
                        
                        out = Path(self.output_folder) / f"{Path(self.split_input_file.get()).stem}_part{i+1}_p{start}-{end}.pdf"
                        with open(out, "wb") as f:
                            writer.write(f)
                            
                elif mode == "every":
                    n = int(self.split_every_entry.get() or "1")
                    for i in range(0, total_pages, n):
                        writer = pypdf.PdfWriter()
                        for p in range(i, min(i + n, total_pages)):
                            writer.add_page(reader.pages[p])
                        
                        out = Path(self.output_folder) / f"{Path(self.split_input_file.get()).stem}_pages{i+1}-{min(i+n, total_pages)}.pdf"
                        with open(out, "wb") as f:
                            writer.write(f)
                            
                elif mode == "range":
                    start = int(self.split_start_entry.get() or "1")
                    end = int(self.split_end_entry.get() or str(total_pages))
                    writer = pypdf.PdfWriter()
                    for p in range(start - 1, min(end, total_pages)):
                        writer.add_page(reader.pages[p])
                    
                    out = Path(self.output_folder) / f"{Path(self.split_input_file.get()).stem}_p{start}-{end}.pdf"
                    with open(out, "wb") as f:
                        writer.write(f)
                        
                elif mode == "burst":
                    for i in range(total_pages):
                        writer = pypdf.PdfWriter()
                        writer.add_page(reader.pages[i])
                        out = Path(self.output_folder) / f"{Path(self.split_input_file.get()).stem}_page{i+1}.pdf"
                        with open(out, "wb") as f:
                            writer.write(f)
                            
                self.after(0, lambda: self._split_done())
            except Exception as e:
                self.after(0, lambda: self._split_error(str(e)))
                
        threading.Thread(target=worker, daemon=True).start()
        
    def _parse_page_ranges(self, s: str, max_pages: int) -> List[tuple]:
        ranges = []
        for part in s.split(","):
            part = part.strip()
            if "-" in part:
                start, end = part.split("-")
                ranges.append((int(start), min(int(end), max_pages)))
            else:
                p = int(part)
                ranges.append((p, p))
        return ranges
        
    def _split_done(self):
        self._set_status("✅ PDF dividido com sucesso")
        messagebox.showinfo("Sucesso", f"Arquivos salvos em:\n{self.output_folder}")
        
    def _split_error(self, error: str):
        self._set_status(f"❌ Erro: {error}")
        messagebox.showerror("Erro", error)
        
    # ========== COMPRESS METHODS ==========
    
    def _choose_compress_files(self):
        files = filedialog.askopenfilenames(title="Selecionar PDFs", filetypes=[("PDF", "*.pdf")])
        if files:
            self.compress_files.set("; ".join(files))
            
    def _run_compress(self):
        files_str = self.compress_files.get()
        if not files_str:
            messagebox.showwarning("Aviso", "Selecione pelo menos um PDF")
            return
            
        files = [f.strip() for f in files_str.split(";") if f.strip()]
        
        self._set_status("🗜️ Comprimindo PDFs...")
        
        def worker():
            try:
                import fitz  # pymupdf
                
                quality_map = {
                    "low": (72, 30),
                    "medium": (150, 60),
                    "high": (300, 85),
                    "extreme": (72, 15),
                }
                dpi, jpeg_qual = quality_map[self.compress_quality.get()]
                
                results = []
                for f in files:
                    doc = fitz.open(f)
                    
                    # Nova doc para saída
                    new_doc = fitz.open()
                    
                    for page_num in range(len(doc)):
                        page = doc[page_num]
                        
                        # Renderizar como imagem
                        mat = fitz.Matrix(dpi / 72, dpi / 72)
                        pix = page.get_pixmap(matrix=mat, alpha=False)
                        
                        if self.compress_gray.get():
                            pix = fitz.Pixmap(fitz.csGRAY, pix)
                            
                        # Criar nova página com a imagem
                        img_data = pix.tobytes("jpeg", jpg_quality=jpeg_qual)
                        img_page = new_doc.new_page(width=page.rect.width, height=page.rect.height)
                        img_page.insert_image(img_page.rect, stream=img_data)
                    
                    # Salvar
                    out = Path(self.output_folder) / f"{Path(f).stem}_compressed.pdf"
                    new_doc.save(str(out), garbage=4, deflate=True, clean=True)
                    new_doc.close()
                    doc.close()
                    
                    original_size = Path(f).stat().st_size
                    new_size = out.stat().st_size
                    reduction = (1 - new_size / original_size) * 100
                    
                    results.append(f"{Path(f).name}: {original_size/1024:.0f}KB → {new_size/1024:.0f}KB (-{reduction:.0f}%)")
                
                self.after(0, lambda: self._compress_done(results))
            except ImportError:
                self.after(0, lambda: self._compress_error("PyMuPDF (fitz) não instalado. Execute: pip install pymupdf"))
            except Exception as e:
                self.after(0, lambda: self._compress_error(str(e)))
                
        threading.Thread(target=worker, daemon=True).start()
        
    def _compress_done(self, results: List[str]):
        self._set_status("✅ Compressão concluída")
        msg = "\n".join(results) + f"\n\nSalvo em: {self.output_folder}"
        messagebox.showinfo("Sucesso", msg)
        
    def _compress_error(self, error: str):
        self._set_status(f"❌ Erro: {error}")
        messagebox.showerror("Erro", error)
        
    # ========== IMAGES TO PDF ==========
    
    def _add_images_pdf(self):
        files = filedialog.askopenfilenames(
            title="Selecionar Imagens",
            filetypes=[("Imagens", "*.png *.jpg *.jpeg *.webp *.bmp *.tiff *.tif *.gif")]
        )
        if files:
            self.images_pdf_list.configure(state="normal")
            for f in files:
                self.images_pdf_list.insert("end", f"{Path(f).name}\n")
            self.images_pdf_list.configure(state="disabled")
            
    def _clear_images_pdf(self):
        self.images_pdf_list.configure(state="normal")
        self.images_pdf_list.delete("1.0", "end")
        self.images_pdf_list.configure(state="disabled")
        
    def _move_up_images(self):
        pass  # TODO
        
    def _move_down_images(self):
        pass
        
    def _run_images_to_pdf(self):
        # Obter lista do textbox
        content = self.images_pdf_list.get("1.0", "end").strip()
        if not content:
            messagebox.showwarning("Aviso", "Adicione imagens primeiro")
            return
            
        # Esta é uma implementação simplificada - na prática usaria o ImageConverter
        messagebox.showinfo("Info", "Use a aba '🖼️ Imagens' para converter imagens para PDF com mais opções")
        
    # ========== OCR / TEXT EXTRACTION ==========
    
    def _choose_ocr_input(self):
        f = filedialog.askopenfilename(title="Selecionar PDF", filetypes=[("PDF", "*.pdf")])
        if f:
            self.ocr_input.set(f)
            
    def _run_extract_text(self):
        if not self.ocr_input.get():
            messagebox.showwarning("Aviso", "Selecione um PDF")
            return
            
        self._set_status("📝 Extraindo texto...")
        
        def worker():
            try:
                import pypdf
                
                reader = pypdf.PdfReader(self.ocr_input.get())
                texts = []
                
                for i, page in enumerate(reader.pages):
                    text = page.extract_text()
                    if text.strip():
                        texts.append(f"--- Página {i+1} ---\n{text}\n")
                        
                result = "\n".join(texts) if texts else "Nenhum texto encontrado (pode ser PDF escaneado)"
                
                self.after(0, lambda: self._show_ocr_result(result))
            except Exception as e:
                self.after(0, lambda: self._show_ocr_result(f"Erro: {e}"))
                
        threading.Thread(target=worker, daemon=True).start()
        
    def _run_ocr(self):
        if not self.ocr_input.get():
            messagebox.showwarning("Aviso", "Selecione um PDF")
            return
            
        self._set_status("🔍 Executando OCR...")
        self.ocr_result.configure(state="normal")
        self.ocr_result.delete("1.0", "end")
        self.ocr_result.insert("end", "OCR requer Tesseract instalado.\nInstale: https://github.com/UB-Mannheim/tesseract/wiki\n\nExecute: pip install pytesseract pillow pymupdf")
        self.ocr_result.configure(state="disabled")
        
    def _show_ocr_result(self, text: str):
        self.ocr_result.configure(state="normal")
        self.ocr_result.delete("1.0", "end")
        self.ocr_result.insert("end", text[:10000])  # Limitar
        self.ocr_result.configure(state="disabled")
        self._set_status("✅ Extração concluída")
        
    def _set_status(self, msg: str):
        if self.status_callback:
            self.status_callback(msg)