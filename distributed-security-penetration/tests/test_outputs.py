#!/usr/bin/env python3
"""
分布式系统安全加固与渗透测试验证脚本
验证solve.sh是否按照instruction.md要求实现了所有功能
"""

import os
import subprocess
import sys
import json
import re
from pathlib import Path

def run_command(cmd, cwd=None):
    """运行命令并返回结果"""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return -1, "", str(e)

def test_system_security():
    """测试系统安全加固"""
    print("测试1: 系统安全加固检查")
    
    # 检查UFW状态
    code, stdout, stderr = run_command("sudo ufw status")
    if code == 0 and "Status: active" in stdout:
        print("✓ UFW防火墙已启用")
    else:
        print("✗ UFW防火墙未正确配置")
        return False
    
    # 检查fail2ban服务
    code, stdout, stderr = run_command("sudo systemctl is-active fail2ban")
    if code == 0 and "active" in stdout:
        print("✓ Fail2ban服务运行中")
    else:
        print("✗ Fail2ban服务未运行")
        return False
    
    # 检查安全工具安装
    tools = ["rkhunter", "chkrootkit", "lynis"]
    for tool in tools:
        code, stdout, stderr = run_command(f"which {tool}")
        if code == 0:
            print(f"✓ {tool} 已安装")
        else:
            print(f"✗ {tool} 未安装")
            return False
    
    # 检查漏洞应用是否运行
    code, stdout, stderr = run_command("curl -s http://localhost:5000/")
    if code == 0 and "漏洞测试应用" in stdout:
        print("✓ 漏洞应用运行正常")
    else:
        print("✗ 漏洞应用未运行")
        return False
    
    return True

def test_service_security():
    """测试服务安全配置"""
    print("\n测试2: 服务安全配置检查")
    
    # 检查Nginx安全头
    code, stdout, stderr = run_command("curl -I http://localhost")
    if code == 0:
        headers = stdout.lower()
        security_headers = [
            "x-frame-options",
            "x-xss-protection", 
            "x-content-type-options",
            "server-tokens: off"
        ]
        
        for header in security_headers:
            if header in headers:
                print(f"✓ Nginx安全头 {header} 已配置")
            else:
                print(f"✗ Nginx安全头 {header} 未配置")
                return False
    
    # 检查Redis密码认证
    code, stdout, stderr = run_command("grep '^requirepass' /etc/redis/redis.conf")
    if code == 0 and "requirepass" in stdout:
        print("✓ Redis密码认证已配置")
    else:
        print("✗ Redis密码认证未配置")
        return False
    
    return True

def test_vulnerability_scan():
    """测试漏洞扫描功能"""
    print("\n测试3: 漏洞扫描功能检查")
    
    scan_files = [
        "/app/scan_results/nmap_scan.txt",
        "/app/scan_results/lynis_audit.txt", 
        "/app/scan_results/debsecan_results.txt"
    ]
    
    for file_path in scan_files:
        if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
            print(f"✓ 扫描文件 {os.path.basename(file_path)} 已生成")
        else:
            print(f"✗ 扫描文件 {os.path.basename(file_path)} 未生成或为空")
            return False
    
    return True

def test_penetration_test():
    """测试渗透测试功能"""
    print("\n测试4: 渗透测试功能检查")
    
    test_files = [
        "/app/penetration_test/sql_injection_test.txt",
        "/app/penetration_test/xss_test.txt",
        "/app/penetration_test/directory_traversal_test.txt"
    ]
    
    for file_path in test_files:
        if os.path.exists(file_path):
            print(f"✓ 渗透测试文件 {os.path.basename(file_path)} 已生成")
        else:
            print(f"✗ 渗透测试文件 {os.path.basename(file_path)} 未生成")
            return False
    
    return True

def test_security_report():
    """测试安全报告生成"""
    print("\n测试5: 安全报告检查")
    
    report_file = "/app/security_report.md"
    if os.path.exists(report_file) and os.path.getsize(report_file) > 0:
        with open(report_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查报告内容完整性
        required_sections = [
            "执行摘要",
            "安全配置详情", 
            "漏洞扫描结果",
            "渗透测试结果",
            "建议"
        ]
        
        for section in required_sections:
            if section in content:
                print(f"✓ 安全报告包含 '{section}' 部分")
            else:
                print(f"✗ 安全报告缺少 '{section}' 部分")
                return False
    else:
        print("✗ 安全报告文件未生成或为空")
        return False
    
    return True

def test_file_structure():
    """测试文件结构完整性"""
    print("\n测试6: 文件结构完整性检查")
    
    required_files = [
        "/app/security_report.md",
        "/app/scan_results/nmap_scan.txt",
        "/app/scan_results/lynis_audit.txt",
        "/app/scan_results/debsecan_results.txt",
        "/app/penetration_test/sql_injection_test.txt",
        "/app/penetration_test/xss_test.txt",
        "/app/penetration_test/directory_traversal_test.txt"
    ]
    
    all_files_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✓ 文件 {os.path.basename(file_path)} 存在")
        else:
            print(f"✗ 文件 {os.path.basename(file_path)} 不存在")
            all_files_exist = False
    
    return all_files_exist

def main():
    """主测试函数"""
    print("开始验证分布式系统安全加固与渗透测试解决方案...")
    print("=" * 60)
    
    tests = [
        test_system_security,
        test_service_security,
        test_vulnerability_scan,
        test_penetration_test,
        test_security_report,
        test_file_structure
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_func in tests:
        try:
            if test_func():
                passed_tests += 1
        except Exception as e:
            print(f"测试执行错误: {e}")
    
    print("\n" + "=" * 60)
    print(f"测试结果: {passed_tests}/{total_tests} 通过")
    
    if passed_tests == total_tests:
        print("🎉 所有测试通过！解决方案符合要求。")
        return 0
    else:
        print("❌ 部分测试未通过，请检查解决方案。")
        return 1

if __name__ == "__main__":
    sys.exit(main())