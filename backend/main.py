"""
FastAPI 主应用
图像加密工具后端服务
"""

import os
import sys
from pathlib import Path
from typing import List, Optional
from io import BytesIO

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


def get_resource_path(relative_path: str) -> Path:
    """
    获取资源文件路径，处理打包后的情况

    Args:
        relative_path: 相对路径

    Returns:
        资源文件的绝对路径
    """
    # 如果是打包后的应用
    if getattr(sys, 'frozen', False):
        # 获取临时解压目录
        base_path = Path(sys._MEIPASS)
    else:
        # 开发环境，使用脚本所在目录
        base_path = Path(__file__).parent.parent

    return base_path / relative_path


def get_initial_directory() -> str:
    """
    获取初始目录
    1. 如果有命令行参数，第一个参数作为路径
    2. 如果路径是文件，使用文件所在目录
    3. 如果路径是目录，使用该目录
    4. 如果路径不存在，使用当前工作目录

    Returns:
        初始目录路径
    """
    if len(sys.argv) > 1:
        arg_path_str = sys.argv[1]
        # 尝试解析路径
        try:
            arg_path = Path(arg_path_str)
            # 尝试解析相对路径
            if not arg_path.is_absolute():
                arg_path = Path.cwd() / arg_path
            
            # 检查路径是否存在
            if arg_path.exists():
                if arg_path.is_file():
                    # 如果是文件，使用文件所在目录
                    return str(arg_path.parent.resolve())
                else:
                    # 如果是目录，直接使用
                    return str(arg_path.resolve())
            else:
                # 路径不存在，检查是否是文件路径（可能文件不存在但目录存在）
                parent_dir = arg_path.parent
                if parent_dir.exists() and parent_dir.is_dir():
                    # 目录存在但文件不存在，使用目录
                    return str(parent_dir.resolve())
                else:
                    # 路径完全不存在，使用当前工作目录
                    print(f"警告: 路径 '{arg_path_str}' 不存在，使用当前目录")
        except Exception as e:
            print(f"警告: 无法解析路径 '{arg_path_str}': {e}")
    
    # 默认使用当前工作目录
    return str(Path.cwd().resolve())


# 获取初始目录
initial_dir = get_initial_directory()

# 添加当前目录到路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from crypto import ImageCrypto, encrypt_image, decrypt_image
from file_handler import FileHandler

# 创建FastAPI应用
app = FastAPI(
    title="图像加密工具",
    description="基于像素置换算法的图像加密/解密工具",
    version="2.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化文件处理器，使用命令行参数指定的初始目录
file_handler = FileHandler(initial_dir)

# 挂载静态文件目录
frontend_dir = get_resource_path("frontend")
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")


# 数据模型
class EncryptRequest(BaseModel):
    file_path: str
    password: Optional[str] = None
    output_path: Optional[str] = None


class DecryptRequest(BaseModel):
    file_path: str
    password: Optional[str] = None
    output_path: Optional[str] = None





class PreviewRequest(BaseModel):
    file_path: str
    mode: Optional[str] = "original"  # "original" or "processed"


# API 端点
@app.get("/")
async def root():
    """根路径，返回前端页面"""
    index_file = frontend_dir / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"message": "图像加密工具 API v2.0"}


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "version": "2.0",
        "service": "ImageCrypto"
    }


@app.post("/api/encrypt")
async def encrypt_file(
    file_path: str = Form(...),
    password: str = Form(""),
    output_path: Optional[str] = Form(None)
):
    """
    加密图像文件

    Args:
        file_path: 图像文件路径
        password: 四位数字密码
        output_path: 输出文件路径（可选）

    Returns:
        加密结果
    """
    try:
        # 验证文件存在
        if not file_handler.file_exists(file_path):
            raise HTTPException(status_code=404, detail="文件不存在")

        # 生成输出路径
        if not output_path:
            output_path = file_handler.get_encrypted_output_path(file_path)

        # 执行加密
        success, message = encrypt_image(file_path, output_path, password)

        if success:
            # 获取输出文件信息
            file_info = file_handler.get_file_info(output_path)
            return {
                "success": True,
                "message": message,
                "output_path": output_path,
                "file_info": file_info
            }
        else:
            return JSONResponse(
                status_code=500,
                content={"success": False, "message": message}
            )

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"加密失败: {str(e)}"}
        )


