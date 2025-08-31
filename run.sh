#!/bin/bash

# 韩语翻译工具启动脚本

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🎙️ 启动韩语翻译工具..."
echo ""

# 激活虚拟环境
if [[ -d "venv" ]]; then
    source venv/bin/activate
    echo "✅ Python环境已激活"
else
    echo "❌ 未找到Python虚拟环境"
    echo "请先运行: ./install.sh"
    exit 1
fi

# 检查依赖
echo "🔍 检查依赖..."
if ! python -c "import whisper" &> /dev/null; then
    echo "❌ 缺少依赖包，请重新安装"
    echo "运行: ./install.sh"
    exit 1
fi

echo "✅ 依赖检查通过"
echo ""

# 启动程序
echo "🚀 启动韩语翻译服务..."
echo "======================================="
python korean_translation_service.py
