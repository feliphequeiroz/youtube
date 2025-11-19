# 📋 Changelog

## [1.0.0] - 2025-11-18

### ✨ Features
- Download de vídeos em múltiplas qualidades (720p, 1080p, 1440p, 4K)
- Extração de áudio em MP3 (192kbps)
- **Download de thumbnail** - Hover sobre a capa revela botão de download
- Preview visual com thumbnail, título, duração e uploader
- Interface dark theme minimalista
- Lucide Icons integration
- Favicon personalizado

### 🔧 Backend
- Thread de limpeza automática (a cada 30 minutos)
- Arquivos mantidos por 1 hora
- Rotação de User-Agents (5 diferentes: iOS, Android, Web)
- Rate limiting de 5 segundos entre downloads
- Sanitização de nomes de arquivos unicode
- Timeout e retries configurados (30s, 3 tentativas)
- Suporte para formatos .mp4, .webm, .mkv

### 🎨 Design
- Dark theme total (#0a0a0a background)
- Lucide Icons (substituindo Font Awesome)
- Open Sans typography
- Responsivo mobile-first
- Animações suaves
- Estados visuais claros (loading, error, success)

### 🛡️ Segurança & Performance
- Cooldown para evitar bloqueio do YouTube
- Limpeza automática de arquivos temporários
- Headers HTTP otimizados
- Player client rotation (iOS, Android, Web)

### 📝 Documentação
- README profissional com badges
- Guia de deploy (Railway, Render, Docker, VPS)
- License MIT
- .gitignore configurado
- Troubleshooting guide

### 🐛 Bug Fixes
- Correção de caracteres especiais em nomes de arquivo
- Tratamento de arquivos .part
- Fallback para arquivo mais recente quando nome não bate
- Mensagens de erro mais claras

---

## Próximas versões

### [1.1.0] - Planejado
- [ ] Suporte para playlists
- [ ] Download de legendas
- [ ] Histórico de downloads

### [2.0.0] - Futuro
- [ ] API REST documentada
- [ ] Queue de downloads múltiplos
- [ ] Docker support oficial
- [ ] Sistema de usuários
