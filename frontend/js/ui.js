/**
 * UI 交互模块
 * 处理文件列表、选择、操作等
 */

// 格式化文件大小
function formatFileSize(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// 加载目录
async function loadDirectory(dirPath = null) {
    try {
        const result = await API.getDirectoryList(dirPath);
        if (result.success) {
            window.app.currentPath = result.current_dir;
            renderFileList(result.items);
            updatePathDisplay();
            updateStatus(`已加载 ${result.items.length} 项`);
        }
    } catch (error) {
        showResult('错误', `<p>加载目录失败: ${error.message}</p>`);
    }
}

// 渲染文件列表
function renderFileList(items) {
    const fileList = document.getElementById('fileList');
    fileList.innerHTML = '';

    // 更新项目计数
    const countEl = document.querySelector('.item-count');
    if (countEl) {
        countEl.textContent = `${items.length} 项`;
    }

    items.forEach(item => {
        const fileItem = document.createElement('div');
        fileItem.className = `file-item ${item.type}`;
        fileItem.dataset.path = item.path;
        fileItem.dataset.type = item.type;

        // 创建图标
        const iconDiv = document.createElement('div');
        iconDiv.className = 'file-icon';

        if (item.type === 'directory') {
            iconDiv.innerHTML = '📁';
        } else {
            // 图像文件，创建缩略图
            const thumbnailUrl = API.getImagePreview(item.path);
            const img = document.createElement('img');
            img.src = thumbnailUrl;
            img.alt = item.name;
            img.loading = 'lazy';
            img.draggable = false;  // 禁用浏览器默认拖动行为

            // 阻止所有拖动相关事件的默认行为
            img.addEventListener('dragstart', (e) => e.preventDefault());
            img.addEventListener('drag', (e) => e.preventDefault());
            img.addEventListener('dragend', (e) => e.preventDefault());
            img.addEventListener('dragover', (e) => e.preventDefault());
            img.addEventListener('drop', (e) => e.preventDefault());

            iconDiv.appendChild(img);
        }

        // 创建文件名
        const nameDiv = document.createElement('div');
        nameDiv.className = 'file-name';
        nameDiv.textContent = item.name;
        nameDiv.title = item.name;

        // 创建文件信息
        const infoDiv = document.createElement('div');
        infoDiv.className = 'file-info';

        if (item.type === 'directory') {
            infoDiv.textContent = '文件夹';
        } else {
            const sizeText = formatFileSize(item.size);
            infoDiv.textContent = item.dimensions ? `${item.dimensions} · ${sizeText}` : sizeText;
        }

        // 组装元素
        fileItem.appendChild(iconDiv);
        fileItem.appendChild(nameDiv);
        fileItem.appendChild(infoDiv);

        // 绑定点击事件
        fileItem.addEventListener('click', handleItemClick);
        fileItem.addEventListener('dblclick', handleItemDoubleClick);

        fileList.appendChild(fileItem);
    });

    // 清除选择
    window.app.selectedFiles = [];
    updateSelectionInfo();
}

// 处理文件项点击
function handleItemClick(event) {
    const fileItem = event.currentTarget;
    const filePath = fileItem.dataset.path;
    const fileType = fileItem.dataset.type;

    // Ctrl/Cmd + 点击进行多选
    if (event.ctrlKey || event.metaKey) {
        if (fileItem.classList.contains('selected')) {
            fileItem.classList.remove('selected');
            window.app.selectedFiles = window.app.selectedFiles.filter(p => p !== filePath);
        } else {
            fileItem.classList.add('selected');
            window.app.selectedFiles.push(filePath);
        }
    } else {
        // 普通点击，单选
        document.querySelectorAll('.file-item.selected').forEach(el => {
            el.classList.remove('selected');
        });
        fileItem.classList.add('selected');
        window.app.selectedFiles = [filePath];
    }

    updateSelectionInfo();

    // 如果是图像文件，显示预览
    if (fileType === 'file') {
        showPreview(filePath);
    } else {
        clearPreview();
    }
}

// 处理文件项双击
function handleItemDoubleClick(event) {
    const fileItem = event.currentTarget;
    const filePath = fileItem.dataset.path;
    const fileType = fileItem.dataset.type;

    if (fileType === 'directory') {
        // 导航到目录
        loadDirectory(filePath);
    }
}

// 更新路径显示
function updatePathDisplay() {
    const pathInput = document.getElementById('currentPath');
    if (pathInput) {
        pathInput.value = window.app.currentPath;
    }
}

// 更新选择信息
function updateSelectionInfo() {
    const selectionInfo = document.getElementById('selectionInfo');
    const btnEncrypt = document.getElementById('btnEncrypt');
    const btnDecrypt = document.getElementById('btnDecrypt');

    if (window.app.selectedFiles.length === 0) {
        selectionInfo.textContent = '未选择文件';
        btnEncrypt.disabled = true;
        btnDecrypt.disabled = true;
    } else if (window.app.selectedFiles.length === 1) {
        const filePath = window.app.selectedFiles[0];
        API.getFileInfo(filePath).then(result => {
            if (result.success && result.file_info) {
                const info = result.file_info;
                if (info.dimensions) {
                    selectionInfo.textContent = `已选择: ${info.name} (${info.dimensions}, ${formatFileSize(info.size)})`;
                } else {
                    selectionInfo.textContent = `已选择: ${info.name} (${formatFileSize(info.size)})`;
                }
            }
        });
        btnEncrypt.disabled = false;
        btnDecrypt.disabled = false;
    } else {
        // 多选，计算总大小
        let totalSize = 0;
        window.app.selectedFiles.forEach(path => {
            API.getFileInfo(path).then(result => {
                if (result.success && result.file_info) {
                    totalSize += result.file_info.size;
                }
            });
        });
        selectionInfo.textContent = `已选择 ${window.app.selectedFiles.length} 个文件`;
        btnEncrypt.disabled = false;
        btnDecrypt.disabled = false;
    }

    // 更新操作按钮状态
    updateOperationButtons();
}

// 更新操作按钮状态
function updateOperationButtons() {
    const hasSelection = window.app.selectedFiles.length > 0;
    const btnCopy = document.getElementById('btnCopy');
    const btnCut = document.getElementById('btnCut');
    const btnDelete = document.getElementById('btnDelete');

    if (btnCopy) btnCopy.disabled = !hasSelection;
    if (btnCut) btnCut.disabled = !hasSelection;
    if (btnDelete) btnDelete.disabled = !hasSelection;
}

// 更新状态栏
function updateStatus(text) {
    const statusText = document.getElementById('statusText');
    if (statusText) {
        statusText.textContent = text;
    }
}

// 导航到上一级
async function navigateUp() {
    try {
        const result = await API.navigateUp();
        if (result.success) {
            window.app.currentPath = result.current_dir;
            renderFileList(result.items);
            updatePathDisplay();
            updateStatus(`已导航到: ${result.current_dir}`);
        }
    } catch (error) {
        showResult('错误', `<p>导航失败: ${error.message}</p>`);
    }
}

// 加密单个文件
async function encryptSingleFile(filePath, password) {
    showLoading('正在加密...');

    try {
        const result = await API.encryptSingleFile(filePath, password);

        if (result.success) {
            hideLoading();

            // 生成结果HTML
            let html = `
                <p><strong>加密成功！</strong></p>
                <p>原始文件: ${filePath}</p>
                <p>加密文件: ${result.output_path}</p>
            `;

            // 刷新目录以显示加密文件
            await loadDirectory(window.app.currentPath);

            // 如果当前有预览，生成处理后的预览
            if (window.app.currentPreviewFile === filePath) {
                window.app.processedPreviewPath = result.output_path;
                if (window.app.previewMode === 'processed') {
                    showPreview(result.output_path);
                }
            }

            showResult('加密成功', html);
        } else {
            hideLoading();
            showResult('加密失败', `<p>${result.message}</p>`);
        }
    } catch (error) {
        hideLoading();
        showResult('加密失败', `<p>${error.message}</p>`);
    }
}

// 加密多个文件
async function encryptMultipleFiles(filePaths, password) {
    showLoading(`正在加密 ${filePaths.length} 个文件...`);

    try {
        const result = await API.batchEncryptFiles(filePaths, password);
        hideLoading();

        let html = `
            <p><strong>批量加密完成</strong></p>
            <p>总数: ${result.total}</p>
            <p>成功: ${result.success_count}</p>
            <p>失败: ${result.fail_count}</p>
            <hr>
            <h4>详细结果:</h4>
            <ul style="max-height: 200px; overflow-y: auto;">
        `;

        result.results.forEach(item => {
            const statusClass = item.success ? 'color: var(--success-color);' : 'color: var(--danger-color);';
            const statusText = item.success ? '✓' : '✗';
            html += `<li style="${statusClass}">${statusText} ${item.file_path}: ${item.message}</li>`;
        });

        html += '</ul>';

        // 刷新目录
        await loadDirectory(window.app.currentPath);

        showResult('批量加密结果', html);
    } catch (error) {
        hideLoading();
        showResult('批量加密失败', `<p>${error.message}</p>`);
    }
}

// 解密单个文件
async function decryptSingleFile(filePath, password) {
    showLoading('正在解密...');

    try {
        const result = await API.decryptSingleFile(filePath, password);

        if (result.success) {
            hideLoading();

            // 生成结果HTML
            let html = `
                <p><strong>解密成功！</strong></p>
                <p>加密文件: ${filePath}</p>
                <p>解密文件: ${result.output_path}</p>
            `;

            // 刷新目录以显示解密文件
            await loadDirectory(window.app.currentPath);

            // 如果当前有预览，生成处理后的预览
            if (window.app.currentPreviewFile === filePath) {
                window.app.processedPreviewPath = result.output_path;
                if (window.app.previewMode === 'processed') {
                    showPreview(result.output_path);
                }
            }

            showResult('解密成功', html);
        } else {
            hideLoading();
            showResult('解密失败', `<p>${result.message}</p>`);
        }
    } catch (error) {
        hideLoading();
        showResult('解密失败', `<p>${error.message}</p>`);
    }
}

// 解密多个文件
async function decryptMultipleFiles(filePaths, password) {
    showLoading(`正在解密 ${filePaths.length} 个文件...`);

    try {
        const result = await API.batchDecryptFiles(filePaths, password);
        hideLoading();

        let html = `
            <p><strong>批量解密完成</strong></p>
            <p>总数: ${result.total}</p>
            <p>成功: ${result.success_count}</p>
            <p>失败: ${result.fail_count}</p>
            <hr>
            <h4>详细结果:</h4>
            <ul style="max-height: 200px; overflow-y: auto;">
        `;

        result.results.forEach(item => {
            const statusClass = item.success ? 'color: var(--success-color);' : 'color: var(--danger-color);';
            const statusText = item.success ? '✓' : '✗';
            html += `<li style="${statusClass}">${statusText} ${item.file_path}: ${item.message}</li>`;
        });

        html += '</ul>';

        // 刷新目录
        await loadDirectory(window.app.currentPath);

        showResult('批量解密结果', html);
    } catch (error) {
        hideLoading();
        showResult('批量解密失败', `<p>${error.message}</p>`);
    }
}

// 初始化分割线拖动
function initResizer() {
    const resizer = document.getElementById('resizer');
    const fileBrowser = document.querySelector('.file-browser');
    const previewPanel = document.querySelector('.preview-panel');
    const mainContent = document.querySelector('.main-content');

    let isResizing = false;
    let startX, startWidth;

    resizer.addEventListener('mousedown', (e) => {
        isResizing = true;
        startX = e.clientX;
        startWidth = fileBrowser.offsetWidth;
        resizer.classList.add('resizing');
        document.body.style.cursor = 'col-resize';
        document.body.style.userSelect = 'none';
    });

    document.addEventListener('mousemove', (e) => {
        if (!isResizing) return;

        const diff = e.clientX - startX;
        const newWidth = startWidth + diff;

        // 限制最小和最大宽度
        const minWidth = 300;
        const maxWidth = mainContent.offsetWidth - 300;

        if (newWidth >= minWidth && newWidth <= maxWidth) {
            fileBrowser.style.flex = `0 0 ${newWidth}px`;
            previewPanel.style.flex = '1 1 auto';
        }
    });

    document.addEventListener('mouseup', () => {
        if (isResizing) {
            isResizing = false;
            resizer.classList.remove('resizing');
            document.body.style.cursor = '';
            document.body.style.userSelect = '';
        }
    });
}