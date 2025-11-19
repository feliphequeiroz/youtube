from flask import Flask, render_template, request, jsonify, send_file
import yt_dlp
import os
import re
import time
import random
import threading
from pathlib import Path
from datetime import datetime, timedelta
import unicodedata

app = Flask(__name__)

DOWNLOAD_FOLDER = Path('downloads')
DOWNLOAD_FOLDER.mkdir(exist_ok=True)

COOLDOWN_SECONDS = 5
FILE_RETENTION_HOURS = 1
CLEANUP_INTERVAL_MINUTES = 30

last_download_time = 0

USER_AGENTS = [
    'com.google.ios.youtube/19.29.1 (iPhone16,2; U; CPU iOS 17_5_1 like Mac OS X;)',
    'com.google.android.youtube/19.16.39 (Linux; U; Android 14; en_US)',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (iPad; CPU OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
]

def sanitize_filename(filename):
    """Remove caracteres inválidos e normaliza unicode"""
    # Normalizar unicode
    filename = unicodedata.normalize('NFKD', filename)
    # Remover acentos
    filename = filename.encode('ASCII', 'ignore').decode('ASCII')
    # Remover caracteres especiais (manter apenas letras, números, espaços, hífens e underscores)
    filename = re.sub(r'[^a-zA-Z0-9\s\-_]', '', filename)
    # Substituir múltiplos espaços por um único
    filename = re.sub(r'\s+', ' ', filename).strip()
    # Substituir espaços por underscores
    filename = filename.replace(' ', '_')
    # Limitar tamanho (máximo 100 caracteres)
    if len(filename) > 100:
        filename = filename[:100]
    return filename

def get_random_user_agent():
    return random.choice(USER_AGENTS)

def get_ydl_opts():
    return {
        'quiet': True,
        'no_warnings': True,
        'extractor_args': {
            'youtube': {
                'player_client': ['ios', 'android', 'web'],
            }
        },
        'http_headers': {
            'User-Agent': get_random_user_agent(),
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9',
        },
        'socket_timeout': 30,
        'retries': 3,
    }

def cleanup_old_files():
    while True:
        try:
            now = datetime.now()
            cutoff_time = now - timedelta(hours=FILE_RETENTION_HOURS)
            
            for filepath in DOWNLOAD_FOLDER.glob('*'):
                if filepath.is_file() and not filepath.name.endswith('.part'):
                    file_time = datetime.fromtimestamp(filepath.stat().st_mtime)
                    if file_time < cutoff_time:
                        try:
                            os.remove(filepath)
                            print(f"[CLEANUP] Arquivo removido: {filepath.name}")
                        except Exception as e:
                            print(f"[CLEANUP] Erro ao remover {filepath.name}: {e}")
            
            time.sleep(CLEANUP_INTERVAL_MINUTES * 60)
            
        except Exception as e:
            print(f"[CLEANUP] Erro no thread de limpeza: {e}")
            time.sleep(60)

cleanup_thread = threading.Thread(target=cleanup_old_files, daemon=True)
cleanup_thread.start()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/video-info', methods=['POST'])
def get_video_info():
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL não fornecida'}), 400
        
        ydl_opts = get_ydl_opts()
        ydl_opts['extract_flat'] = False
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            formats = []
            seen_heights = set()
            preferred_heights = [2160, 1440, 1080, 720, 480, 360]
            
            for f in info.get('formats', []):
                height = f.get('height')
                vcodec = f.get('vcodec', 'none')
                ext = f.get('ext', '')
                fps = f.get('fps', 0)
                
                # Filtros: altura definida, tem vídeo, fps <= 60, não duplicado
                if (height and 
                    vcodec != 'none' and 
                    height not in seen_heights and
                    fps <= 60 and
                    ext in ['mp4', 'webm', '']):
                    
                    formats.append({
                        'quality': f"{height}p",
                        'height': height,
                        'format_id': f.get('format_id')
                    })
                    seen_heights.add(height)
            
            formats.sort(key=lambda x: x['height'], reverse=True)
            
            # Priorizar qualidades comuns
            if len(formats) > 4:
                main_formats = [f for f in formats if f['height'] in preferred_heights][:4]
                if len(main_formats) < 2:
                    main_formats = formats[:4]
            else:
                main_formats = formats
            
            # Debug: ver campos disponíveis
            print(f"[DEBUG] Campos disponíveis: uploader={info.get('uploader')}, channel={info.get('channel')}, creator={info.get('creator')}, uploader_id={info.get('uploader_id')}")
            
            # Tentar pegar nome do canal
            channel_name = (
                info.get('uploader') or 
                info.get('channel') or 
                info.get('creator') or 
                info.get('uploader_id') or 
                'Canal desconhecido'
            )
            
            return jsonify({
                'title': info.get('title'),
                'thumbnail': info.get('thumbnail'),
                'duration': info.get('duration'),
                'uploader': channel_name,
                'formats': main_formats
            })
            
    except yt_dlp.utils.DownloadError as e:
        error_msg = str(e)
        if 'Sign in' in error_msg or 'bot' in error_msg:
            return jsonify({'error': 'Este vídeo requer autenticação ou está com proteção extra.'}), 400
        return jsonify({'error': f'Erro: {error_msg}'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download', methods=['POST'])
def download_video():
    global last_download_time
    
    try:
        data = request.get_json()
        url = data.get('url')
        format_type = data.get('format')
        quality = data.get('quality')
        
        if not url:
            return jsonify({'error': 'URL não fornecida'}), 400
        
        time_since_last = time.time() - last_download_time
        if time_since_last < COOLDOWN_SECONDS:
            wait_time = int(COOLDOWN_SECONDS - time_since_last) + 1
            return jsonify({'error': f'Aguarde {wait_time} segundos antes do próximo download'}), 429
        
        timestamp_before = time.time()
        
        ydl_opts = get_ydl_opts()
        ydl_opts['outtmpl'] = str(DOWNLOAD_FOLDER / '%(title)s.%(ext)s')
        
        if format_type == 'audio':
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'keepvideo': False,
            })
        else:
            if quality:
                height = quality.replace('p', '')
                # Formato específico: melhor vídeo até a altura + melhor áudio
                # bestvideo[height<=X]+bestaudio garante qualidade exata
                ydl_opts['format'] = f'bestvideo[height<={height}][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<={height}]+bestaudio/best[height<={height}]'
            else:
                ydl_opts['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best'
            
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4',
            }]
            ydl_opts['merge_output_format'] = 'mp4'
        
        try:
            print(f"[DEBUG] Formato selecionado: {ydl_opts['format']}")
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                video_title = sanitize_filename(info.get('title', 'video'))
        except Exception as e:
            error_msg = str(e)
            print(f"[INFO] Erro durante download: {e}")
            if 'Sign in' in error_msg or 'bot' in error_msg or '403' in error_msg:
                return jsonify({'error': '⚠️ YouTube bloqueou este vídeo. Tente outro ou aguarde 1-2 minutos.'}), 400
            return jsonify({'error': f'Erro ao baixar: {error_msg}'}), 500
        
        last_download_time = time.time()
        time.sleep(3)
        
        new_files = []
        expected_extension = '.mp3' if format_type == 'audio' else '.mp4'
        
        for f in DOWNLOAD_FOLDER.glob('*'):
            if (f.is_file() and 
                not f.name.endswith('.part') and 
                f.name.endswith(expected_extension) and
                f.stat().st_mtime > timestamp_before):
                new_files.append(f)
        
        if not new_files:
            all_files = [f for f in DOWNLOAD_FOLDER.glob(f'*{expected_extension}') 
                        if f.is_file() and not f.name.endswith('.part')]
            if all_files:
                filepath = max(all_files, key=lambda f: f.stat().st_mtime)
            else:
                return jsonify({'error': 'Arquivo não encontrado após download'}), 500
        else:
            filepath = max(new_files, key=lambda f: f.stat().st_mtime)
        
        # Renomear arquivo com padrão: titulo_qualidade.extensao
        if format_type == 'audio':
            new_filename = f"{video_title}_mp3.mp3"
        else:
            quality_label = quality.replace('p', '') if quality else 'best'
            new_filename = f"{video_title}_{quality_label}_mp4.mp4"
        
        new_filepath = DOWNLOAD_FOLDER / new_filename
        
        # Renomear se necessário
        if filepath != new_filepath:
            try:
                filepath.rename(new_filepath)
                filepath = new_filepath
            except Exception as e:
                print(f"[INFO] Não foi possível renomear arquivo: {e}")
        
        return jsonify({
            'success': True,
            'filename': filepath.name,
            'download_url': f'/api/file/{filepath.name}'
        })
            
    except yt_dlp.utils.DownloadError as e:
        error_msg = str(e)
        if 'Sign in' in error_msg or 'bot' in error_msg or '403' in error_msg:
            return jsonify({'error': '⚠️ YouTube bloqueou. Aguarde 1-2 minutos e tente novamente.'}), 400
        return jsonify({'error': f'Erro: {error_msg}'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download-thumbnail', methods=['POST'])
def download_thumbnail():
    """Baixa a thumbnail do vídeo"""
    try:
        import requests
        from io import BytesIO
        
        data = request.get_json()
        thumbnail_url = data.get('thumbnail_url')
        video_title = data.get('video_title', 'thumbnail')
        
        if not thumbnail_url:
            return jsonify({'error': 'URL da thumbnail não fornecida'}), 400
        
        # Baixar imagem
        response = requests.get(thumbnail_url, timeout=10)
        response.raise_for_status()
        
        # Sanitizar nome do arquivo
        filename = sanitize_filename(video_title) + '.jpg'
        
        # Criar BytesIO para enviar
        img_io = BytesIO(response.content)
        img_io.seek(0)
        
        return send_file(
            img_io,
            mimetype='image/jpeg',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/file/<path:filename>')
def download_file(filename):
    try:
        from urllib.parse import unquote
        filename = unquote(filename)
        filepath = DOWNLOAD_FOLDER / filename
        
        if filepath.exists():
            return send_file(filepath, as_attachment=True, download_name=filename)
        else:
            return jsonify({'error': f'Arquivo não encontrado: {filename}'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 YouTube Downloader V1 iniciado!")
    print(f"📂 Pasta de downloads: {DOWNLOAD_FOLDER.absolute()}")
    print(f"⏱️  Cooldown entre downloads: {COOLDOWN_SECONDS}s")
    print(f"🧹 Limpeza automática: a cada {CLEANUP_INTERVAL_MINUTES} minutos")
    print(f"📁 Arquivos mantidos por: {FILE_RETENTION_HOURS} hora(s)")
    print("📍 Acesse: http://localhost:5000")
    print("⚡ Pressione CTRL+C para parar\n")
    app.run(debug=True, port=5000)
