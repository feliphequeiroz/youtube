![YouTube Downloader Banner](./YouTube-Downloader-Feliphe-Queiroz-Gemini_Generated_Image_48ytwb48ytwb48yt.png)

# 🎬 YouTube Downloader

> Aplicação web minimalista para download de vídeos do YouTube em MP4 e extração de áudio em MP3.

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=flat&logo=flask&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

## 📸 Preview

![YouTube Downloader Interface](./YouTube-Downloader-Feliphe-Queiroz.png)
![YouTube Downloader Interface](./YouTube-Downloader-Feliphe-Queiroz-11-19-2025_12_24_AM.png)
![YouTube Downloader Interface](./YouTube-Downloader-Feliphe-Queiroz-11-19-2025_12_25_AM.png)

*Interface dark theme com preview de vídeo, seleção de qualidade e download de thumbnail*

## ✨ Features

- 🎥 **Download de vídeos** em múltiplas qualidades (720p, 1080p, 1440p, 4K)
- 🎵 **Extração de áudio** em MP3 (192kbps)
- 🖼️ **Download de thumbnail** - Passe o cursor sobre a capa e clique para baixar
- ✅ **Qualidade garantida** - você recebe exatamente a resolução escolhida
- 📝 **Nomenclatura inteligente** - arquivos nomeados como `titulo_720_mp4.mp4`
- 🖼️ **Preview visual** com thumbnail, título, duração e canal
- 🌙 **Dark theme** minimalista e moderno
- ⚡ **Rate limiting** inteligente para evitar bloqueios
- 🧹 **Limpeza automática** de arquivos temporários (1 hora)
- 📱 **Responsivo** para mobile, tablet e desktop
- 🔄 **Rotação de User-Agents** para maior confiabilidade

## 🚀 Quick Start

### Pré-requisitos

- Python 3.9 ou superior
- FFmpeg instalado

### Instalação

1. **Clone o repositório**
```bash
git clone https://github.com/seu-usuario/youtube-downloader.git
cd youtube-downloader
```

2. **Instale as dependências**
```bash
pip install -r requirements.txt
```

3. **Instale o FFmpeg**

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update && sudo apt install ffmpeg
```

**Windows:**
- Baixe em: https://ffmpeg.org/download.html
- Adicione ao PATH do sistema

4. **Execute a aplicação**
```bash
python app.py
```

5. **Acesse no navegador**
```
http://localhost:5000
```

## 🎯 Como usar

1. Cole a URL do vídeo do YouTube
2. Clique em **Buscar**
3. **Download de capa:** Passe o cursor sobre a thumbnail e clique no botão que aparece
4. Escolha o formato:
   - **Vídeo MP4** → Selecione a qualidade desejada (720p, 1080p, 1440p ou 4K)
     - ✅ **Qualidade garantida** - você recebe exatamente o que escolheu
     - 📝 Arquivo nomeado com a qualidade: `video_1080_mp4.mp4`
   - **Áudio MP3** → Clique no botão de áudio (192kbps)
     - 📝 Arquivo nomeado: `audio_mp3.mp3`
5. Aguarde o processamento
6. Download inicia automaticamente!

## 🏗️ Stack Tecnológica

**Backend:**
- Flask 3.0 (Python web framework)
- yt-dlp (YouTube download engine)
- FFmpeg (conversão de mídia)

**Frontend:**
- HTML5 + CSS3 + JavaScript puro
- Lucide Icons
- Open Sans (typography)

**Features:**
- Threading para limpeza automática
- Rate limiting por IP
- Rotação de User-Agents
- Sanitização de nomes de arquivos

## 📁 Estrutura do Projeto

```
youtube-downloader/
├── app.py                  # Backend Flask
├── requirements.txt        # Dependências Python
├── .gitignore             # Arquivos ignorados
├── README.md              # Documentação
├── templates/
│   └── index.html         # Interface HTML
└── static/
    ├── style.css          # Dark theme CSS
    └── script.js          # Lógica frontend
