"""
Módulo de conversão de imagens
Suporta PNG, JPEG, JPG, PDF, BMP, TIFF, WebP, ICO, GIF
"""

from PIL import Image, ImageOps
import os
from pathlib import Path
from typing import List, Optional, Callable, Tuple, Dict, Any
from dataclasses import dataclass
from pathlib import Path
import threading
from datetime import datetime


@dataclass
class ConversionProgress:
    """Progresso da conversão"""
    current: int
    total: int
    current_file: str
    status: str  # 'converting', 'completed', 'error'
    percent: float


@dataclass
class ImageInfo:
    """Informações da imagem"""
    path: str
    filename: str
    format: str
    size: Tuple[int, int]
    mode: str
    filesize: int
    filesize_str: str


# Formatos suportados
SUPPORTED_FORMATS = {
    'PNG': {'.png'},
    'JPEG': {'.jpg', '.jpeg', '.jpe', '.jfif'},
    'PDF': {'.pdf'},
    'BMP': {'.bmp', '.dib'},
    'TIFF': {'.tiff', '.tif'},
    'WEBP': {'.webp'},
    'ICO': {'.ico'},
    'GIF': {'.gif'},
    'PPM': {'.ppm', '.pgm', '.pbm'},
}

# Extensões de entrada suportadas (todas que o PIL abre)
INPUT_EXTENSIONS = set()
for exts in SUPPORTED_FORMATS.values():
    INPUT_EXTENSIONS.update(exts)

# Extensões de saída suportadas
OUTPUT_FORMATS = list(SUPPORTED_FORMATS.keys())
OUTPUT_EXTENSIONS = {
    'PNG': '.png',
    'JPEG': '.jpg',
    'JPG': '.jpg',
    'PDF': '.pdf',
    'BMP': '.bmp',
    'TIFF': '.tiff',
    'WEBP': '.webp',
    'ICO': '.ico',
    'GIF': '.gif',
}


