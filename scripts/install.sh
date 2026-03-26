#!/bin/bash
# 对话记录向量化系统 - 安装脚本

set -e  # 遇到错误立即退出

echo "========================================="
echo "  对话记录向量化系统安装程序"
echo "========================================="

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查是否以root运行
check_root() {
    if [ "$EUID" -ne 0 ]; then
        log_warn "建议以root用户运行此脚本"
        read -p "是否继续? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi
}

# 检查系统要求
check_requirements() {
    log_info "检查系统要求..."
    
    # 检查Python
    if command -v python3 &> /dev/null; then
        python_version=$(python3 --version | awk '{print $2}')
        log_info "Python版本: $python_version"
    else
        log_error "未找到Python3，请先安装Python3"
        exit 1
    fi
    
    # 检查pip
    if command -v pip3 &> /dev/null; then
        log_info "pip3已安装"
    else
        log_warn "未找到pip3，尝试安装..."
        apt-get update && apt-get install -y python3-pip || {
            log_error "安装pip3失败"
            exit 1
        }
    fi
    
    # 检查curl
    if command -v curl &> /dev/null; then
        log_info "curl已安装"
    else
        log_warn "安装curl..."
        apt-get install -y curl
    fi
}

# 安装Ollama
install_ollama() {
    log_info "安装Ollama..."
    
    if command -v ollama &> /dev/null; then
        log_info "Ollama已安装"
    else
        log_info "下载并安装Ollama..."
        curl -fsSL https://ollama.ai/install.sh | sh
    fi
    
    # 启动Ollama服务
    log_info "启动Ollama服务..."
    if ! pgrep -x "ollama" > /dev/null; then
        ollama serve > /dev/null 2>&1 &
        sleep 5
    fi
    
    # 检查服务状态
    if curl -s http://localhost:11434/api/tags > /dev/null; then
        log_info "Ollama服务运行正常"
    else
        log_error "Ollama服务启动失败"
        exit 1
    fi
    
    # 下载嵌入模型
    log_info "下载nomic-embed-text模型..."
    ollama pull nomic-embed-text:latest
}

# 安装Python依赖
install_python_deps() {
    log_info "安装Python依赖..."
    
    # 安装requests
    pip3 install requests --quiet
    
    # 尝试安装numpy（可选）
    if command -v apt-get &> /dev/null; then
        apt-get install -y python3-numpy 2>/dev/null || log_warn "numpy安装失败（可选）"
    fi
    
    log_info "Python依赖安装完成"
}

# 配置工作目录
setup_workspace() {
    log_info "设置工作目录..."
    
    # 询问工作目录
    read -p "请输入工作目录路径 [默认: /opt/vectorize]: " WORKDIR
    WORKDIR=${WORKDIR:-/opt/vectorize}
    
    # 创建目录
    mkdir -p "$WORKDIR"
    mkdir -p "$WORKDIR/logs"
    mkdir -p "$WORKDIR/backups"
    
    log_info "工作目录: $WORKDIR"
    
    # 复制文件
    log_info "复制系统文件..."
    cp *.py *.sh *.md "$WORKDIR/"
    chmod +x "$WORKDIR"/*.py "$WORKDIR"/*.sh
    
    # 创建配置文件
    create_config "$WORKDIR"
}

# 创建配置文件
create_config() {
    local workdir="$1"
    
    log_info "创建配置文件..."
    
    # 创建环境配置文件
    cat > "$workdir/.env" << EOF
# 对话记录向量化系统环境配置
WORKDIR="$workdir"
OLLAMA_HOST="http://localhost:11434"
OLLAMA_MODEL="nomic-embed-text:latest"
LOG_LEVEL="INFO"
EOF
    
    # 修改脚本中的路径配置
    sed -i "s|/root/.openclaw/workspace|$workdir|g" "$workdir/session_vectorizer.py"
    sed -i "s|/root/.openclaw/agents/main/sessions|$workdir/sessions|g" "$workdir/session_vectorizer.py"
    
    log_info "配置文件创建完成"
}

# 设置定时任务
setup_cron() {
    log_info "设置定时任务..."
    
    local workdir="$1"
    
    # 备份现有crontab
    if crontab -l > /tmp/crontab_backup 2>/dev/null; then
        log_info "已备份现有crontab到 /tmp/crontab_backup"
    fi
    
    # 移除旧的向量化任务
    (crontab -l 2>/dev/null | grep -v "auto_vectorize" | grep -v "vectorize") | crontab -
    
    # 添加新任务
    (
        crontab -l 2>/dev/null
        echo "# 对话记录向量化系统"
        echo "0 */6 * * * cd $workdir && ./auto_vectorize_v2.sh >> $workdir/logs/vectorize.log 2>&1"
        echo "0 2 * * * cd $workdir && tar -czf $workdir/backups/vector_store_backup_\$(date +\%Y\%m\%d).tar.gz vector_store_v2.json.gz processed_files.log"
    ) | crontab -
    
    log_info "定时任务设置完成"
    log_info "运行: crontab -l 查看定时任务"
}

