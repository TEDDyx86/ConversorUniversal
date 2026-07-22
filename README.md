# 🛠️ Conversor Universal - Download de Vídeos, Imagens e PDFs

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-blueviolet.svg)
![yt-dlp](https://img.shields.io/badge/Video_Engine-yt--dlp-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

O **Conversor Universal** é uma aplicação desktop completa para Windows que permite baixar vídeos de praticamente qualquer plataforma (YouTube, TikTok, Instagram, Twitter, etc.) e converter imagens e PDFs em lote com uma interface moderna e intuitiva.

---

## ✨ Funcionalidades Principais

### 🎬 Downloader de Vídeos e Áudios
- **Qualquer Plataforma**: Baixe vídeos do YouTube, TikTok, Instagram, Twitter, Vimeo, Twitch e +1000 sites via link.
- **📊 Previsão de Tamanho em MB/GB**: Exibe estimativa precisa do tamanho do arquivo antes de baixar.
- **🖼️ Exibição de Thumbnail**: Visualização automática da capa do vídeo.
- **🎵 Apenas Áudio (MP3)**: Extração rápida de faixas de áudio.
- **Playlists Completa**: Suporte para baixar playlists inteiras em lote.

### 🖼️ Conversor de Imagens
- Formatos suportados: `PNG`, `JPEG`, `JPG`, `PDF`, `WEBP`, `BMP`, `TIFF`, `ICO`, `GIF`.
- Ajustes de qualidade, DPI (72 a 600 DPI) e redimensionamento proporcional.
- Agrupamento de múltiplas imagens em um único PDF multipágina.
- Preview visual das imagens.

### 📄 Ferramentas PDF
- **Merge PDFs**: União de múltiplos PDFs.
- **Split PDF**: Divisão por páginas ou intervalos.
- **Comprimir PDF**: Redução de tamanho de PDFs.

---

## 🚀 Como Baixar e Instalar

### Método 1: Executável Pronto (Recomendado)
1. Vá até a seção [Releases](../../releases) do repositório.
2. Baixe o arquivo **`ConversorUniversal-Setup-v2.0.exe`** ou **`ConversorUniversal.exe`**.
3. Dê um duplo clique para instalar ou executar diretamente!

---

## 💻 Desenvolvimento / Rodando a partir do Código Fonte

Se você deseja modificar o código fonte ou executar via terminal:

1. Clone o repositório:
   ```bash
   git clone https://github.com/SEU_USUARIO/Conversor.git
   cd Conversor
   ```

2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

3. Execute a aplicação:
   ```bash
   python app.py
   ```

4. Para gerar o executável (`.exe`) via PyInstaller:
   ```bash
   python -m PyInstaller --noconfirm --onefile --windowed --name "ConversorUniversal" --collect-all customtkinter --collect-all yt_dlp app.py
   ```

---

## 📄 Licença
Distribuído sob a licença MIT. Veja `LICENSE` para mais detalhes.
