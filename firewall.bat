@echo off
echo ============================================
echo   AI Time Matrix - 开放防火墙端口 8080
echo ============================================
echo.
echo 需要管理员权限才能修改防火墙规则。
echo 请在弹出的 UAC 对话框中点击"是"。
echo.
timeout /t 3

:: 添加入站规则（TCP 8080）
netsh advfirewall firewall add rule name="AI Time Matrix 8080" dir=in action=allow protocol=TCP localport=8080

echo.
if %errorlevel% equ 0 (
    echo ✅ 端口 8080 已开放！其他设备可通过 http://<本机IP>:8080 访问。
    echo.
    echo 本机IP地址查询：
    ipconfig | findstr /i "IPv4"
) else (
    echo ❌ 开放失败，请以管理员身份运行此脚本。
)
echo.
echo 运行服务：python app.py
pause