@app.post("/api/decrypt")
async def decrypt_file(
    file_path: str = Form(...),
    password: str = Form(""),
    output_path: Optional[str] = Form(None)
):
    """
    解密图像文件

    Args:
        file_path: 加密图像文件路径
        password: 四位数字密码
        output_path: 输出文件路径（可选）

    Returns:
        解密结果
    """
    try:
        # 验证文件存在
        if not file_handler.file_exists(file_path):
            raise HTTPException(status_code=404, detail="文件不存在")

        # 生成输出路径
        if not output_path:
            output_path = file_handler.get_decrypted_output_path(file_path)

        # 执行解密
        success, message = decrypt_image(file_path, output_path, password)

        if success:
            # 获取输出文件信息
            file_info = file_handler.get_file_info(output_path)
            return {
                "success": True,
                "message": message,
                "output_path": output_path,
                "file_info": file_info
            }
        else:
            return JSONResponse(
                status_code=500,
                content={"success": False, "message": message}
            )

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"解密失败: {str(e)}"}
        )


@app.post("/api/directory/list")
async def list_directory(dir_path: str = Form(None)):
    """
    获取目录内容列表

    Args:
        dir_path: 目录路径（可选）

    Returns:
        目录内容列表
    """
    try:
        if dir_path:
            file_handler.navigate_to(dir_path)

        items = file_handler.get_directory_listing()
        current_dir = file_handler.get_current_dir()

        return {
            "success": True,
            "current_dir": current_dir,
            "items": items
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"获取目录列表失败: {str(e)}"}
        )


@app.post("/api/directory/up")
async def navigate_up():
    """
    导航到上一级目录

    Returns:
        当前目录路径和内容列表
    """
    try:
        current_dir = file_handler.navigate_up()
        items = file_handler.get_directory_listing()

        return {
            "success": True,
            "current_dir": current_dir,
            "items": items
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"导航失败: {str(e)}"}
        )


@app.get("/api/file/info")
async def get_file_info(file_path: str):
    """
    获取文件详细信息

    Args:
        file_path: 文件路径

    Returns:
        文件信息
    """
    try:
        file_info = file_handler.get_file_info(file_path)
        if file_info:
            return {
                "success": True,
                "file_info": file_info
            }
        else:
            raise HTTPException(status_code=404, detail="文件不存在")

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"获取文件信息失败: {str(e)}"}
        )


@app.get("/api/preview")
async def preview_image(file_path: str):
    """
    获取图像预览

    Args:
        file_path: 图像文件路径

    Returns:
        图像文件
    """
    try:
        # 验证文件存在
        if not file_handler.file_exists(file_path):
            raise HTTPException(status_code=404, detail="文件不存在")

        # 返回图像文件
        return FileResponse(
            file_path,
            media_type="image/jpeg",
            headers={"Cache-Control": "no-cache"}
        )

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"预览失败: {str(e)}"}
        )


@app.post("/api/batch/encrypt")
async def batch_encrypt(
    file_paths: List[str] = Form(...),
    password: str = Form("")
):
    """
    批量加密图像文件

    Args:
        file_paths: 图像文件路径列表
        password: 四位数字密码

    Returns:
        批量加密结果
    """
    results = []
    success_count = 0
    fail_count = 0

    for file_path in file_paths:
        try:
            if not file_handler.file_exists(file_path):
                results.append({
                    "file_path": file_path,
                    "success": False,
                    "message": "文件不存在"
                })
                fail_count += 1
                continue

            output_path = file_handler.get_encrypted_output_path(file_path)
            success, message = encrypt_image(file_path, output_path, password)

            results.append({
                "file_path": file_path,
                "success": success,
                "message": message,
                "output_path": output_path
            })

            if success:
                success_count += 1
            else:
                fail_count += 1

        except Exception as e:
            results.append({
                "file_path": file_path,
                "success": False,
                "message": f"加密失败: {str(e)}"
            })
            fail_count += 1

    return {
        "success": True,
        "total": len(file_paths),
        "success_count": success_count,
        "fail_count": fail_count,
        "results": results
    }


