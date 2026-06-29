// ==================== MODERN JAVASCRIPT ====================
// Analise.js - Functional and Modern JavaScript

// State Management
const AppState = {
    theme: localStorage.getItem('theme') || 'light',
    menuOpen: false,
    tablesHighlighted: false,
    currentSection: 'dataset'
};

// DOM Elements Cache
const DOM = {
    body: document.body,
    themeToggleBtn: document.getElementById('themeToggleBtn'),
    printBtn: document.getElementById('printBtn'),
    highlightTablesBtn: document.getElementById('highlightTablesBtn'),
    toggleMenuBtn: document.getElementById('toggleMenuBtn'),
    closeMenuBtn: document.getElementById('closeMenuBtn'),
    sideMenu: document.getElementById('sideMenu'),
    menuOverlay: document.getElementById('menuOverlay'),
    dataTable: document.getElementById('datasetPreview'),
    controlBar: document.getElementById('controlBar')
};

// ==================== THEME MANAGEMENT ====================
class ThemeManager {
    static init() {
        if (AppState.theme === 'dark') {
            this.enableDarkMode();
        }
        DOM.themeToggleBtn.addEventListener('click', () => this.toggle());
    }
    
    static enableDarkMode() {
        document.body.setAttribute('data-theme', 'dark');
        DOM.themeToggleBtn.innerHTML = '<i class="fas fa-sun"></i><span>Modo Claro</span>';
        AppState.theme = 'dark';
        localStorage.setItem('theme', 'dark');
    }
    
    static enableLightMode() {
        document.body.removeAttribute('data-theme');
        DOM.themeToggleBtn.innerHTML = '<i class="fas fa-moon"></i><span>Modo Escuro</span>';
        AppState.theme = 'light';
        localStorage.setItem('theme', 'light');
    }
    
    static toggle() {
        if (AppState.theme === 'dark') {
            this.enableLightMode();
        } else {
            this.enableDarkMode();
        }
        this.showToast(`Modo ${AppState.theme === 'dark' ? 'escuro' : 'claro'} ativado`, 'info');
    }
    
    static showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.innerHTML = `
            <i class="fas ${type === 'success' ? 'fa-check-circle' : type === 'error' ? 'fa-exclamation-circle' : 'fa-info-circle'}"></i>
            <span>${message}</span>
        `;
        toast.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: var(--bg-secondary);
            color: var(--text-primary);
            padding: 12px 20px;
            border-radius: 12px;
            border-left: 4px solid ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#3b82f6'};
            box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1);
            z-index: 10000;
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 0.875rem;
            animation: slideIn 0.3s ease;
        `;
        document.body.appendChild(toast);
        setTimeout(() => {
            toast.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }
}

// ==================== MENU MANAGEMENT ====================
class MenuManager {
    static init() {
        DOM.toggleMenuBtn.addEventListener('click', () => this.open());
        DOM.closeMenuBtn.addEventListener('click', () => this.close());
        DOM.menuOverlay.addEventListener('click', () => this.close());
        
        // Close menu on link click (mobile)
        document.querySelectorAll('.menu-link').forEach(link => {
            link.addEventListener('click', (e) => {
                this.close();
                // Smooth scroll to section
                e.preventDefault();
                const targetId = link.getAttribute('href');
                const targetElement = document.querySelector(targetId);
                if (targetElement) {
                    targetElement.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            });
        });
    }
    
    static open() {
        DOM.sideMenu.classList.add('open');
        DOM.menuOverlay.classList.add('active');
        AppState.menuOpen = true;
    }
    
    static close() {
        DOM.sideMenu.classList.remove('open');
        DOM.menuOverlay.classList.remove('active');
        AppState.menuOpen = false;
    }
}

// ==================== TABLE HIGHLIGHT ====================
class TableManager {
    static init() {
        DOM.highlightTablesBtn.addEventListener('click', () => this.toggleHighlight());
    }
    
    static toggleHighlight() {
        const tables = document.querySelectorAll('.data-table');
        if (AppState.tablesHighlighted) {
            tables.forEach(table => table.classList.remove('highlight'));
            DOM.highlightTablesBtn.innerHTML = '<i class="fas fa-table"></i><span>Destacar Tabelas</span>';
            AppState.tablesHighlighted = false;
            ThemeManager.showToast('Tabelas sem destaque', 'info');
        } else {
            tables.forEach(table => table.classList.add('highlight'));
            DOM.highlightTablesBtn.innerHTML = '<i class="fas fa-table"></i><span>Remover Destaque</span>';
            AppState.tablesHighlighted = true;
            ThemeManager.showToast('Tabelas destacadas', 'success');
        }
    }
}

// ==================== PRINT FUNCTIONALITY ====================
class PrintManager {
    static init() {
        DOM.printBtn.addEventListener('click', () => this.print());
    }
    
    static print() {
        const originalTitle = document.title;
        document.title = 'EL-PRED - Relatório de Análise EDA';
        
        // Add print-specific styles
        const style = document.createElement('style');
        style.textContent = `
            @media print {
                .control-bar, .side-menu, .menu-overlay, .main-header .header-meta {
                    display: none !important;
                }
                .section {
                    break-inside: avoid;
                    page-break-inside: avoid;
                }
                .chart-card {
                    break-inside: avoid;
                    page-break-inside: avoid;
                }
                body {
                    font-size: 10pt;
                }
            }
        `;
        document.head.appendChild(style);
        
        window.print();
        
        setTimeout(() => {
            document.head.removeChild(style);
            document.title = originalTitle;
        }, 100);
        
        ThemeManager.showToast('Preparando impressão...', 'info');
    }
}

// ==================== SCROLL SPY ====================
class ScrollSpy {
    static init() {
        const sections = document.querySelectorAll('.section');
        const navLinks = document.querySelectorAll('.menu-link');
        
        const observerOptions = {
            threshold: 0.3,
            rootMargin: '-100px 0px -100px 0px'
        };
        
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const id = entry.target.getAttribute('id');
                    AppState.currentSection = id;
                    
                    // Update active nav link
                    navLinks.forEach(link => {
                        link.style.background = 'transparent';
                        if (link.getAttribute('href') === `#${id}`) {
                            link.style.background = 'var(--bg-tertiary)';
                        }
                    });
                }
            });
        }, observerOptions);
        
        sections.forEach(section => observer.observe(section));
    }
}