```

## 🎯 Qualidade Garantida

O sistema utiliza **seleção específica de formato** do yt-dlp para garantir que você receba **exatamente** a qualidade escolhida:

```python
# Format selector usado internamente
bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]
```

### Mapeamento de Qualidades

| Escolha | Resolução | Detalhes |
|---------|-----------|----------|
| **720p** | 1280×720 | HD Ready |
| **1080p** | 1920×1080 | Full HD |
| **1440p** | 2560×1440 | 2K / QHD |
| **4K** | 3840×2160 | Ultra HD |

### O que você recebe

- ✅ Vídeo na resolução exata escolhida
- ✅ Melhor áudio disponível (AAC/M4A)
- ✅ Streams combinados automaticamente (FFmpeg)
- ✅ Arquivo MP4 universal (compatível com todos os players)
- 📝 Nome do arquivo indica a qualidade real

### Fallback Inteligente

Se a qualidade escolhida não estiver disponível, o sistema faz fallback automático:

1. Tenta vídeo MP4 + áudio M4A na qualidade escolhida
2. Se não houver, tenta qualquer codec na qualidade
3. Por último, pega a melhor disponível abaixo da escolhida

**Exemplo:** Escolher 4K em vídeo só disponível até 1080p → você recebe 1080p

## ⚙️ Configurações

Você pode ajustar as configurações no `app.py`:

```python
COOLDOWN_SECONDS = 5           # Tempo entre downloads (evita bloqueio)
FILE_RETENTION_HOURS = 1       # Tempo que arquivos são mantidos
CLEANUP_INTERVAL_MINUTES = 30  # Intervalo de limpeza automática
```

## 🔧 Troubleshooting

### Erro: "FFmpeg not found"
→ Instale o FFmpeg conforme instruções acima

### Erro: "YouTube bloqueou"
→ Aguarde 1-2 minutos entre downloads. O sistema já tem rate limiting, mas o YouTube pode bloquear temporariamente IPs com muitas requisições

### Erro: "Port 5000 already in use"
→ Mude a porta no `app.py` (última linha):
```python
app.run(debug=True, port=8080)
```

### Download lento
→ Dependente da velocidade da internet. Qualidades maiores (1080p+) levam mais tempo

### Vídeo não tem a qualidade escolhida
→ Alguns vídeos não possuem todas as qualidades disponíveis
→ O sistema faz **fallback automático** para a melhor qualidade disponível menor que a escolhida
→ **Exemplo:** Escolher 4K em vídeo só disponível até 1080p → você recebe 1080p
→ O nome do arquivo sempre reflete a qualidade real baixada

### Qualidade diferente do esperado
→ Verifique se o vídeo realmente tem a qualidade no YouTube (clique na engrenagem do player)
→ Vídeos antigos podem ter qualidade máxima de 480p ou 720p
→ Use o log `[DEBUG] Formato selecionado:` no console para validar

## 🚧 Limitações Conhecidas

- Não suporta playlists (apenas vídeos únicos)
- Vídeos privados não funcionam
- Alguns vídeos com restrição de idade podem falhar
- Downloads são sequenciais (um por vez)

## 🛣️ Roadmap

- [ ] Suporte para playlists
- [ ] Download de legendas
- [ ] Queue de downloads múltiplos
- [ ] Histórico de downloads
- [ ] Escolha de pasta de destino
- [ ] Docker support
- [ ] API REST documentada

## 📝 License

MIT License - veja [LICENSE](LICENSE) para detalhes.

## 👨‍💻 Autor

**Feliphe Queiroz**

- Website: [feliphequeiroz.com](https://feliphequeiroz.com)
- GitHub: [@feliphequeiroz](https://github.com/feliphequeiroz)

---

<p align="center">
  Desenvolvido com ❤️ usando Python + Flask
</p>