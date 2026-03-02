/**
 * 预览控制模块
 * 处理图像预览的缩放和拖动功能
 */

class PreviewController {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.scale = 1;
        this.minScale = 0.1;
        this.maxScale = 10;
        this.isDragging = false;
        this.startX = 0;
        this.startY = 0;
        this.translateX = 0;
        this.translateY = 0;
        this.currentImage = null;

        this.init();
    }

    init() {
        // 添加滚轮缩放事件（使用 passive: false 以允许 preventDefault）
        this.container.addEventListener('wheel', this.handleWheel.bind(this), { passive: false });

        // 添加鼠标拖动事件
        this.container.addEventListener('mousedown', this.handleMouseDown.bind(this));
        document.addEventListener('mousemove', this.handleMouseMove.bind(this));
        document.addEventListener('mouseup', this.handleMouseUp.bind(this));

        // 添加双击重置事件
        this.container.addEventListener('dblclick', this.reset.bind(this));

        // 防止右键菜单干扰
        this.container.addEventListener('contextmenu', (e) => e.preventDefault());
    }

    handleWheel(event) {
        // 阻止页面滚动
        event.preventDefault();
        event.stopPropagation();

        // 计算缩放因子
        const delta = event.deltaY > 0 ? 0.9 : 1.1;
        const newScale = this.scale * delta;

        // 限制缩放范围
        if (newScale >= this.minScale && newScale <= this.maxScale) {
            this.scale = newScale;
            this.updateTransform();
        }
    }

    handleMouseDown(event) {
        // 只响应左键
        if (event.button !== 0) return;

        this.isDragging = true;
        this.startX = event.clientX - this.translateX;
        this.startY = event.clientY - this.translateY;

        this.container.style.cursor = 'grabbing';
    }

    handleMouseMove(event) {
        if (!this.isDragging) return;

        event.preventDefault();

        this.translateX = event.clientX - this.startX;
        this.translateY = event.clientY - this.startY;

        this.updateTransform();
    }

    handleMouseUp(event) {
        if (this.isDragging) {
            this.isDragging = false;
            this.container.style.cursor = 'grab';
        }
    }

    updateTransform() {
        if (!this.currentImage) return;

        this.currentImage.style.transform = `translate(${this.translateX}px, ${this.translateY}px) scale(${this.scale})`;

        // 更新缩放级别显示
        this.updateZoomLevelDisplay();
    }

    setImage(imgElement) {
        this.currentImage = imgElement;
        this.reset();
    }

    reset() {
        this.scale = 1;
        this.translateX = 0;
        this.translateY = 0;
        this.updateTransform();
    }

    zoomIn() {
        const newScale = this.scale * 1.2;
        if (newScale <= this.maxScale) {
            this.scale = newScale;
            this.updateTransform();
        }
    }

    zoomOut() {
        const newScale = this.scale / 1.2;
        if (newScale >= this.minScale) {
            this.scale = newScale;
            this.updateTransform();
        }
    }

    getScale() {
        return this.scale;
    }

    updateZoomLevelDisplay() {
        const zoomLevelEl = document.getElementById('zoomLevel');
        if (zoomLevelEl) {
            zoomLevelEl.textContent = Math.round(this.scale * 100) + '%';
        }
    }
}

// 创建全局预览控制器实例
window.previewController = null;

// 初始化预览控制器
function initPreviewController() {
    window.previewController = new PreviewController('previewContainer');
}

// 导出初始化函数
window.initPreviewController = initPreviewController;