// ==================== STATS COUNTER ANIMATION ====================
class StatsCounter {
    static init() {
        const stats = document.querySelectorAll('.stats-value');
        
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const element = entry.target;
                    const originalText = element.textContent;
                    const value = parseFloat(originalText);
                    
                    if (!isNaN(value)) {
                        // Determinar a unidade correta baseada no texto original
                        let unit = '';
                        if (originalText.includes('V')) {
                            unit = ' V';
                        } else if (originalText.includes('A')) {
                            unit = ' A';
                        } else if (originalText.includes('%')) {
                            unit = '%';
                        } else if (originalText.includes('min')) {
                            unit = ' min';
                        } else if (originalText.includes('°C') || originalText.includes('C')) {
                            unit = ' °C';
                        } else if (originalText.includes('$')) {
                            unit = '';
                        } else {
                            // Para números sem unidade (ex: 50 voos)
                            unit = '';
                        }
                        
                        this.animateValue(element, 0, value, 1000, unit, originalText);
                    }
                    observer.unobserve(element);
                }
            });
        }, { threshold: 0.5 });
        
        stats.forEach(stat => observer.observe(stat));
    }
    
    static animateValue(element, start, end, duration, unit, originalText) {
        const range = end - start;
        const increment = range / (duration / 16);
        let current = start;
        
        // Preservar o formato original (sem decimais se não tiver)
        const hasDecimal = originalText.includes('.');
        
        const updateValue = () => {
            current += increment;
            if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
                // Formatar o valor final
                let finalValue;
                if (hasDecimal) {
                    finalValue = end.toFixed(2);
                } else {
                    finalValue = Math.round(end);
                }
                element.textContent = finalValue + unit;
                return;
            }
            // Formatar o valor atual
            let currentValue;
            if (hasDecimal) {
                currentValue = current.toFixed(2);
            } else {
                currentValue = Math.round(current);
            }
            element.textContent = currentValue + unit;
            requestAnimationFrame(updateValue);
        };
        
        requestAnimationFrame(updateValue);
    }
}
// ==================== CHART IMAGE FALLBACK ====================
class ChartManager {
    static init() {
        const chartImages = document.querySelectorAll('.chart-img');
        
        chartImages.forEach(img => {
            img.addEventListener('error', () => {
                // Create placeholder for missing images
                const parent = img.parentElement;
                const fallback = document.createElement('div');
                fallback.className = 'chart-placeholder';
                fallback.innerHTML = `
                    <i class="fas fa-chart-line" style="font-size: 4rem; color: var(--primary);"></i>
                    <p style="margin-top: 1rem; color: var(--text-tertiary);">Gráfico não disponível</p>
                    <p style="font-size: 0.75rem; color: var(--text-tertiary);">Execute o script Python para gerar os gráficos</p>
                `;
                fallback.style.cssText = `
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: center;
                    min-height: 300px;
                    background: var(--bg-tertiary);
                    border-radius: 8px;
                    padding: 2rem;
                `;
                img.style.display = 'none';
                parent.appendChild(fallback);
            });
        });
    }
}

