"""
文件处理模块
处理文件操作、目录浏览等
"""

import os
import shutil
from pathlib import Path
from typing import List, Dict, Optional
from PIL import Image


class FileHandler:
    """文件处理类"""

    # 支持的图像格式
    SUPPORTED_FORMATS = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp'}

    def __init__(self, base_dir: str = None):
        """
        初始化文件处理器

        Args:
            base_dir: 基础目录，默认为当前目录
        """
        self.base_dir = Path(base_dir) if base_dir else Path.cwd()
        self.current_dir = self.base_dir

    def get_directory_listing(self, dir_path: str = None) -> List[Dict]:
        """
        获取目录内容列表

        Args:
            dir_path: 目录路径，若为None则使用当前目录

        Returns:
            目录内容列表，包含文件夹和图像文件
        """
        if dir_path:
            self.current_dir = Path(dir_path)

        # 确保目录存在
        if not self.current_dir.exists():
            self.current_dir = self.base_dir

        items = []

        # 添加父目录（如果不是根目录）
        if self.current_dir != self.current_dir.parent:
            items.append({
                'name': '..',
                'path': str(self.current_dir.parent),
                'type': 'directory',
                'size': 0
            })

        # 遍历目录
        for item in sorted(self.current_dir.iterdir()):
            try:
                if item.is_dir():
                    items.append({
                        'name': item.name,
                        'path': str(item),
                        'type': 'directory',
                        'size': 0
                    })
                elif item.is_file() and item.suffix.lower() in self.SUPPORTED_FORMATS:
                    # 获取图像信息
                    try:
                        with Image.open(item) as img:
                            width, height = img.size
                            size_str = f"{width}x{height}"
                    except:
                        size_str = "N/A"

                    items.append({
                        'name': item.name,
                        'path': str(item),
                        'type': 'file',
                        'size': item.stat().st_size,
                        'dimensions': size_str
                    })
            except PermissionError:
                # 跳过无权限访问的目录
                continue

        return items

    def navigate_up(self) -> str:
        """
        导航到上一级目录

        Returns:
            当前目录路径
        """
        if self.current_dir != self.current_dir.parent:
            self.current_dir = self.current_dir.parent
        return str(self.current_dir)

    def navigate_to(self, dir_path: str) -> str:
        """
        导航到指定目录

        Args:
            dir_path: 目标目录路径

        Returns:
            当前目录路径
        """
        target = Path(dir_path)
        if target.exists() and target.is_dir():
            self.current_dir = target
        return str(self.current_dir)

    def get_current_dir(self) -> str:
        """
        获取当前目录路径

        Returns:
            当前目录路径
        """
        return str(self.current_dir)

    def get_file_info(self, file_path: str) -> Dict:
        """
        获取文件详细信息

        Args:
            file_path: 文件路径

        Returns:
            文件信息字典
        """
        path = Path(file_path)
        if not path.exists():
            return None

        info = {
            'name': path.name,
            'path': str(path),
            'size': path.stat().st_size,
            'type': 'file' if path.is_file() else 'directory'
        }

        # 如果是图像文件，添加图像信息
        if path.is_file() and path.suffix.lower() in self.SUPPORTED_FORMATS:
            try:
                with Image.open(path) as img:
                    info['width'] = img.width
                    info['height'] = img.height
                    info['dimensions'] = f"{img.width}x{img.height}"
                    info['format'] = img.format
            except Exception as e:
                info['error'] = str(e)

        return info

    def calculate_total_size(self, file_paths: List[str]) -> int:
        """
        计算多个文件的总大小

        Args:
            file_paths: 文件路径列表

        Returns:
            总大小（字节）
        """
        total = 0
        for file_path in file_paths:
            path = Path(file_path)
            if path.exists() and path.is_file():
                total += path.stat().st_size
        return total

    def format_size(self, size_bytes: int) -> str:
        """
        格式化文件大小

        Args:
            size_bytes: 字节数

        Returns:
            格式化后的字符串
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"

    def ensure_output_directory(self, output_path: str) -> str:
        """
        确保输出目录存在

        Args:
            output_path: 输出路径

        Returns:
            标准化后的输出路径
        """
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        return str(path)

    def get_encrypted_output_path(self, input_path: str, base_dir: str = None) -> str:
        """
        生成加密文件的输出路径

        Args:
            input_path: 输入文件路径
            base_dir: 基础目录（忽略，与原图同目录）

        Returns:
            加密文件输出路径（与原图同目录）
        """
        input_path = Path(input_path)
        output_dir = input_path.parent

        # 生成输出文件名
        stem = input_path.stem
        suffix = input_path.suffix
        output_name = f"{stem}_enc{suffix}"

        return str(output_dir / output_name)

    def get_decrypted_output_path(self, input_path: str, base_dir: str = None) -> str:
        """
        生成解密文件的输出路径

        Args:
            input_path: 输入文件路径
            base_dir: 基础目录（忽略，与原图同目录）

        Returns:
            解密文件输出路径（与原图同目录）
        """
        input_path = Path(input_path)
        output_dir = input_path.parent

        # 生成输出文件名
        stem = input_path.stem
        # 移除可能的 _enc 或 _encrypted 后缀
        if stem.endswith('_enc'):
            stem = stem[:-4]
        elif stem.endswith('_encrypted'):
            stem = stem[:-9]
        suffix = input_path.suffix
        output_name = f"{stem}_dec{suffix}"

        return str(output_dir / output_name)

    def copy_file(self, src: str, dst: str) -> bool:
        """
        复制文件

        Args:
            src: 源文件路径
            dst: 目标文件路径

        Returns:
            是否成功
        """
        try:
            shutil.copy2(src, dst)
            return True
        except Exception as e:
            print(f"复制文件失败: {e}")
            return False

    def file_exists(self, file_path: str) -> bool:
        """
        检查文件是否存在

        Args:
            file_path: 文件路径

        Returns:
            是否存在
        """
        return Path(file_path).exists()