# 图像加密工具 v2.0

一个基于像素置换算法的图像加密/解密工具，使用 Python 后端 + Web 前端架构，可打包为 Windows 桌面应用。

## 快速使用（非开发者）

### 下载和运行

1. 从 [Releases](https://github.com/CeasarSmj/ImageCryptoExplore_webui/releases) 页面下载最新的 `ImageCrypto.exe`

2. 双击运行 `ImageCrypto.exe`

3. 应用会自动打开浏览器界面

### 使用方法

1. 在文件浏览区选择要加密/解密的图像文件（支持多选）

2. 输入四位数字密码

3. 点击"加密选中"或"解密选中"按钮执行操作

4. 加密后的文件保存在原图同一目录，文件名添加 `_enc` 后缀；解密后的文件添加 `_dec` 后缀

### 功能特点

- 基于像素置换的可逆加密算法
- 支持四位数字密码保护
- 批量加密/解密
- 图像预览功能
- 实时文件浏览

---

## 开发者文档

## 功能特点

- 基于像素置换的可逆加密算法
- 支持四位数字密码保护
- 批量加密/解密
- 图像预览功能
- 实时文件浏览
- 可打包为独立 EXE 文件

## 技术栈

- 后端: Python + FastAPI + Pillow + NumPy
- 前端: HTML + CSS + JavaScript
- 打包: PyInstaller

## 项目结构

```
image_process/
├── backend/                 # Python 后端
│   ├── main.py             # FastAPI 主应用
│   ├── crypto.py           # 加密/解密算法
│   └── file_handler.py     # 文件处理
├── frontend/               # Web 前端
│   ├── index.html          # 主页面
│   ├── css/
│   │   ├── main.css        # 主样式
│   │   └── desktop.css     # 桌面端样式
│   └── js/
│       ├── api.js          # API 调用
│       ├── ui.js           # UI 交互
│       └── preview.js      # 预览功能
├── build/                  # 构建脚本
│   ├── build.py            # PyInstaller 打包
│   └── start.py            # 启动脚本
├── resources/              # 资源文件
│   └── logo.png
├── document/               # 文档
│   ├── 任务规划.md
│   └── 算法说明.md
├── launch.ps1             # 启动脚本（Windows）
├── requirements.txt       # Python 依赖
└── README.md              # 项目说明
```

## 快速开始

### 环境要求

- Python 3.8 或更高版本
- Windows 操作系统

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行开发服务器

#### Windows (PowerShell)

```powershell
.\launch.ps1
```

#### 或使用 Python

```bash
python build/start.py
```

### 打包为 EXE

```bash
cd build
python build.py
```

打包完成后，可执行文件位于 `dist/ImageCrypto.exe`

## 使用说明

1. 启动应用后，会自动打开浏览器访问 http://127.0.0.1:8000

2. 在文件浏览区选择要加密/解密的图像文件（支持多选）

3. 输入四位数字密码

4. 点击"加密选中"或"解密选中"按钮执行操作

5. 在预览区可以查看原始图像和处理后的图像

6. 加密后的文件保存在原图同一目录，文件名添加 `_enc` 后缀；解密后的文件也保存在原图同一目录，文件名添加 `_dec` 后缀

## 加密算法

本工具使用像素置换算法实现图像加密：

1. 将图像展平为一维像素数组
2. 使用密码作为随机种子生成置换表
3. 按置换表重新排列像素位置
4. 将原始尺寸嵌入图像元数据
5. 保存加密图像

解密时使用相同的密码生成相同的置换表，然后进行逆置换恢复原始图像。

详细信息请参考 `document/算法说明.md`

## API 接口

### 后端 API

- `GET /` - 返回前端页面
- `GET /api/health` - 健康检查
- `POST /api/encrypt` - 加密图像
- `POST /api/decrypt` - 解密图像
- `POST /api/directory/list` - 获取目录列表
- `POST /api/directory/up` - 导航到上一级
- `GET /api/file/info` - 获取文件信息
- `GET /api/preview` - 获取图像预览
- `POST /api/batch/encrypt` - 批量加密
- `POST /api/batch/decrypt` - 批量解密

## 常见问题

### Q: 密码忘记怎么办？

A: 加密是基于密码的，如果忘记密码，无法解密图像。请务必妥善保管密码。

### Q: 支持哪些图像格式？

A: 支持 PNG、JPG、JPEG、BMP、GIF、WEBP 等常见格式。

### Q: 加密后的图像可以缩放吗？

A: 可以。算法在加密时会保存原始尺寸，解密时会自动缩放回原始尺寸。

### Q: 批量处理时某个文件失败怎么办？

A: 批量处理时会跳过失败的文件，继续处理其他文件。操作完成后会显示详细结果。

## 注意事项

1. 密码必须为四位数字（0000-9999）
2. 加密/解密是可逆操作，使用相同密码即可恢复
3. 建议使用 PNG 格式保存加密图像，避免有损压缩影响
4. 首次运行会自动创建 encrypted 和 decrypted 目录

## 开发者

本项目基于 Python + Web 技术栈开发，适合作为学习图像处理和 Web 应用的参考项目。

## 许可证

本项目仅供学习和个人使用。

## 更新日志

### v2.0
- 完全重构，采用 Python 后端 + Web 前端架构
- 添加批量处理功能
- 改进用户界面
- 支持拖放操作
- 添加预览模式切换
- 优化性能和稳定性