// ==================== SMOOTH SCROLL ====================
class SmoothScroll {
    static init() {
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function(e) {
                const targetId = this.getAttribute('href');
                if (targetId === '#') return;
                
                const targetElement = document.querySelector(targetId);
                if (targetElement) {
                    e.preventDefault();
                    targetElement.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
    }
}

// ==================== KEYBOARD SHORTCUTS ====================
class KeyboardShortcuts {
    static init() {
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + D: Toggle dark mode
            if ((e.ctrlKey || e.metaKey) && e.key === 'd') {
                e.preventDefault();
                ThemeManager.toggle();
            }
            
            // Ctrl/Cmd + P: Print
            if ((e.ctrlKey || e.metaKey) && e.key === 'p') {
                e.preventDefault();
                PrintManager.print();
            }
            
            // Escape: Close menu
            if (e.key === 'Escape' && AppState.menuOpen) {
                MenuManager.close();
            }
            
            // Ctrl/Cmd + M: Toggle menu
            if ((e.ctrlKey || e.metaKey) && e.key === 'm') {
                e.preventDefault();
                if (AppState.menuOpen) {
                    MenuManager.close();
                } else {
                    MenuManager.open();
                }
            }
        });
    }
}

// ==================== RESIZE HANDLER ====================
class ResizeHandler {
    static init() {
        let resizeTimeout;
        window.addEventListener('resize', () => {
            clearTimeout(resizeTimeout);
            resizeTimeout = setTimeout(() => {
                if (window.innerWidth > 768 && AppState.menuOpen) {
                    MenuManager.close();
                }
            }, 250);
        });
    }
}

// ==================== DATA ENHANCEMENT ====================
class DataEnhancer {
    static init() {
        this.addTimestamps();
        this.addTooltips();
    }
    
    static addTimestamps() {
        const lastUpdate = new Date().toLocaleString('pt-BR');
        const footer = document.querySelector('.footer-copyright');
        if (footer) {
            const timestamp = document.createElement('p');
            timestamp.style.fontSize = '0.75rem';
            timestamp.style.marginTop = '0.5rem';
            timestamp.innerHTML = `<i class="fas fa-clock"></i> Última atualização: ${lastUpdate}`;
            footer.appendChild(timestamp);
        }
    }
    
    static addTooltips() {
        const elementsWithTitle = document.querySelectorAll('[title]');
        elementsWithTitle.forEach(el => {
            el.addEventListener('mouseenter', (e) => {
                const tooltip = document.createElement('div');
                tooltip.className = 'custom-tooltip';
                tooltip.textContent = el.getAttribute('title');
                tooltip.style.cssText = `
                    position: fixed;
                    background: var(--bg-secondary);
                    color: var(--text-primary);
                    padding: 4px 8px;
                    border-radius: 4px;
                    font-size: 0.75rem;
                    box-shadow: var(--card-shadow);
                    z-index: 10000;
                    pointer-events: none;
                    border: 1px solid var(--border-color);
                `;
                document.body.appendChild(tooltip);
                
                const updatePosition = (e) => {
                    tooltip.style.left = e.pageX + 10 + 'px';
                    tooltip.style.top = e.pageY - 10 + 'px';
                };
                
                updatePosition(e);
                el.addEventListener('mousemove', updatePosition);
                
                el.addEventListener('mouseleave', () => {
                    tooltip.remove();
                    el.removeEventListener('mousemove', updatePosition);
                }, { once: true });
            });
        });
    }
}

