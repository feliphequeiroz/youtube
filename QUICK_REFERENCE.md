# ⚡ Quick Reference

Guia rápido de comandos e configurações do YouTube Downloader.

## 🚀 Comandos Rápidos

```bash
# Instalar dependências
pip install -r requirements.txt

# Instalar FFmpeg (Mac)
brew install ffmpeg

# Rodar aplicação
python app.py

# Rodar com script
./start.sh

# Atualizar yt-dlp
pip install --upgrade yt-dlp
```

## 🔧 Configurações (app.py)

```python
# Rate limiting
COOLDOWN_SECONDS = 5              # Tempo entre downloads

# Limpeza automática  
FILE_RETENTION_HOURS = 1          # Tempo de vida dos arquivos
CLEANUP_INTERVAL_MINUTES = 30     # Intervalo de limpeza

# Porta
app.run(port=5000)                # Mudar porta aqui
```

## 📡 API Endpoints

```bash
# Buscar info do vídeo
POST /api/video-info
Body: {"url": "https://youtube.com/watch?v=..."}

# Baixar vídeo/áudio
POST /api/download  
Body: {
  "url": "...",
  "format": "video",      # ou "audio"
  "quality": "1080p"      # opcional
}

# Baixar thumbnail
POST /api/download-thumbnail
Body: {
  "thumbnail_url": "...",
  "video_title": "..."
}

# Servir arquivo
GET /api/file/<filename>
```

## 🎨 Classes CSS Principais

```css
/* Containers */
.container           /* Container principal */
.header              /* Cabeçalho */
.main                /* Conteúdo principal */

/* Input */
.input-group         /* Grupo de input + botão */
.input-field         /* Campo de texto */
.btn--primary        /* Botão primário */

/* Estados */
.loading             /* Estado de carregamento */
.error               /* Estado de erro */
.preview             /* Preview do vídeo */
.format-selection    /* Seleção de formatos */
.download-progress   /* Progresso de download */

/* Botões de formato */
.format-btn          /* Botão de formato */
.format-btn--audio   /* Botão de áudio (verde) */
```

## 🎯 Funções JavaScript

```javascript
// Buscar vídeo
handleSearch()

// Renderizar preview
renderVideoInfo(info)
renderFormatOptions(formats)

// Download
handleDownload(format, quality)
handleThumbnailDownload(thumbnailUrl, videoTitle)

// Estados
showLoading()
showError(message)
showPreview()
showSuccess()
hideAllStates()

// Utilitários
formatDuration(seconds)
```

## 🐛 Troubleshooting Rápido

| Erro | Solução |
|------|---------|
| FFmpeg not found | `brew install ffmpeg` |
| Port 5000 in use | Mudar porta no `app.py` |
| YouTube bloqueou | Aguardar 1-2 minutos |
| Arquivo não encontrado | Limpar pasta downloads/ |
| Import error | `pip install -r requirements.txt` |

## 📊 Status Codes

| Code | Significado |
|------|-------------|
| 200 | Sucesso |
| 400 | Erro de validação |
| 404 | Arquivo não encontrado |
| 429 | Rate limit excedido |
| 500 | Erro no servidor |

## 🔍 Logs Úteis

```python
# Ver logs de cleanup
[CLEANUP] Arquivo removido: video.mp4

# Ver logs de download
[INFO] Erro durante download, verificando arquivos...
[DEBUG] Arquivo novo encontrado: audio.mp3

# Ver logs de startup
🚀 YouTube Downloader V1 iniciado!
📂 Pasta de downloads: /path/to/downloads
⏱️  Cooldown entre downloads: 5s
```

## 📦 Estrutura de Dados

```javascript
// Video Info (response)
{
  "title": "...",
  "thumbnail": "...",
  "duration": 180,
  "uploader": "...",
  "formats": [
    {"quality": "1080p", "height": 1080},
    {"quality": "720p", "height": 720}
  ]
}

// Download Response
{
  "success": true,
  "filename": "video.mp4",
  "download_url": "/api/file/video.mp4"
}

// Error Response
{
  "error": "Mensagem de erro"
}
```

## 🎨 Color Tokens

```css
--color-bg: #0a0a0a              /* Background */
--color-primary: #3b82f6         /* Azul */
--color-success: #10b981         /* Verde */
--color-error: #ef4444           /* Vermelho */
--color-text-primary: #ffffff    /* Texto branco */
--color-text-secondary: #9ca3af  /* Texto cinza */
```

## 🔐 User-Agents Pool

1. `com.google.ios.youtube/19.29.1`
2. `com.google.android.youtube/19.16.39`
3. `Mozilla/5.0 (iPhone)...`
4. `Mozilla/5.0 (iPad)...`
5. `Mozilla/5.0 (Macintosh)...`

## 📱 Breakpoints

```css
Mobile:  < 640px
Tablet:  640px - 1024px
Desktop: > 1024px
```

---

**Imprime este arquivo para referência rápida!** 📄
