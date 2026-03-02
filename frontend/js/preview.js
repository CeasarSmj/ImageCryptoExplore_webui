/**
 * 预览功能模块
 * 处理图像预览和预览模式切换
 */

// 显示预览
async function showPreview(filePath) {
    window.app.currentPreviewFile = filePath;

    const previewContainer = document.getElementById('previewContainer');
    const previewFileInfo = document.getElementById('previewFileInfo');

    // 清空预览容器
    previewContainer.innerHTML = '';

    // 创建包装器
    const wrapper = document.createElement('div');
    wrapper.className = 'preview-image-wrapper';
    wrapper.style.width = '100%';
    wrapper.style.height = '100%';
    wrapper.style.display = 'flex';
    wrapper.style.alignItems = 'center';
    wrapper.style.justifyContent = 'center';
    wrapper.style.overflow = 'hidden';
    wrapper.style.position = 'relative';

    // 创建图像元素
    const img = document.createElement('img');
    img.className = 'preview-image';
    img.alt = '预览图像';
    img.style.cursor = 'grab';
    img.style.maxWidth = '100%';
    img.style.maxHeight = '100%';
    img.style.objectFit = 'contain';
    img.style.transition = 'transform 0.1s ease-out';
    img.draggable = false;  // 禁用浏览器默认拖动

    // 根据预览模式选择图像
    let previewUrl;
    if (window.app.previewMode === 'processed' && window.app.processedPreviewPath) {
        previewUrl = API.getImagePreview(window.app.processedPreviewPath);
    } else {
        previewUrl = API.getImagePreview(filePath);
    }

    img.src = previewUrl;

    // 阻止所有拖动相关事件的默认行为
    img.addEventListener('dragstart', (e) => e.preventDefault());
    img.addEventListener('drag', (e) => e.preventDefault());
    img.addEventListener('dragend', (e) => e.preventDefault());
    img.addEventListener('dragover', (e) => e.preventDefault());
    img.addEventListener('drop', (e) => e.preventDefault());

    // 先将图像添加到 DOM，这样 previewController 可以找到它
    wrapper.appendChild(img);
    previewContainer.appendChild(wrapper);
    previewFileInfo.style.display = 'inline';

    // 等待图像加载
    await new Promise((resolve) => {
        img.onload = function() {
            updatePreviewInfo(filePath, this.naturalWidth, this.naturalHeight);
            resolve();
        };
        img.onerror = function() {
            console.error('图像加载失败');
            resolve();
        };
    });

    // 将图像设置为预览控制器的当前图像
    if (window.previewController) {
        window.previewController.setImage(img);
        // 更新缩放级别显示
        window.previewController.updateZoomLevelDisplay();
    }
}

// 清除预览
function clearPreview() {
    window.app.currentPreviewFile = null;
    window.app.processedPreviewPath = null;

    const previewContainer = document.getElementById('previewContainer');
    const previewFileInfo = document.getElementById('previewFileInfo');

    previewContainer.innerHTML = `
        <div class="preview-placeholder">
            <span class="placeholder-icon">🖼️</span>
            <span class="placeholder-text">选择图像文件进行预览</span>
        </div>
    `;
    previewFileInfo.style.display = 'none';

    // 重置预览控制器
    if (window.previewController) {
        window.previewController.reset();
        window.previewController.updateZoomLevelDisplay();
    }
}

// 更新预览信息
async function updatePreviewInfo(filePath, width, height) {
    const fileNameEl = document.getElementById('previewFileName');
    const dimensionsEl = document.getElementById('previewDimensions');
    const fileSizeEl = document.getElementById('previewFileSize');

    try {
        const result = await API.getFileInfo(filePath);
        if (result.success && result.file_info) {
            const info = result.file_info;
            fileNameEl.textContent = info.name;
            dimensionsEl.textContent = `${width}x${height}`;
            fileSizeEl.textContent = formatFileSize(info.size);
        }
    } catch (error) {
        console.error('获取文件信息失败:', error);
    }
}

// 设置预览模式
function setPreviewMode(mode) {
    window.app.previewMode = mode;

    // 更新按钮状态
    const btnOriginal = document.getElementById('btnPreviewOriginal');
    const btnProcessed = document.getElementById('btnPreviewProcessed');

    if (mode === 'original') {
        btnOriginal.classList.add('active');
        btnProcessed.classList.remove('active');
    } else {
        btnOriginal.classList.remove('active');
        btnProcessed.classList.add('active');
    }

    // 重新加载预览
    if (window.app.currentPreviewFile) {
        showPreview(window.app.currentPreviewFile);
    }
}

// 格式化文件大小
function formatFileSize(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}