// ==================== LOADING ANIMATION ====================
class LoadingManager {
    static show() {
        const loader = document.createElement('div');
        loader.id = 'page-loader';
        loader.innerHTML = `
            <div class="loader-spinner">
                <i class="fas fa-chart-line fa-spin"></i>
                <p>Carregando dados...</p>
            </div>
        `;
        loader.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.7);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 9999;
            color: white;
        `;
        document.body.appendChild(loader);
        
        setTimeout(() => {
            loader.style.opacity = '0';
            setTimeout(() => loader.remove(), 300);
        }, 500);
    }
}

// ==================== INITIALIZATION ====================
document.addEventListener('DOMContentLoaded', () => {
    // Show loading animation
    LoadingManager.show();
    
    // Initialize all modules
    ThemeManager.init();
    MenuManager.init();
    TableManager.init();
    PrintManager.init();
    ScrollSpy.init();
    StatsCounter.init();
    ChartManager.init();
    SmoothScroll.init();
    KeyboardShortcuts.init();
    ResizeHandler.init();
    DataEnhancer.init();
    
    // Add CSS animations for toast
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        @keyframes slideOut {
            from {
                transform: translateX(0);
                opacity: 1;
            }
            to {
                transform: translateX(100%);
                opacity: 0;
            }
        }
        
        .fa-spin {
            animation: fa-spin 2s infinite linear;
        }
        
        @keyframes fa-spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    `;
    document.head.appendChild(style);
    
    // Console info
    console.log('%c🚀 EL-PRED EDA Dashboard', 'color: #3b82f6; font-size: 16px; font-weight: bold;');
    console.log('%cAnálise Exploratória de Dados - 50 Voos Simulados', 'color: #8b5cf6; font-size: 12px;');
    console.log('%cTodas as funcionalidades estão ativas!', 'color: #10b981; font-size: 12px;');
});

// ==================== EXPORT FOR MODULE USE (Optional) ====================
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        ThemeManager,
        MenuManager,
        TableManager,
        PrintManager,
        ScrollSpy,
        StatsCounter,
        ChartManager
    };
}

// ==================== IMAGE ZOOM/MODAL LIGHTBOX ====================
class ImageZoom {
    constructor() {
        this.modal = null;
        this.modalImg = null;
        this.caption = null;
        this.createModal();
        this.bindEvents();
    }

    createModal() {
        // Criar estrutura do modal
        this.modal = document.createElement('div');
        this.modal.id = 'imageModal';
        this.modal.className = 'image-modal';
        this.modal.innerHTML = `
            <div class="modal-content">
                <button class="modal-close" id="modalCloseBtn" aria-label="Fechar">
                    <i class="fas fa-times"></i>
                </button>
                <button class="modal-zoom-in" id="modalZoomIn" aria-label="Aumentar zoom">
                    <i class="fas fa-search-plus"></i>
                </button>
                <button class="modal-zoom-out" id="modalZoomOut" aria-label="Diminuir zoom">
                    <i class="fas fa-search-minus"></i>
                </button>
                <img class="modal-image" id="modalImage" alt="Imagem ampliada">
                <div class="modal-caption" id="modalCaption"></div>
            </div>
        `;
        document.body.appendChild(this.modal);

        // Referências aos elementos
        this.modalImg = document.getElementById('modalImage');
        this.caption = document.getElementById('modalCaption');
        this.closeBtn = document.getElementById('modalCloseBtn');
        this.zoomInBtn = document.getElementById('modalZoomIn');
        this.zoomOutBtn = document.getElementById('modalZoomOut');

        // Variável de controle de zoom
        this.currentZoom = 1;
    }

