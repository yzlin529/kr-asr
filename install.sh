#!/bin/bash

# 韩语翻译工具 - Mac自动安装脚本
# 适用于没有Python环境的Mac电脑

echo "🎙️ 韩语翻译工具 - Mac自动安装程序"
echo "======================================="
echo ""

# 检查是否为Mac系统
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "❌ 此脚本仅适用于Mac系统"
    exit 1
fi

# 获取当前目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "📂 安装目录: $SCRIPT_DIR"
echo ""

# 检查是否已安装Homebrew
echo "🔍 检查Homebrew..."
if ! command -v brew &> /dev/null; then
    echo "⬇️ 正在安装Homebrew包管理器..."
    echo "💡 这可能需要几分钟时间，请耐心等待..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    
    # 添加Homebrew到PATH
    if [[ -f "/opt/homebrew/bin/brew" ]]; then
        echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
        eval "$(/opt/homebrew/bin/brew shellenv)"
    elif [[ -f "/usr/local/bin/brew" ]]; then
        echo 'eval "$(/usr/local/bin/brew shellenv)"' >> ~/.zprofile
        eval "$(/usr/local/bin/brew shellenv)"
    fi
else
    echo "✅ Homebrew已安装"
fi

# 检查Python安装
echo ""
echo "🔍 检查Python..."
if ! command -v python3 &> /dev/null; then
    echo "⬇️ 正在安装Python..."
    brew install python@3.11
else
    echo "✅ Python已安装"
fi

# 检查并安装ffmpeg
echo ""
echo "🔍 检查FFmpeg..."
if ! command -v ffmpeg &> /dev/null; then
    echo "⬇️ 正在安装FFmpeg..."
    echo "💡 FFmpeg是处理音频文件所必需的..."
    brew install ffmpeg
else
    echo "✅ FFmpeg已安装"
fi

# 创建虚拟环境
echo ""
echo "🏗️ 创建Python虚拟环境..."
if [[ ! -d "venv" ]]; then
    python3 -m venv venv
    echo "✅ 虚拟环境创建完成"
else
    echo "✅ 虚拟环境已存在"
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 升级pip
echo "⬆️ 升级pip..."
pip install --upgrade pip

# 安装依赖
echo ""
echo "📦 安装项目依赖..."
echo "⬇️ 正在安装openai-whisper..."
echo "💡 首次安装可能需要几分钟，请耐心等待..."
pip install openai-whisper

# 创建必要目录
echo ""
echo "📁 创建必要目录..."
mkdir -p models
mkdir -p output
echo "✅ 目录创建完成"

# 创建启动脚本
echo ""
echo "📝 创建启动脚本..."
cat > run.sh << 'EOF'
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
EOF

chmod +x run.sh
echo "✅ 启动脚本创建完成"

# 安装完成
echo ""
echo "🎉 安装完成！"
echo "======================================="
echo ""
echo "📋 接下来的步骤："
echo "1️⃣ 运行程序:"
echo "   ./run.sh"
echo ""
echo "2️⃣ 或者手动运行:"
echo "   source venv/bin/activate"
echo "   python korean_translation_service.py"
echo ""
echo "💡 提示:"
echo "• 首次使用会下载AI模型，需要网络连接"
echo "• 支持的音频格式: wav, mp3, m4a, flac 等"
echo "• 处理结果保存在 output/ 文件夹中"
echo ""
echo "✨ 享受使用韩语翻译工具！"
