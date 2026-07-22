"""
Video Downloader Core Module
Backend para download de vídeos usando yt-dlp
"""

import os
import sys
import yt_dlp
from pathlib import Path
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from threading import Event
import threading


@dataclass
class VideoInfo:
    """Informações do vídeo"""
    id: str
    title: str
    uploader: str
    duration: int
    view_count: int
    thumbnail: str
    formats: List[Dict]
    description: str
    upload_date: str
    webpage_url: str


@dataclass
class DownloadProgress:
    """Progresso do download"""
    percent: float
    downloaded: str
    total: str
    speed: str
    eta: str
    status: str  # 'downloading', 'finished', 'error'
    filename: str


class VideoDownloader:
    """Classe principal para download de vídeos"""
    
    def __init__(self, download_folder: str = None):
        self.download_folder = download_folder or str(Path.home() / "Downloads" / "VideoDownloader")
        self.progress_callback: Optional[Callable[[DownloadProgress], None]] = None
        self.cancel_event = Event()
        self.current_ydl = None
        self._lock = threading.Lock()
        
        # Criar pasta se não existir
        Path(self.download_folder).mkdir(parents=True, exist_ok=True)
        
    def set_progress_callback(self, callback: Callable[[DownloadProgress], None]):
        """Define callback de progresso"""
        self.progress_callback = callback
        
    def cancel(self):
        """Cancela download em andamento"""
        self.cancel_event.set()
        if self.current_ydl:
            self.current_ydl.params['noprogress'] = True
            
    def _reset_cancel(self):
        """Reseta flag de cancelamento"""
        self.cancel_event.clear()
        
    def _progress_hook(self, d: Dict[str, Any]):
        """Hook de progresso do yt-dlp"""
        if self.cancel_event.is_set():
            raise yt_dlp.utils.DownloadError("Cancelado pelo usuário")
            
        if self.progress_callback and d['status'] == 'downloading':
            try:
                percent = d.get('_percent_str', '0%').replace('%', '')
                progress = DownloadProgress(
                    percent=float(percent) if percent.replace('.', '').isdigit() else 0,
                    downloaded=d.get('_downloaded_bytes_str', '0 B'),
                    total=d.get('_total_bytes_str', '?'),
                    speed=d.get('_speed_str', '0 B/s'),
                    eta=d.get('_eta_str', '?'),
                    status='downloading',
                    filename=d.get('filename', '').split('/')[-1] if d.get('filename') else '...'
                )
                self.progress_callback(progress)
            except:
                pass
                
        elif self.progress_callback and d['status'] == 'finished':
            progress = DownloadProgress(
                percent=100.0,
                downloaded=d.get('_total_bytes_str', '0 B'),
                total=d.get('_total_bytes_str', '0 B'),
                speed='Concluído',
                eta='0s',
                status='finished',
                filename=d.get('filename', '').split('/')[-1] if d.get('filename') else 'arquivo'
            )
            self.progress_callback(progress)
            
    def _clean_url(self, url: str) -> str:
        """Limpa e normaliza URLs para evitar falhas de parâmetros e sufixos"""
        url = url.strip()
        if "twitter.com" in url or "x.com" in url:
            url = url.split("?")[0]
            import re
            url = re.sub(r'/(video|photo)/\d+$', '', url)
        return url

    def get_video_info(self, url: str) -> VideoInfo:
        """Obtém informações do vídeo sem baixar"""
        url = self._clean_url(url)
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'windowsfilenames': True,
            'socket_timeout': 5,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
                'Accept-Language': 'en-US,en;q=0.9',
            }
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
        except Exception as e:
            err = str(e)
            if "No video could be found" in err:
                raise Exception("Nenhum vídeo foi encontrado neste post do Twitter/X (o post pode conter apenas imagem/texto ou ser de conta privada).")
            raise Exception(err)
            
        # Se for playlist, pegar primeiro vídeo
        if 'entries' in info:
            info = info['entries'][0]
            
        formats = []
        for f in info.get('formats', []):
            if f.get('vcodec') != 'none' or f.get('acodec') != 'none':
                formats.append({
                    'format_id': f.get('format_id'),
                    'ext': f.get('ext'),
                    'resolution': f.get('resolution'),
                    'vcodec': f.get('vcodec'),
                    'acodec': f.get('acodec'),
                    'height': f.get('height'),
                    'width': f.get('width'),
                    'fps': f.get('fps'),
                    'tbr': f.get('tbr'),
                    'vbr': f.get('vbr'),
                    'abr': f.get('abr'),
                    'filesize': f.get('filesize'),
                    'filesize_approx': f.get('filesize_approx'),
                    'format_note': f.get('format_note'),
                    'protocol': f.get('protocol'),
                })
                
        return VideoInfo(
            id=info.get('id', ''),
            title=info.get('title', 'Sem título'),
            uploader=info.get('uploader', 'Desconhecido'),
            duration=info.get('duration', 0),
            view_count=info.get('view_count', 0),
            thumbnail=info.get('thumbnail', ''),
            formats=formats,
            description=info.get('description', ''),
            upload_date=info.get('upload_date', ''),
            webpage_url=info.get('webpage_url', url)
        )
        
    def download_video(
        self,
        url: str,
        format_id: Optional[str] = None,
        audio_only: bool = False,
        quality: str = "best",
        custom_filename: Optional[str] = None
    ) -> Dict[str, Any]:
        """Baixa um único vídeo"""
        self._reset_cancel()
        url = self._clean_url(url)
        
        # Verificar presença do FFmpeg
        import shutil
        has_ffmpeg = shutil.which("ffmpeg") is not None
        
        # Configurar formato
        if audio_only:
            format_selector = 'bestaudio/best'
            ext = 'mp3' if has_ffmpeg else 'm4a'
            postprocessors = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }] if has_ffmpeg else []
        elif format_id:
            format_selector = format_id
            ext = 'mp4'
            postprocessors = []
        else:
            if has_ffmpeg:
                quality_map = {
                    'best': 'bestvideo+bestaudio/best',
                    '1080p': 'bestvideo[height<=1080]+bestaudio/best[height<=1080]',
                    '720p': 'bestvideo[height<=720]+bestaudio/best[height<=720]',
                    '480p': 'bestvideo[height<=480]+bestaudio/best[height<=480]',
                    '360p': 'bestvideo[height<=360]+bestaudio/best[height<=360]',
                    'worst': 'worstvideo+worstaudio/worst',
                }
                format_selector = quality_map.get(quality, 'bestvideo+bestaudio/best')
                postprocessors = [{
                    'key': 'FFmpegVideoConvertor',
                    'preferedformat': 'mp4',
                }]
            else:
                quality_map = {
                    'best': 'best[ext=mp4]/best',
                    '1080p': 'best[height<=1080][ext=mp4]/best[height<=1080]',
                    '720p': 'best[height<=720][ext=mp4]/best[height<=720]',
                    '480p': 'best[height<=480][ext=mp4]/best[height<=480]',
                    '360p': 'best[height<=360][ext=mp4]/best[height<=360]',
                    'worst': 'worst[ext=mp4]/worst',
                }
                format_selector = quality_map.get(quality, 'best[ext=mp4]/best')
                postprocessors = []
            ext = 'mp4'
            
        # Template de nome
        if custom_filename:
            outtmpl = str(Path(self.download_folder) / f"{custom_filename}.%(ext)s")
        else:
            outtmpl = str(Path(self.download_folder) / "%(title)s.%(ext)s")
            
        ydl_opts = {
            'format': format_selector,
            'outtmpl': outtmpl,
            'windowsfilenames': True,
            'progress_hooks': [self._progress_hook],
            'quiet': True,
            'no_warnings': True,
            'postprocessors': postprocessors,
            'ignoreerrors': False,
            'noplaylist': True,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
                'Accept-Language': 'en-US,en;q=0.9',
            }
        }
        if has_ffmpeg:
            ydl_opts['merge_output_format'] = ext
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                self.current_ydl = ydl
                info = ydl.extract_info(url, download=True)
                
                # Determinar arquivo final
                if info:
                    filename = ydl.prepare_filename(info)
                    if audio_only:
                        filename = str(Path(filename).with_suffix('.mp3'))
                        
                    return {
                        'success': True,
                        'filepath': filename,
                        'title': info.get('title', ''),
                        'message': 'Download concluído com sucesso'
                    }
                else:
                    return {'success': False, 'message': 'Falha ao extrair info'}
                    
        except yt_dlp.utils.DownloadError as e:
            if "Cancelado" in str(e):
                return {'success': False, 'message': 'Download cancelado'}
            return {'success': False, 'message': str(e)}
        except Exception as e:
            return {'success': False, 'message': f'Erro: {str(e)}'}
        finally:
            self.current_ydl = None
            
    def download_playlist(
        self,
        url: str,
        audio_only: bool = False,
        quality: str = "best",
        progress_callback: Optional[Callable[[DownloadProgress], None]] = None
    ) -> Dict[str, Any]:
        """Baixa playlist completa"""
        self._reset_cancel()
        
        if audio_only:
            format_selector = 'bestaudio/best'
            postprocessors = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }]
        else:
            quality_map = {
                'best': 'bestvideo+bestaudio/best',
                '1080p': 'bestvideo[height<=1080]+bestaudio/best[height<=1080]',
                '720p': 'bestvideo[height<=720]+bestaudio/best[height<=720]',
                '480p': 'bestvideo[height<=480]+bestaudio/best[height<=480]',
                '360p': 'bestvideo[height<=360]+bestaudio/best[height<=360]',
                'worst': 'worstvideo+worstaudio/worst',
            }
            format_selector = quality_map.get(quality, 'bestvideo+bestaudio/best')
            postprocessors = [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4',
            }]
            
        ydl_opts = {
            'format': format_selector,
            'outtmpl': str(Path(self.download_folder) / '%(playlist_title)s' / '%(title)s.%(ext)s'),
            'progress_hooks': [progress_callback] if progress_callback else [self._progress_hook],
            'quiet': True,
            'no_warnings': True,
            'postprocessors': postprocessors,
            'ignoreerrors': True,  # Continuar se um vídeo falhar
            'extract_flat': False,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                self.current_ydl = ydl
                result = ydl.download([url])
                
                if result == 0:
                    return {'success': True, 'message': 'Playlist baixada com sucesso'}
                else:
                    return {'success': False, 'message': 'Alguns vídeos falharam (modo ignoreerrors)'}
                    
        except Exception as e:
            return {'success': False, 'message': f'Erro: {str(e)}'}
        finally:
            self.current_ydl = None


# ========== UTILITÁRIOS DE FORMATAÇÃO ==========

def format_duration(seconds: int) -> str:
    """Formata duração em segundos para HH:MM:SS"""
    if not seconds:
        return "0:00"
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def estimate_format_size(f: dict, all_formats: list = None, duration: int = 0) -> int:
    """Estima tamanho do formato em bytes (incluindo combinação de vídeo + áudio se adaptativo)"""
    size = f.get('filesize') or f.get('filesize_approx') or 0
    
    # Se não tiver filesize explícito mas tiver bitrate e duração
    if not size and duration > 0:
        tbr = f.get('tbr') or f.get('vbr') or 0
        if tbr:
            size = int(tbr * 1000 * duration / 8)
            
    # Se for vídeo adaptativo sem áudio, somar com a melhor faixa de áudio
    if f.get('vcodec') != 'none' and f.get('acodec') == 'none' and all_formats:
        best_audio_size = 0
        for af in all_formats:
            if af.get('acodec') != 'none' and af.get('vcodec') == 'none':
                a_sz = af.get('filesize') or af.get('filesize_approx') or 0
                if not a_sz and duration > 0 and af.get('abr'):
                    a_sz = int(af.get('abr') * 1000 * duration / 8)
                if a_sz > best_audio_size:
                    best_audio_size = a_sz
        size += best_audio_size
        
    return size


def format_filesize(bytes_size: int) -> str:
    """Formata tamanho em bytes para string legível (MB, GB, KB)"""
    if not bytes_size or bytes_size <= 0:
        return "Tamanho não informado"
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024:
            return f"~{bytes_size:.1f} {unit}"
        bytes_size /= 1024
    return f"~{bytes_size:.2f} TB"


def format_view_count(count: int) -> str:
    """Formata contagem de visualizações"""
    if not count:
        return "0"
    if count >= 1_000_000:
        return f"{count / 1_000_000:.1f}M"
    if count >= 1_000:
        return f"{count / 1_000:.1f}K"
    return str(count)


def get_available_sites() -> List[str]:
    """Retorna lista de sites suportados pelo yt-dlp"""
    import yt_dlp.extractor
    extractors = yt_dlp.extractor.list_extractors()
    return sorted([e.IE_NAME for e in extractors if hasattr(e, 'IE_NAME') and e.IE_NAME != 'generic'])


# ========== TESTE STANDALONE ==========

if __name__ == "__main__":
    import sys
    
    def progress_cb(p: DownloadProgress):
        print(f"\r{p.percent:.1f}% | {p.speed} | {p.downloaded}/{p.total} | ETA: {p.eta}", end="", flush=True)
        
    downloader = VideoDownloader()
    downloader.set_progress_callback(progress_cb)
    
    if len(sys.argv) > 1:
        url = sys.argv[1]
        print(f"Baixando: {url}")
        result = downloader.download_video(url)
        print(f"\nResultado: {result}")
    else:
        print("Uso: python downloader.py <URL>")