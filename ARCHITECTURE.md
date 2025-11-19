# 🏗️ Arquitetura do Projeto

Documentação técnica da estrutura e funcionamento do YouTube Downloader.

## 📁 Estrutura de Diretórios

```
youtube-downloader/
│
├── 📄 app.py                    # Backend Flask principal
├── 📄 requirements.txt          # Dependências Python
├── 📄 start.sh                  # Script de inicialização
├── 📄 .gitignore               # Arquivos ignorados pelo Git
│
├── 📝 README.md                 # Documentação principal
├── 📝 CHANGELOG.md              # Histórico de versões
├── 📝 DEPLOY.md                 # Guia de deploy
├── 📝 CONTRIBUTING.md           # Guia de contribuição
├── 📝 LICENSE                   # Licença MIT
│
├── 📂 templates/
│   └── index.html              # Interface HTML principal
│
├── 📂 static/
│   ├── style.css               # Dark theme CSS
│   └── script.js               # Lógica frontend
│
└── 📂 downloads/                # Pasta temporária (auto-criada)
    └── [arquivos temporários]
```

## 🔄 Fluxo de Dados

```
┌─────────────┐
│   Usuario   │
└──────┬──────┘
       │ 1. Cola URL
       ▼
┌──────────────────┐
│  Frontend (JS)   │
│  script.js       │
└──────┬───────────┘
       │ 2. POST /api/video-info
       ▼
┌──────────────────────────┐
│  Backend (Flask)         │
│  app.py                  │
│  └─► get_video_info()    │
└──────┬───────────────────┘
       │ 3. yt-dlp extract_info()
       ▼
┌──────────────────┐
│   YouTube API    │
└──────┬───────────┘
       │ 4. Retorna metadata
       ▼
┌──────────────────┐
│  Frontend (JS)   │
│  Renderiza UI    │
└──────┬───────────┘
       │ 5. Usuario escolhe formato
       ▼
┌──────────────────────────┐
│  Backend (Flask)         │
│  └─► download_video()    │
└──────┬───────────────────┘
       │ 6. yt-dlp download + FFmpeg convert
       ▼
┌──────────────────┐
│  /downloads/     │
│  arquivo.mp4     │
└──────┬───────────┘
       │ 7. /api/file/<filename>
       ▼
┌─────────────┐
│   Usuario   │
│  Download!  │
└─────────────┘
```

## 🧩 Componentes Principais

### Backend (app.py)

**Rotas:**
- `GET /` → Renderiza index.html
- `POST /api/video-info` → Busca metadados do vídeo
- `POST /api/download` → Inicia download
- `POST /api/download-thumbnail` → Download da capa do vídeo
- `GET /api/file/<filename>` → Serve arquivo para download

**Features:**
- Thread de limpeza automática (`cleanup_old_files()`)
- Rotação de User-Agents (`get_random_user_agent()`)
- Rate limiting global (5 segundos)
- Sanitização de nomes (`sanitize_filename()`)

**Configurações:**
```python
COOLDOWN_SECONDS = 5           # Rate limit
FILE_RETENTION_HOURS = 1       # Tempo de vida dos arquivos
CLEANUP_INTERVAL_MINUTES = 30  # Intervalo de limpeza
```

### Frontend (script.js)

**Funções principais:**
- `handleSearch()` → Busca info do vídeo
- `renderVideoInfo()` → Renderiza preview
- `renderFormatOptions()` → Cria botões de qualidade
- `handleDownload()` → Inicia download
- `formatDuration()` → Formata tempo MM:SS

**Estados:**
- Loading → Buscando informações
- Error → Exibe mensagem de erro
- Preview → Mostra thumbnail + formatos
- Download Progress → Processando download
- Success → Download concluído

### Estilos (style.css)

**Design System:**
```css
/* Colors */
--color-bg: #0a0a0a              /* Background principal */
--color-bg-card: #1a1a1a         /* Cards */
--color-primary: #3b82f6         /* Azul */
--color-success: #10b981         /* Verde (áudio) */

/* Spacing */
--space-sm: 8px
--space-md: 16px
--space-lg: 24px

/* Typography */
--font-family: 'Open Sans'
--font-size-md: 16px
```

**Componentes:**
- `.header` → Cabeçalho com ícone
- `.input-group` → Campo de URL + botão
- `.preview` → Thumbnail + info do vídeo
- `.format-btn` → Botões de qualidade
- `.loading` → Spinner animado

## 🔐 Segurança

**Rate Limiting:**
- 5 segundos entre downloads
- Previne bloqueio do YouTube
- Retorna erro 429 se violar

**Sanitização:**
- Remove caracteres inválidos de nomes
- Normaliza unicode (NFKD)
- Previne path traversal

**Headers:**
- Rotação de User-Agents
- Headers HTTP realistas
- Player client rotation (iOS/Android/Web)

## ⚙️ Dependências Externas

**Python:**
- `Flask` → Web framework
- `yt-dlp` → YouTube download engine

**Sistema:**
- `FFmpeg` → Conversão de mídia
- `Python 3.9+` → Runtime

**Frontend:**
- `Lucide Icons` → CDN de ícones
- `Google Fonts` → Open Sans

## 🧹 Limpeza Automática

**Thread daemon** roda em background:

```python
def cleanup_old_files():
    while True:
        # Remove arquivos > 1 hora
        # Executa a cada 30 minutos
        time.sleep(1800)
```

**Critérios:**
- Arquivos com +1 hora de idade
- Ignora arquivos .part (em download)
- Logs de remoção no console

## 📊 Performance

**Otimizações:**
- Conversão assíncrona (FFmpeg)
- Cleanup em thread separada
- Timeout de 30s para requests
- 3 tentativas em caso de erro
- Arquivos temporários deletados automaticamente

**Gargalos potenciais:**
- Conversão de vídeos grandes (>1GB)
- Múltiplos downloads simultâneos
- Largura de banda do servidor

## 🐛 Debug

**Logs importantes:**
```
[CLEANUP] Arquivo removido: video.mp4
[INFO] Erro durante download, verificando arquivos...
[DEBUG] Arquivo novo encontrado: audio.mp3
```

**Variáveis de debug:**
```python
# Ativar verbose no yt-dlp
ydl_opts['quiet'] = False
ydl_opts['verbose'] = True
```

---

**Dúvidas técnicas?** Abra uma issue no GitHub!
