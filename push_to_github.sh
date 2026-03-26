#!/bin/bash
# GitHub仓库推送脚本

set -e

echo "========================================"
echo "  对话记录向量化系统 - GitHub推送"
echo "========================================"

REPO_DIR="/tmp/vectorize-system-github"
cd "$REPO_DIR"

# 显示仓库信息
echo "仓库目录: $REPO_DIR"
echo "文件数量: $(find . -type f | wc -l)"
echo "总大小: $(du -sh . | cut -f1)"

# 显示SSH公钥
echo -e "\n🔑 SSH公钥 (需要添加到GitHub):"
echo "----------------------------------------"
cat ~/.ssh/id_rsa.pub
echo "----------------------------------------"

# 显示推送命令
echo -e "\n🚀 推送步骤:"
echo ""
echo "1. 在GitHub创建新仓库:"
echo "   - 访问 https://github.com/new"
echo "   - 仓库名: vectorize-system"
echo "   - 描述: 对话记录向量化系统"
echo "   - 选择: Public"
echo "   - 不要初始化README、.gitignore、license"
echo ""
echo "2. 添加SSH公钥到GitHub:"
echo "   - 访问 https://github.com/settings/keys"
echo "   - 点击 'New SSH key'"
echo "   - 粘贴上面的公钥"
echo ""
echo "3. 设置远程仓库并推送:"
echo ""
echo "   如果使用HTTPS (需要token):"
echo "   git remote add origin https://github.com/YOUR_USERNAME/vectorize-system.git"
echo "   git push -u origin master"
echo ""
echo "   如果使用SSH (推荐):"
echo "   git remote add origin git@github.com:YOUR_USERNAME/vectorize-system.git"
echo "   git push -u origin master"
echo ""
echo "4. 其他机器人克隆使用:"
echo "   git clone https://github.com/YOUR_USERNAME/vectorize-system.git"
echo "   cd vectorize-system"
echo "   ./scripts/install.sh"

# 创建推送脚本
cat > push_commands.sh << 'EOF'
#!/bin/bash
# 自动推送脚本 - 需要替换YOUR_USERNAME

USERNAME="$1"
if [ -z "$USERNAME" ]; then
    echo "使用方法: $0 <GitHub用户名>"
    echo "示例: $0 yourusername"
    exit 1
fi

echo "设置远程仓库..."
# HTTPS方式 (需要token)
# git remote add origin "https://github.com/$USERNAME/vectorize-system.git"

# SSH方式 (推荐)
git remote add origin "git@github.com:$USERNAME/vectorize-system.git"

echo "推送到GitHub..."
git push -u origin master

if [ $? -eq 0 ]; then
    echo "✅ 推送成功!"
    echo ""
    echo "仓库地址: https://github.com/$USERNAME/vectorize-system"
    echo "克隆命令: git clone https://github.com/$USERNAME/vectorize-system.git"
else
    echo "❌ 推送失败"
    echo "请检查:"
    echo "1. SSH密钥是否添加到GitHub"
    echo "2. 网络连接"
    echo "3. 仓库权限"
fi
EOF

chmod +x push_commands.sh

echo -e "\n📦 仓库内容预览:"
echo "----------------------------------------"
echo "📁 目录结构:"
find . -type f -name "*.py" -o -name "*.sh" -o -name "*.md" | sort | head -20
echo "..."
echo ""
echo "📄 主要文件:"
echo "  src/session_vectorizer.py    - 核心向量化引擎"
echo "  src/unified_search.py        - 统一搜索工具"
echo "  scripts/install.sh          - 一键安装脚本"
echo "  docs/完整说明书.md          - 完整系统文档"
echo "  README.md                   - 项目说明"
echo "  LICENSE                     - MIT许可证"
echo "----------------------------------------"

echo -e "\n✅ 准备完成!"
echo ""
echo "下一步:"
echo "1. 创建GitHub仓库"
echo "2. 添加SSH公钥"
echo "3. 运行: ./push_commands.sh <你的GitHub用户名>"
echo ""
echo "或者手动执行推送命令"
echo "========================================"