class ImageConverter:
    """Classe para conversão de imagens em lote"""
    
    def __init__(self, output_folder: str = None):
        self.output_folder = output_folder or str(Path.home() / "Downloads" / "ImageConverter")
        Path(self.output_folder).mkdir(parents=True, exist_ok=True)
        self.progress_callback: Optional[Callable[[ConversionProgress], None]] = None
        self.cancel_conversion = False
        
    def set_progress_callback(self, callback: Callable[[ConversionProgress], None]):
        """Define callback de progresso"""
        self.progress_callback = callback
    
    def cancel(self):
        """Cancela conversão em andamento"""
        self.cancel_conversion = True
    
    def get_image_info(self, filepath: str) -> ImageInfo:
        """Obtém informações da imagem"""
        path = Path(filepath)
        with Image.open(filepath) as img:
            filesize = path.stat().st_size
            return ImageInfo(
                path=str(path),
                filename=path.name,
                format=img.format or path.suffix.upper().lstrip('.'),
                size=img.size,
                mode=img.mode,
                filesize=filesize,
                filesize_str=self._format_filesize(filesize)
            )
    
    def _format_filesize(self, bytes_size: int) -> str:
        """Formata tamanho do arquivo"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024
        return f"{bytes_size:.1f} TB"
    
    def validate_input_files(self, filepaths: List[str]) -> Tuple[List[str], List[str]]:
        """Valida arquivos de entrada, retorna (válidos, inválidos)"""
        valid = []
        invalid = []
        for fp in filepaths:
            path = Path(fp)
            if path.suffix.lower() in INPUT_EXTENSIONS and path.exists():
                try:
                    with Image.open(fp) as img:
                        img.verify()
                    valid.append(fp)
                except Exception:
                    invalid.append(fp)
            else:
                invalid.append(fp)
        return valid, invalid
    
    def convert_single(
        self,
        input_path: str,
        output_format: str,
        quality: int = 95,
        dpi: Tuple[int, int] = (300, 300),
        resize: Optional[Tuple[int, int]] = None,
        maintain_aspect: bool = True,
        background_color: Tuple[int, int, int] = (255, 255, 255),
        custom_name: str = None
    ) -> Dict[str, Any]:
        """Converte uma única imagem"""
        try:
            input_path = Path(input_path)
            output_format = output_format.upper()
            
            if output_format not in OUTPUT_EXTENSIONS:
                return {'success': False, 'error': f'Formato não suportado: {output_format}'}
            
            ext = OUTPUT_EXTENSIONS[output_format]
            
            # Nome do arquivo de saída
            if custom_name:
                output_name = f"{custom_name}{ext}"
            else:
                output_name = f"{input_path.stem}{ext}"
            
            output_path = Path(self.output_folder) / output_name
            
            # Evitar sobrescrever
            counter = 1
            original_output = output_path
            while output_path.exists():
                stem = original_output.stem
                output_path = original_output.parent / f"{stem}_{counter}{ext}"
                counter += 1
            
            with Image.open(input_path) as img:
                # Converter modo se necessário
                if output_format in ['JPEG', 'JPG', 'PDF'] and img.mode in ('RGBA', 'LA', 'P'):
                    # Criar background branco para formatos sem transparência
                    background = Image.new('RGB', img.size, background_color)
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    if img.mode in ('RGBA', 'LA'):
                        background.paste(img, mask=img.split()[-1])
                    else:
                        background.paste(img)
                    img = background
                elif output_format == 'PDF' and img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Redimensionar se solicitado
                if resize:
                    if maintain_aspect:
                        img.thumbnail(resize, Image.Resampling.LANCZOS)
                    else:
                        img = img.resize(resize, Image.Resampling.LANCZOS)
                
                # Salvar com opções específicas por formato
                save_kwargs = {}
                
                if output_format in ['JPEG', 'JPG']:
                    save_kwargs['quality'] = quality
                    save_kwargs['optimize'] = True
                    save_kwargs['progressive'] = True
                    
                elif output_format == 'PNG':
                    save_kwargs['optimize'] = True
                    save_kwargs['compress_level'] = 6
                    
                elif output_format == 'WEBP':
                    save_kwargs['quality'] = quality
                    save_kwargs['method'] = 6
                    
                elif output_format == 'TIFF':
                    save_kwargs['compression'] = 'tiff_lzw'
                    
                elif output_format == 'PDF':
                    save_kwargs['resolution'] = dpi[0]
                    save_kwargs['save_all'] = True
                    
                elif output_format == 'ICO':
                    # ICO precisa de tamanhos específicos
                    sizes = [(16,16), (32,32), (48,48), (64,64), (128,128), (256,256)]
                    img.save(output_path, format='ICO', sizes=sizes)
                    return {'success': True, 'output_path': str(output_path), 'filename': output_path.name}
                
                img.save(output_path, format=output_format, **save_kwargs)
            
            return {
                'success': True,
                'output_path': str(output_path),
                'filename': output_path.name,
                'format': output_format,
                'size': img.size
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def convert_batch(
        self,
        filepaths: List[str],
        output_format: str,
        quality: int = 95,
        dpi: Tuple[int, int] = (300, 300),
        resize: Optional[Tuple[int, int]] = None,
        maintain_aspect: bool = True,
        background_color: Tuple[int, int, int] = (255, 255, 255),
        progress_callback: Callable = None
    ) -> Dict[str, Any]:
        """Converte múltiplas imagens em lote"""
        self.cancel_conversion = False
        if progress_callback:
            self.set_progress_callback(progress_callback)
        
        valid_files, invalid_files = self.validate_input_files(filepaths)
        
        results = {
            'success': [],
            'failed': [],
            'skipped': invalid_files
        }
        
        total = len(valid_files)
        for i, filepath in enumerate(valid_files):
            if self.cancel_conversion:
                results['failed'].extend(valid_files[i:])
                break
            
            filename = Path(filepath).name
            
            if self.progress_callback:
                self.progress_callback(ConversionProgress(
                    current=i + 1,
                    total=total,
                    current_file=filename,
                    status='converting',
                    percent=(i / total) * 100
                ))
            
            result = self.convert_single(
                filepath,
                output_format,
                quality=quality,
                dpi=dpi,
                resize=resize,
                maintain_aspect=maintain_aspect,
                background_color=background_color
            )
            
            if result['success']:
                results['success'].append(result)
            else:
                results['failed'].append({'file': filepath, 'error': result.get('error', 'Erro desconhecido')})
        
        if self.progress_callback:
            self.progress_callback(ConversionProgress(
                current=total,
                total=total,
                current_file='Concluído',
                status='completed',
                percent=100
            ))
        
        return results
    
    def convert_to_pdf(
        self,
        filepaths: List[str],
        output_name: str = None,
        dpi: Tuple[int, int] = (300, 300),
        page_size: str = 'A4',
        margin: int = 20
    ) -> Dict[str, Any]:
        """Converte múltiplas imagens em um único PDF multipágina"""
        try:
            valid_files, invalid_files = self.validate_input_files(filepaths)
            
            if not valid_files:
                return {'success': False, 'error': 'Nenhuma imagem válida para converter'}
            
            if not output_name:
                output_name = f"imagens_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            elif not output_name.lower().endswith('.pdf'):
                output_name += '.pdf'
            
            output_path = Path(self.output_folder) / output_name
            
            # Evitar sobrescrever
            counter = 1
            original_output = output_path
            while output_path.exists():
                stem = original_output.stem
                output_path = original_output.parent / f"{stem}_{counter}.pdf"
                counter += 1
            
            images = []
            for fp in valid_files:
                with Image.open(fp) as img:
                    if img.mode != 'RGB':
                        if img.mode in ('RGBA', 'LA', 'P'):
                            bg = Image.new('RGB', img.size, (255, 255, 255))
                            if img.mode == 'P':
                                img = img.convert('RGBA')
                            if img.mode in ('RGBA', 'LA'):
                                bg.paste(img, mask=img.split()[-1])
                            else:
                                bg.paste(img)
                            img = bg
                        else:
                            img = img.convert('RGB')
                    
                    # Redimensionar para caber na página A4 se necessário
                    page_width, page_height = self._get_page_size(page_size)
                    img.thumbnail((page_width - 2*margin, page_height - 2*margin), Image.Resampling.LANCZOS)
                    
                    # Centralizar na página
                    new_img = Image.new('RGB', (page_width, page_height), (255, 255, 255))
                    x = (page_width - img.width) // 2
                    y = (page_height - img.height) // 2
                    new_img.paste(img, (x, y))
                    images.append(new_img)
            
            if images:
                images[0].save(
                    output_path,
                    'PDF',
                    save_all=True,
                    append_images=images[1:],
                    resolution=dpi[0]
                )
                
                return {
                    'success': True,
                    'output_path': str(output_path),
                    'filename': output_path.name,
                    'pages': len(images),
                    'skipped': invalid_files
                }
            else:
                return {'success': False, 'error': 'Nenhuma imagem processada'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _get_page_size(self, page_size: str) -> Tuple[int, int]:
        """Retorna tamanho da página em pixels (300 DPI)"""
        sizes_mm = {
            'A4': (210, 297),
            'A3': (297, 420),
            'A5': (148, 210),
            'Letter': (215.9, 279.4),
            'Legal': (215.9, 355.6),
        }
        mm = sizes_mm.get(page_size, sizes_mm['A4'])
        return (int(mm[0] * 300 / 25.4), int(mm[1] * 300 / 25.4))


def get_supported_input_formats() -> List[str]:
    """Retorna lista de formatos de entrada suportados"""
    return sorted(list(INPUT_EXTENSIONS))


def get_supported_output_formats() -> List[str]:
    """Retorna lista de formatos de saída suportados"""
    return OUTPUT_FORMATS


def get_format_description(format_name: str) -> str:
    """Retorna descrição do formato"""
    descriptions = {
        'PNG': 'PNG - Sem perdas, suporta transparência',
        'JPEG': 'JPEG - Compressão com perdas, ideal para fotos',
        'JPG': 'JPG - Mesmo que JPEG',
        'PDF': 'PDF - Documento portátil, multipágina',
        'BMP': 'BMP - Bitmap sem compressão',
        'TIFF': 'TIFF - Alta qualidade, profissional',
        'WEBP': 'WEBP - Moderno, boa compressão',
        'ICO': 'ICO - Ícones do Windows',
        'GIF': 'GIF - Animações, cores limitadas',
    }
    return descriptions.get(format_name.upper(), format_name)


def validate_image_file(filepath: str) -> bool:
    """Valida se arquivo é imagem válida"""
    try:
        path = Path(filepath)
        if path.suffix.lower() not in INPUT_EXTENSIONS:
            return False
        with Image.open(filepath) as img:
            img.verify()
        return True
    except Exception:
        return False