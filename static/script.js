// Elementos do DOM
const urlInput = document.getElementById('urlInput');
const searchBtn = document.getElementById('searchBtn');
const loadingState = document.getElementById('loadingState');
const errorState = document.getElementById('errorState');
const videoPreview = document.getElementById('videoPreview');
const formatSelection = document.getElementById('formatSelection');
const downloadProgress = document.getElementById('downloadProgress');

// Dados do vídeo atual
let currentVideoUrl = '';
let videoInfo = null;

// Event Listeners
searchBtn.addEventListener('click', handleSearch);
urlInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') handleSearch();
});

// Funções de Estado
function showLoading() {
    hideAllStates();
    loadingState.style.display = 'block';
}

function showError(message) {
    hideAllStates();
    errorState.style.display = 'block';
    errorState.querySelector('.error__message').textContent = message;
}

function showPreview() {
    hideAllStates();
    videoPreview.style.display = 'block';
    formatSelection.style.display = 'block';
}

function showDownloadProgress(message = 'Preparando download...') {
    downloadProgress.style.display = 'block';
    downloadProgress.querySelector('.download-progress__text').textContent = message;
}

function hideDownloadProgress() {
    downloadProgress.style.display = 'none';
}

function hideAllStates() {
    loadingState.style.display = 'none';
    errorState.style.display = 'none';
    videoPreview.style.display = 'none';
    formatSelection.style.display = 'none';
    downloadProgress.style.display = 'none';
}

// Buscar informações do vídeo
async function handleSearch() {
    const url = urlInput.value.trim();
    
    if (!url) {
        showError('Por favor, insira uma URL válida do YouTube');
        return;
    }
    
    // Validação básica de URL do YouTube
    if (!url.includes('youtube.com') && !url.includes('youtu.be')) {
        showError('URL inválida. Use uma URL do YouTube');
        return;
    }
    
    currentVideoUrl = url;
    showLoading();
    
    try {
        const response = await fetch('/api/video-info', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ url }),
        });
        
        const data = await response.json();
        console.log('Video Info:', data);  // ← Adiciona isso
        
        if (!response.ok) {
            throw new Error(data.error || 'Erro ao buscar informações do vídeo');
        }
        
        videoInfo = data;
        renderVideoInfo(data);
        renderFormatOptions(data.formats);
        showPreview();
        
        // Reinicializar ícones Lucide
        lucide.createIcons();
        
    } catch (error) {
        showError(error.message);
    }
}

// Renderizar informações do vídeo
function renderVideoInfo(info) {
    document.getElementById('thumbnailImg').src = info.thumbnail;
    document.getElementById('videoTitle').textContent = info.title;
    document.getElementById('videoUploader').textContent = info.uploader;
    
    // Formatar duração
    const duration = formatDuration(info.duration);
    document.getElementById('durationText').textContent = duration;
    
    // Configurar botão de download da thumbnail
    const downloadThumbBtn = document.getElementById('downloadThumbBtn');
    downloadThumbBtn.onclick = () => handleThumbnailDownload(info.thumbnail, info.title);
}

// Renderizar opções de formato de vídeo
function renderFormatOptions(formats) {
    const container = document.getElementById('videoFormats');
    container.innerHTML = '';
    
    formats.forEach(format => {
        const button = document.createElement('button');
        button.className = 'format-btn';
        button.dataset.quality = format.quality;
        button.dataset.format = 'video';
        
        button.innerHTML = `
            <i data-lucide="film"></i>
            <div class="format-btn__content">
                <span class="format-btn__label">${format.quality}</span>
                <span class="format-btn__desc">MP4 com áudio</span>
            </div>
            <i data-lucide="download" class="format-btn__icon-action"></i>
        `;
        
        button.addEventListener('click', () => handleDownload('video', format.quality));
        container.appendChild(button);
    });
    
    // Adicionar listener para o botão de áudio
    const audioBtn = document.querySelector('.format-btn--audio');
    audioBtn.replaceWith(audioBtn.cloneNode(true)); // Remove listeners antigos
    const newAudioBtn = document.querySelector('.format-btn--audio');
    newAudioBtn.addEventListener('click', () => handleDownload('audio'));
}

// Fazer download
async function handleDownload(format, quality = null) {
    showDownloadProgress('Iniciando download...');
    
    try {
        const response = await fetch('/api/download', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                url: currentVideoUrl,
                format: format,
                quality: quality,
            }),
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            // Verificar se é erro de cooldown (429)
            if (response.status === 429) {
                throw new Error(data.error);
            }
            throw new Error(data.error || 'Erro ao fazer download');
        }
        
        // Fazer download do arquivo
        showDownloadProgress('Download pronto! Iniciando...');
        
        const link = document.createElement('a');
        link.href = data.download_url;
        link.download = data.filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        
        setTimeout(() => {
            hideDownloadProgress();
            showSuccess();
        }, 1000);
        
    } catch (error) {
        hideDownloadProgress();
        showError(error.message);
    }
}

// Mostrar mensagem de sucesso
function showSuccess() {
    const successDiv = document.createElement('div');
    successDiv.className = 'success-message';
    successDiv.innerHTML = `
        <div class="success-box">
            <i data-lucide="check-circle"></i>
            <p>Download concluído com sucesso!</p>
        </div>
    `;
    
    const main = document.querySelector('.main');
    main.insertBefore(successDiv, formatSelection);
    
    // Inicializar ícone
    lucide.createIcons();
    
    setTimeout(() => {
        successDiv.remove();
    }, 3000);
}

// Fazer download da thumbnail
async function handleThumbnailDownload(thumbnailUrl, videoTitle) {
    try {
        const response = await fetch('/api/download-thumbnail', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                thumbnail_url: thumbnailUrl,
                video_title: videoTitle,
            }),
        });
        
        if (!response.ok) {
            throw new Error('Erro ao baixar thumbnail');
        }
        
        // Criar blob e fazer download
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `${videoTitle}.jpg`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
        
    } catch (error) {
        console.error('Erro ao baixar thumbnail:', error);
        showError('Erro ao baixar a capa do vídeo');
    }
}

// Formatar duração (segundos para MM:SS ou HH:MM:SS)
function formatDuration(seconds) {
    if (!seconds) return '0:00';
    
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = Math.floor(seconds % 60);
    
    if (hours > 0) {
        return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
}
