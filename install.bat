@echo off
REM ============================================================
REM  paper-fetcher (内蒙古大学版) 安装脚本
REM  用法：双击本文件，或在本目录运行 install.bat
REM ============================================================
setlocal enabledelayedexpansion

echo.
echo ============================================================
echo   paper-fetcher 安装程序（内蒙古大学版）
echo ============================================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [错误] 没找到 python 命令。
    echo        请先安装 Python 3.10+： https://www.python.org/downloads/
    echo        安装时务必勾选 "Add Python to PATH"。
    pause
    exit /b 1
)

echo [1/3] 检查 Python 版本 ...
python -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)"
if errorlevel 1 (
    echo [错误] Python 版本太低，需要 3.10 或更高。当前：
    python --version
    pause
    exit /b 1
)
python --version

echo.
echo [2/3] 安装依赖（走清华镜像）...
python -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple >nul 2>nul
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo.
    echo [错误] 依赖安装失败。
    echo        如果开着代理，先关掉再试；也可以手动运行：
    echo        python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    pause
    exit /b 1
)

echo.
echo [3/3] 尝试注册 paper-fetcher 命令 ...
python -m pip install -e . --no-deps -i https://pypi.tuna.tsinghua.edu.cn/simple >nul 2>nul
if errorlevel 1 (
    echo       [提示] 命令注册没成功。这不影响使用——
    echo              用 "python pf.py" 代替 "paper-fetcher" 即可。
) else (
    where paper-fetcher >nul 2>nul
    if errorlevel 1 (
        echo       [提示] 命令未进入 PATH。用 "python pf.py" 代替 "paper-fetcher"。
    ) else (
        echo       paper-fetcher 命令已可用。
    )
)

echo.
echo [4/4] 检查浏览器 ...
if exist "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" (
    echo       Edge 已找到。
) else if exist "C:\Program Files\Microsoft\Edge\Application\msedge.exe" (
    echo       Edge 已找到。
) else (
    echo       [警告] 未找到 Edge。登录校内资源需要 Edge 或 Chrome。
)

echo.
echo ============================================================
echo   安装完成
echo ============================================================
echo.
echo   接下来两步（只需做一次）：
echo.
echo   1. 设置邮箱（Unpaywall 开放获取检索需要真实邮箱）：
echo        python pf.py config-cmd --email 你的邮箱@imu.edu.cn
echo.
echo   2. 登录内蒙古大学统一身份认证（会弹出 Edge 窗口）：
echo        python pf.py login
echo.
echo   然后就能用了：
echo        python pf.py status
echo        python pf.py fetch 10.1038/nature14539
echo        python pf.py fetch 1706.03762
echo.
echo   ^(如果 paper-fetcher 命令可用，也可以直接把 "python pf.py" 换成 "paper-fetcher"^)
echo.
pause