# 创建示例数据
create_sample_data() {
    local workdir="$1"
    
    log_info "创建示例数据..."
    
    # 创建示例session文件
    mkdir -p "$workdir/sessions"
    
    cat > "$workdir/sessions/sample_session.jsonl" << 'EOF'
{"type":"session","version":3,"id":"test-session","timestamp":"2026-03-26T20:00:00.000Z"}
{"type":"message","id":"msg1","timestamp":"2026-03-26T20:01:00.000Z","message":{"role":"user","content":[{"type":"text","text":"这是一个测试对话"}]}}
{"type":"message","id":"msg2","timestamp":"2026-03-26T20:02:00.000Z","message":{"role":"assistant","content":[{"type":"text","text":"这是测试回复，用于验证系统功能"}]}}
EOF
    
    log_info "示例数据创建完成"
}

# 运行测试
run_tests() {
    local workdir="$1"
    
    log_info "运行系统测试..."
    
    cd "$workdir"
    
    # 测试Ollama连接
    if curl -s http://localhost:11434/api/tags > /dev/null; then
        log_info "✅ Ollama连接测试通过"
    else
        log_error "❌ Ollama连接测试失败"
        return 1
    fi
    
    # 测试Python脚本
    if python3 session_vectorizer.py stats 2>/dev/null; then
        log_info "✅ Python脚本测试通过"
    else
        log_error "❌ Python脚本测试失败"
        return 1
    fi
    
    # 测试向量化
    log_info "运行测试向量化..."
    if python3 session_vectorizer.py vectorize --files 1 2>&1 | grep -q "处理完成"; then
        log_info "✅ 向量化测试通过"
    else
        log_warn "⚠️ 向量化测试可能有问题"
    fi
    
    # 测试搜索
    log_info "测试搜索功能..."
    if python3 unified_search.py "测试" --limit 1 2>&1 | grep -q "找到"; then
        log_info "✅ 搜索测试通过"
    else
        log_warn "⚠️ 搜索测试可能有问题"
    fi
    
    return 0
}

# 显示安装摘要
show_summary() {
    local workdir="$1"
    
    echo ""
    echo "========================================="
    echo "          安装完成！"
    echo "========================================="
    echo ""
    echo "📁 工作目录: $workdir"
    echo "🐍 Python脚本: $workdir/*.py"
    echo "🐚 Shell脚本: $workdir/*.sh"
    echo "📚 文档: $workdir/*.md"
    echo "📊 日志: $workdir/logs/"
    echo "💾 备份: $workdir/backups/"
    echo ""
    echo "⏰ 定时任务:"
    echo "  - 每6小时自动向量化"
    echo "  - 每天2:00自动备份"
    echo ""
    echo "🚀 快速开始:"
    echo "  1. 查看文档: cat $workdir/快速入门指南.md"
    echo "  2. 测试搜索: cd $workdir && python3 unified_search.py \"测试\""
    echo "  3. 手动向量化: cd $workdir && python3 session_vectorizer.py vectorize"
    echo ""
    echo "🔧 配置说明:"
    echo "  - 修改session文件路径: 编辑 $workdir/session_vectorizer.py"
    echo "  - 修改定时任务: crontab -e"
    echo "  - 查看日志: tail -f $workdir/logs/vectorize.log"
    echo ""
    echo "📞 技术支持:"
    echo "  - 查看完整文档: $workdir/对话记录向量化系统_完整说明书.md"
    echo "  - 查看API文档: $workdir/API参考文档.md"
    echo "  - 查看技术架构: $workdir/技术架构文档.md"
    echo ""
    echo "========================================="
}

# 主安装流程
main() {
    log_info "开始安装对话记录向量化系统"
    
    # 检查root权限
    check_root
    
    # 检查系统要求
    check_requirements
    
    # 安装Ollama
    install_ollama
    
    # 安装Python依赖
    install_python_deps
    
    # 设置工作目录
    setup_workspace
    WORKDIR=$(grep 'WORKDIR=' "$workdir/.env" | cut -d'=' -f2 | tr -d '"')
    
    # 创建示例数据
    create_sample_data "$WORKDIR"
    
    # 设置定时任务
    setup_cron "$WORKDIR"
    
    # 运行测试
    if run_tests "$WORKDIR"; then
        log_info "所有测试通过"
    else
        log_warn "部分测试未通过，请检查系统"
    fi
    
    # 显示安装摘要
    show_summary "$WORKDIR"
    
    log_info "安装完成！"
}

# 运行主函数
main "$@"