    bindEvents() {
        // Encontrar todas as imagens de gráficos
        const chartImages = document.querySelectorAll('.chart-img');
        
        chartImages.forEach(img => {
            img.addEventListener('click', (e) => {
                e.stopPropagation();
                this.openModal(img);
            });
            
            // Adicionar cursor pointer para indicar que é clicável
            img.style.cursor = 'pointer';
            img.style.transition = 'transform 0.2s ease';
            
            // Efeito hover
            img.addEventListener('mouseenter', () => {
                img.style.transform = 'scale(1.02)';
            });
            
            img.addEventListener('mouseleave', () => {
                img.style.transform = 'scale(1)';
            });
        });

        // Fechar modal ao clicar no X
        this.closeBtn.addEventListener('click', () => this.closeModal());

        // Fechar modal ao clicar fora da imagem
        this.modal.addEventListener('click', (e) => {
            if (e.target === this.modal) {
                this.closeModal();
            }
        });

        // Zoom in
        this.zoomInBtn.addEventListener('click', () => this.zoomIn());

        // Zoom out
        this.zoomOutBtn.addEventListener('click', () => this.zoomOut());

        // Tecla ESC para fechar
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.modal.classList.contains('active')) {
                this.closeModal();
            }
        });

        // Suporte a touch para mobile
        this.setupTouchEvents();
    }

    openModal(img) {
        this.modalImg.src = img.src;
        this.modalImg.alt = img.alt || 'Gráfico ampliado';
        
        // Pegar legenda da imagem
        const parentCard = img.closest('.chart-card');
        if (parentCard) {
            const captionText = parentCard.querySelector('.chart-caption');
            if (captionText) {
                this.caption.textContent = captionText.textContent;
            } else {
                const headerText = parentCard.querySelector('.chart-header h4');
                if (headerText) {
                    this.caption.textContent = headerText.textContent;
                }
            }
        }
        
        // Reset zoom
        this.currentZoom = 1;
        this.updateZoom();
        
        // Mostrar modal com animação
        this.modal.classList.add('active');
        document.body.style.overflow = 'hidden'; // Prevenir scroll
        
        // Adicionar classe para animação da imagem
        setTimeout(() => {
            this.modalImg.classList.add('loaded');
        }, 50);
    }

    closeModal() {
        this.modal.classList.remove('active');
        document.body.style.overflow = '';
        this.modalImg.classList.remove('loaded');
        this.currentZoom = 1;
        this.updateZoom();
    }

    zoomIn() {
        if (this.currentZoom < 3) {
            this.currentZoom += 0.25;
            this.updateZoom();
        }
    }

    zoomOut() {
        if (this.currentZoom > 0.5) {
            this.currentZoom -= 0.25;
            this.updateZoom();
        }
    }

    updateZoom() {
        this.modalImg.style.transform = `scale(${this.currentZoom})`;
        
        // Atualizar ícones dos botões de zoom
        if (this.currentZoom >= 3) {
            this.zoomInBtn.style.opacity = '0.5';
            this.zoomInBtn.disabled = true;
        } else {
            this.zoomInBtn.style.opacity = '1';
            this.zoomInBtn.disabled = false;
        }
        
        if (this.currentZoom <= 0.5) {
            this.zoomOutBtn.style.opacity = '0.5';
            this.zoomOutBtn.disabled = true;
        } else {
            this.zoomOutBtn.style.opacity = '1';
            this.zoomOutBtn.disabled = false;
        }
    }

    setupTouchEvents() {
        let touchStartX = 0;
        let touchEndX = 0;
        
        this.modalImg.addEventListener('touchstart', (e) => {
            touchStartX = e.changedTouches[0].screenX;
        }, { passive: true });
        
        this.modalImg.addEventListener('touchend', (e) => {
            touchEndX = e.changedTouches[0].screenX;
            this.handleSwipe();
        });
        
        // Gestos de pinch para zoom (básico)
        let initialDistance = 0;
        this.modalImg.addEventListener('touchstart', (e) => {
            if (e.touches.length === 2) {
                initialDistance = this.getDistance(e.touches[0], e.touches[1]);
            }
        });
        
        this.modalImg.addEventListener('touchmove', (e) => {
            if (e.touches.length === 2 && initialDistance > 0) {
                e.preventDefault();
                const currentDistance = this.getDistance(e.touches[0], e.touches[1]);
                const difference = currentDistance - initialDistance;
                
                if (Math.abs(difference) > 10) {
                    if (difference > 0) {
                        this.zoomIn();
                    } else {
                        this.zoomOut();
                    }
                    initialDistance = currentDistance;
                }
            }
        });
    }
    
    getDistance(touch1, touch2) {
        const dx = touch1.clientX - touch2.clientX;
        const dy = touch1.clientY - touch2.clientY;
        return Math.sqrt(dx * dx + dy * dy);
    }
    
    handleSwipe() {
        // Pode adicionar swipe para fechar se desejar
        // Implementação opcional
    }
}

// Inicializar o Image Zoom quando o DOM estiver pronto
document.addEventListener('DOMContentLoaded', () => {
    new ImageZoom();
});

if (DOM.closeMenuBtn) {
    DOM.closeMenuBtn.addEventListener('click', () => this.close());
}