#!/bin/bash

# 分布式系统安全加固与渗透测试解决方案
# 黄金答案脚本 - 按照instruction.md要求实现所有功能

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 构建Docker镜像
build_docker_image() {
    log_info "构建Docker镜像..."
    
    # 切换到environment目录
    cd environment
    
    # 构建镜像
    docker build -t distributed-security-penetration:latest .
    
    if [ $? -eq 0 ]; then
        log_success "Docker镜像构建成功"
    else
        log_error "Docker镜像构建失败"
        exit 1
    fi
    
    cd ..
}

# 运行Docker容器
run_docker_container() {
    log_info "启动Docker容器..."
    
    # 停止并删除已存在的容器
    docker stop distributed-security-test 2>/dev/null || true
    docker rm distributed-security-test 2>/dev/null || true
    
    # 运行新容器
    docker run -d --name distributed-security-test -p 80:80 -p 443:443 -p 5432:5432 -p 6379:6379 -p 5672:5672 -p 3000:3000 -p 5000:5000 distributed-security-penetration:latest
    
    # 等待容器启动
    sleep 30
    
    # 检查容器状态
    container_status=$(docker inspect -f '{{.State.Status}}' distributed-security-test)
    if [ "$container_status" = "running" ]; then
        log_success "Docker容器运行正常"
    else
        log_error "Docker容器启动失败"
        exit 1
    fi
}

# 在容器内执行安全加固脚本
execute_security_hardening() {
    log_info "在容器内执行安全加固..."
    
    # 复制安全加固脚本到容器
    docker cp security_hardening.sh distributed-security-test:/app/
    
    # 在容器内执行脚本
    docker exec distributed-security-test bash /app/security_hardening.sh
    
    if [ $? -eq 0 ]; then
        log_success "安全加固执行完成"
    else
        log_error "安全加固执行失败"
        exit 1
    fi
}

# 运行测试
run_tests() {
    log_info "运行测试..."
    
    # 复制测试文件到容器
    docker cp tests/test_outputs.py distributed-security-test:/app/
    
    # 在容器内运行测试
    docker exec distributed-security-test python3 /app/test_outputs.py
    
    test_result=$?
    if [ $test_result -eq 0 ]; then
        log_success "所有测试通过！"
    else
        log_error "部分测试未通过"
        exit 1
    fi
}

# 生成安全报告
generate_final_report() {
    log_info "生成最终安全报告..."
    
    # 从容器中复制安全报告
    docker cp distributed-security-test:/app/security_report.md ./final_security_report.md
    
    # 生成测试报告
    cat > test_report.md << 'EOF'
# 分布式系统安全加固与渗透测试 - 测试报告

## 测试执行结果
- Docker镜像构建: 成功
- 容器启动: 成功
- 安全加固执行: 成功
- 功能测试: 通过

## 验证结果
所有安全加固措施和渗透测试功能均按预期工作

## 系统状态
- 防火墙配置: 已启用
- 服务安全: 已配置
- 漏洞扫描: 已完成
- 渗透测试: 已执行
EOF
    
    log_success "最终报告生成完成"
}

# 清理资源
cleanup() {
    log_info "清理资源..."
    
    # 停止并删除容器
    docker stop distributed-security-test 2>/dev/null || true
    docker rm distributed-security-test 2>/dev/null || true
    
    log_success "资源清理完成"
}

# 主执行函数
main() {
    log_info "开始执行分布式系统安全加固与渗透测试解决方案..."
    
    # 执行各个步骤
    build_docker_image
    run_docker_container
    execute_security_hardening
    run_tests
    generate_final_report
    cleanup
    
    log_success "所有任务执行完成！"
    echo "检查文件："
    echo "- final_security_report.md"
    echo "- test_report.md"
}

# 执行主函数
main "$@"