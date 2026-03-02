"""
图像加密/解密模块
基于像素置换算法实现图像加密
"""

import random
import numpy as np
from PIL import Image
import re


class ImageCrypto:
    """图像加密/解密类"""

    # 元数据键名
    ORIGINAL_SIZE_KEY = "OriginalSize"

    def __init__(self, password: str = None):
        """
        初始化加密器

        Args:
            password: 四位数字密码，若为None则使用默认密码
        """
        self.password = self._validate_password(password)

    def _validate_password(self, password: str) -> int:
        """
        验证并转换密码

        Args:
            password: 密码字符串

        Returns:
            整数形式的密码
        """
        if password is None or password == "":
            return 0

        # 提取四位数字
        match = re.search(r'\d{4}', password)
        if match:
            return int(match.group(0))
        else:
            # 如果无法提取四位数字，使用字符串的哈希值作为种子
            return hash(password) % 10000

    def _generate_permutation(self, n: int) -> list:
        """
        生成置换表

        Args:
            n: 像素总数

        Returns:
            置换表列表
        """
        # 使用密码作为随机种子
        random.seed(self.password)

        # 创建索引数组
        perm = list(range(n))

        # Fisher-Yates 洗牌算法
        for i in range(n - 1, 0, -1):
            j = random.randint(0, i)
            perm[i], perm[j] = perm[j], perm[i]

        return perm

    def _inverse_permutation(self, perm: list) -> list:
        """
        计算置换表的逆映射

        Args:
            perm: 原始置换表

        Returns:
            逆置换表
        """
        n = len(perm)
        inv_perm = [0] * n
        for i, p in enumerate(perm):
            inv_perm[p] = i
        return inv_perm

    def _embed_metadata(self, image: Image.Image, width: int, height: int) -> Image.Image:
        """
        在图像中嵌入原始尺寸元数据

        Args:
            image: 图像对象
            width: 原始宽度
            height: 原始高度

        Returns:
            嵌入元数据后的图像
        """
        from io import BytesIO

        # 对于PNG格式，使用tEXt块存储元数据
        if image.format == 'PNG':
            info = image.info.copy()
            info[self.ORIGINAL_SIZE_KEY] = f"{width}x{height}"

            # 保存到内存
            buffer = BytesIO()
            image.save(buffer, format='PNG', pnginfo=Image.PngInfo())
            buffer.seek(0)

            # 重新加载并添加元数据
            pnginfo = Image.PngInfo()
            pnginfo.add_text(self.ORIGINAL_SIZE_KEY, f"{width}x{height}")
            image = Image.open(BytesIO(buffer.getvalue()))

        return image

    def _extract_metadata(self, image: Image.Image) -> tuple:
        """
        从图像中提取原始尺寸元数据

        Args:
            image: 图像对象

        Returns:
            (宽度, 高度) 元组，如果未找到则返回 None
        """
        # 尝试从PNG的tEXt块中读取
        if hasattr(image, 'text') and self.ORIGINAL_SIZE_KEY in image.text:
            size_str = image.text[self.ORIGINAL_SIZE_KEY]
            try:
                w, h = map(int, size_str.split('x'))
                return (w, h)
            except (ValueError, AttributeError):
                pass

        return None

    def encrypt(self, image_path: str, output_path: str) -> tuple:
        """
        加密图像

        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径

        Returns:
            (成功状态, 消息)
        """
        try:
            # 打开图像
            image = Image.open(image_path)
            width, height = image.size
            n_pixels = width * height

            # 转换为RGB模式（处理RGBA等格式）
            if image.mode != 'RGB':
                image = image.convert('RGB')

            # 将图像展平为一维数组
            pixel_array = np.array(image).reshape(-1, 3)

            # 生成置换表
            perm = self._generate_permutation(n_pixels)

            # 执行置换
            encrypted_array = pixel_array[perm]

            # 重组图像
            encrypted_image = Image.fromarray(encrypted_array.reshape(height, width, 3), 'RGB')

            # 嵌入原始尺寸元数据
            encrypted_image = self._embed_metadata(encrypted_image, width, height)

            # 保存加密图像
            encrypted_image.save(output_path)

            return (True, f"加密成功: {output_path}")

        except Exception as e:
            return (False, f"加密失败: {str(e)}")

    def decrypt(self, image_path: str, output_path: str) -> tuple:
        """
        解密图像

        Args:
            image_path: 加密图像路径
            output_path: 输出图像路径

        Returns:
            (成功状态, 消息)
        """
        try:
            # 打开加密图像
            image = Image.open(image_path)
            current_width, current_height = image.size

            # 尝试提取原始尺寸
            original_size = self._extract_metadata(image)

            if original_size is None:
                # 如果元数据丢失，尝试从文件名中解析
                import os
                filename = os.path.basename(image_path)
                match = re.search(r'(\d+)x(\d+)', filename)
                if match:
                    original_size = (int(match.group(1)), int(match.group(2)))
                else:
                    # 无法获取原始尺寸，使用当前尺寸
                    original_size = (current_width, current_height)

            original_width, original_height = original_size
            n_pixels = original_width * original_height

            # 尺寸校正（如果需要）
            if (current_width != original_width) or (current_height != original_height):
                image = image.resize((original_width, original_height), Image.BILINEAR)

            # 转换为RGB模式
            if image.mode != 'RGB':
                image = image.convert('RGB')

            # 将图像展平为一维数组
            pixel_array = np.array(image).reshape(-1, 3)

            # 生成置换表
            perm = self._generate_permutation(n_pixels)

            # 计算逆置换
            inv_perm = self._inverse_permutation(perm)

            # 执行逆置换
            decrypted_array = pixel_array[inv_perm]

            # 重组图像
            decrypted_image = Image.fromarray(decrypted_array.reshape(original_height, original_width, 3), 'RGB')

            # 保存解密图像
            decrypted_image.save(output_path)

            return (True, f"解密成功: {output_path}")

        except Exception as e:
            return (False, f"解密失败: {str(e)}")


# 便捷函数
def encrypt_image(image_path: str, output_path: str, password: str = None) -> tuple:
    """
    加密图像的便捷函数

    Args:
        image_path: 输入图像路径
        output_path: 输出图像路径
        password: 四位数字密码

    Returns:
        (成功状态, 消息)
    """
    crypto = ImageCrypto(password)
    return crypto.encrypt(image_path, output_path)


def decrypt_image(image_path: str, output_path: str, password: str = None) -> tuple:
    """
    解密图像的便捷函数

    Args:
        image_path: 加密图像路径
        output_path: 输出图像路径
        password: 四位数字密码

    Returns:
        (成功状态, 消息)
    """
    crypto = ImageCrypto(password)
    return crypto.decrypt(image_path, output_path)