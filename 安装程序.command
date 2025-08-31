#!/bin/bash

# 韩语翻译工具 - 双击安装程序
# 这个脚本可以通过双击运行

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 打开新的终端窗口并运行安装脚本
osascript -e "
tell application \"Terminal\"
    activate
    do script \"cd '$SCRIPT_DIR' && echo '🎙️ 韩语翻译工具 - 安装程序' && echo '双击启动成功！' && echo '' && ./install.sh; echo ''; echo '安装完成后，可以双击 启动程序.command 来运行'; read -p '按回车键关闭此窗口...'\"
end tell
"