@app.post("/api/batch/decrypt")
async def batch_decrypt(
    file_paths: List[str] = Form(...),
    password: str = Form("")
):
    """
    批量解密图像文件

    Args:
        file_paths: 加密图像文件路径列表
        password: 四位数字密码

    Returns:
        批量解密结果
    """
    results = []
    success_count = 0
    fail_count = 0

    for file_path in file_paths:
        try:
            if not file_handler.file_exists(file_path):
                results.append({
                    "file_path": file_path,
                    "success": False,
                    "message": "文件不存在"
                })
                fail_count += 1
                continue

            output_path = file_handler.get_decrypted_output_path(file_path)
            success, message = decrypt_image(file_path, output_path, password)

            results.append({
                "file_path": file_path,
                "success": success,
                "message": message,
                "output_path": output_path
            })

            if success:
                success_count += 1
            else:
                fail_count += 1

        except Exception as e:
            results.append({
                "file_path": file_path,
                "success": False,
                "message": f"解密失败: {str(e)}"
            })
            fail_count += 1

    return {
        "success": True,
        "total": len(file_paths),
        "success_count": success_count,
        "fail_count": fail_count,
        "results": results
    }


@app.post("/api/file/delete")
async def delete_file(
    file_path: str = Form(...),
    confirm: bool = Form(False)
):
    """
    删除文件

    Args:
        file_path: 文件路径
        confirm: 是否确认删除（需要二次确认）

    Returns:
        删除结果
    """
    try:
        if not confirm:
            return {
                "success": False,
                "message": "删除操作需要确认"
            }

        # 验证文件存在
        if not file_handler.file_exists(file_path):
            raise HTTPException(status_code=404, detail="文件不存在")

        # 删除文件
        import os
        os.remove(file_path)

        return {
            "success": True,
            "message": f"文件已删除: {file_path}"
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"删除失败: {str(e)}"}
        )


@app.post("/api/file/copy")
async def copy_file(
    source_path: str = Form(...),
    target_path: str = Form(...)
):
    """
    复制文件

    Args:
        source_path: 源文件路径
        target_path: 目标文件路径

    Returns:
        复制结果
    """
    try:
        # 验证源文件存在
        if not file_handler.file_exists(source_path):
            raise HTTPException(status_code=404, detail="源文件不存在")

        # 确保目标目录存在
        import os
        target_dir = os.path.dirname(target_path)
        if target_dir and not os.path.exists(target_dir):
            os.makedirs(target_dir, exist_ok=True)

        # 复制文件
        import shutil
        shutil.copy2(source_path, target_path)

        return {
            "success": True,
            "message": f"文件已复制到: {target_path}",
            "target_path": target_path
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"复制失败: {str(e)}"}
        )


@app.post("/api/file/move")
async def move_file(
    source_path: str = Form(...),
    target_path: str = Form(...)
):
    """
    移动文件

    Args:
        source_path: 源文件路径
        target_path: 目标文件路径

    Returns:
        移动结果
    """
    try:
        # 验证源文件存在
        if not file_handler.file_exists(source_path):
            raise HTTPException(status_code=404, detail="源文件不存在")

        # 确保目标目录存在
        import os
        target_dir = os.path.dirname(target_path)
        if target_dir and not os.path.exists(target_dir):
            os.makedirs(target_dir, exist_ok=True)

        # 移动文件
        import shutil
        shutil.move(source_path, target_path)

        return {
            "success": True,
            "message": f"文件已移动到: {target_path}",
            "target_path": target_path
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"移动失败: {str(e)}"}
        )


# 启动服务器
if __name__ == "__main__":
    import uvicorn
    import webbrowser
    import threading
    import time

    # 获取项目根目录
    project_root = current_dir.parent

    # 设置默认端口
    port = 8000

    print(f"图像加密工具 v2.0")
    print(f"启动服务器: http://localhost:{port}")
    print(f"项目目录: {project_root}")
    print(f"初始目录: {initial_dir}")
    if len(sys.argv) > 1:
        print(f"命令行参数: {sys.argv[1]}")
    print(f"按 Ctrl+C 停止服务器")
    print("-" * 60)

    # 如果是打包后的应用，延迟打开浏览器
    if getattr(sys, 'frozen', False):
        def open_browser():
            time.sleep(1.5)  # 等待服务器启动
            webbrowser.open(f"http://127.0.0.1:{port}")

        threading.Thread(target=open_browser, daemon=True).start()

    uvicorn.run(
        app,  # 直接传递app对象
        host="127.0.0.1",
        port=port,
        reload=False,  # 打包后不需要热重载
        log_level="info"
    )