#!/bin/bash

# 韩语翻译工具 - 双击启动程序
# 这个脚本可以通过双击运行

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 打开新的终端窗口并运行程序
osascript -e "
tell application \"Terminal\"
    activate
    do script \"cd '$SCRIPT_DIR' && echo '🎙️ 韩语翻译工具启动中...' && echo '' && ./run.sh\"
end tell
"
