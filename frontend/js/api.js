/**
 * API 调用模块
 * 处理与后端的所有通信
 */

const API_BASE_URL = '/api';

/**
 * API 请求封装
 */
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        },
    };

    const mergedOptions = { ...defaultOptions, ...options };

    try {
        const response = await fetch(url, mergedOptions);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || '请求失败');
        }

        return data;
    } catch (error) {
        console.error('API请求错误:', error);
        throw error;
    }
}

/**
 * 表单数据请求封装
 */
async function apiFormRequest(endpoint, formData) {
    const url = `${API_BASE_URL}${endpoint}`;

    try {
        const response = await fetch(url, {
            method: 'POST',
            body: formData,
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || '请求失败');
        }

        return data;
    } catch (error) {
        console.error('API请求错误:', error);
        throw error;
    }
}

/**
 * 获取目录列表
 */
async function getDirectoryList(dirPath = null) {
    try {
        const formData = new FormData();
        if (dirPath) {
            formData.append('dir_path', dirPath);
        }

        return await apiFormRequest('/directory/list', formData);
    } catch (error) {
        console.error('获取目录列表失败:', error);
        throw error;
    }
}

/**
 * 导航到上一级目录
 */
async function navigateUp() {
    try {
        return await apiRequest('/directory/up', {
            method: 'POST',
        });
    } catch (error) {
        console.error('导航失败:', error);
        throw error;
    }
}

/**
 * 获取文件信息
 */
async function getFileInfo(filePath) {
    try {
        const url = `/file/info?file_path=${encodeURIComponent(filePath)}`;
        return await apiRequest(url);
    } catch (error) {
        console.error('获取文件信息失败:', error);
        throw error;
    }
}

/**
 * 获取图像预览
 */
function getImagePreview(filePath) {
    const url = `/api/preview?file_path=${encodeURIComponent(filePath)}&t=${Date.now()}`;
    return url;
}

/**
 * 加密单个文件
 */
async function encryptSingleFile(filePath, password) {
    try {
        const formData = new FormData();
        formData.append('file_path', filePath);
        formData.append('password', password);

        return await apiFormRequest('/encrypt', formData);
    } catch (error) {
        console.error('加密失败:', error);
        throw error;
    }
}

/**
 * 解密单个文件
 */
async function decryptSingleFile(filePath, password) {
    try {
        const formData = new FormData();
        formData.append('file_path', filePath);
        formData.append('password', password);

        return await apiFormRequest('/decrypt', formData);
    } catch (error) {
        console.error('解密失败:', error);
        throw error;
    }
}

/**
 * 批量加密文件
 */
async function batchEncryptFiles(filePaths, password) {
    try {
        const formData = new FormData();
        filePaths.forEach(path => {
            formData.append('file_paths', path);
        });
        formData.append('password', password);

        return await apiFormRequest('/batch/encrypt', formData);
    } catch (error) {
        console.error('批量加密失败:', error);
        throw error;
    }
}

/**
 * 批量解密文件
 */
async function batchDecryptFiles(filePaths, password) {
    try {
        const formData = new FormData();
        filePaths.forEach(path => {
            formData.append('file_paths', path);
        });
        formData.append('password', password);

        return await apiFormRequest('/batch/decrypt', formData);
    } catch (error) {
        console.error('批量解密失败:', error);
        throw error;
    }
}

/**
 * 删除文件
 */
async function deleteFile(filePath, confirm = false) {
    try {
        const formData = new FormData();
        formData.append('file_path', filePath);
        formData.append('confirm', confirm);

        return await apiFormRequest('/file/delete', formData);
    } catch (error) {
        console.error('删除文件失败:', error);
        throw error;
    }
}

/**
 * 复制文件
 */
async function copyFile(sourcePath, targetPath) {
    try {
        const formData = new FormData();
        formData.append('source_path', sourcePath);
        formData.append('target_path', targetPath);

        return await apiFormRequest('/file/copy', formData);
    } catch (error) {
        console.error('复制文件失败:', error);
        throw error;
    }
}

/**
 * 移动文件
 */
async function moveFile(sourcePath, targetPath) {
    try {
        const formData = new FormData();
        formData.append('source_path', sourcePath);
        formData.append('target_path', targetPath);

        return await apiFormRequest('/file/move', formData);
    } catch (error) {
        console.error('移动文件失败:', error);
        throw error;
    }
}

/**
 * 健康检查
 */
async function healthCheck() {
    try {
        return await apiRequest('/health');
    } catch (error) {
        console.error('健康检查失败:', error);
        throw error;
    }
}

// 导出函数供其他模块使用
window.API = {
    getDirectoryList,
    navigateUp,
    getFileInfo,
    getImagePreview,
    encryptSingleFile,
    decryptSingleFile,
    batchEncryptFiles,
    batchDecryptFiles,
    deleteFile,
    copyFile,
    moveFile,
    healthCheck,
};

// 调试日志
console.log('API模块已加载', window.API);
console.log('deleteFile函数类型:', typeof window.API.deleteFile);