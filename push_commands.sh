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
