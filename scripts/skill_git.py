#!/usr/bin/env python3
"""
Skill Git Manager - 管理技能的Git操作

用于从GitHub获取技能、上传技能、更新技能等操作。

Usage:
    skill_git.py clone <github-url>      # 从GitHub克隆技能
    skill_git.py push <skill-name> <github-url>  # 上传技能到GitHub
    skill_git.py pull <skill-name>       # 更新已安装的技能
    skill_git.py list                    # 列出本地技能
    skill_git.py check                   # 检查SSH连接
"""

import os
import sys
import subprocess
import re
from pathlib import Path
from urllib.parse import urlparse

# 设置输出编码为UTF-8 (Windows兼容)
if sys.platform == 'win32':
    try:
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    except Exception:
        pass

# 技能根目录
SKILLS_ROOT = Path(os.environ.get(
    'SKILLS_ROOT',
    'C:/Users/Administrator/AppData/Roaming/LobsterAI/SKILLs'
))

GITHUB_HOST = 'github.com'


def run_command(cmd, cwd=None, capture=True):
    """执行shell命令"""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            cwd=cwd,
            capture_output=capture,
            text=True
        )
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return 1, '', str(e)


def parse_github_url(url):
    """
    解析GitHub URL，返回 (owner, repo) 元组

    支持格式:
    - https://github.com/username/repo
    - https://github.com/username/repo.git
    - git@github.com:username/repo.git
    - git@github.com:username/repo
    """
    url = url.strip()

    # SSH格式
    if url.startswith('git@'):
        match = re.match(r'git@github\.com:([^/]+)/(.+?)(?:\.git)?$', url)
        if match:
            return match.group(1), match.group(2)

    # HTTPS格式
    if url.startswith('http'):
        parsed = urlparse(url)
        if parsed.netloc == GITHUB_HOST:
            path = parsed.path.strip('/')
            parts = path.split('/')
            if len(parts) >= 2:
                owner = parts[0]
                repo = parts[1].replace('.git', '')
                return owner, repo

    return None, None


def check_ssh_connection():
    """检查SSH连接到GitHub是否正常"""
    print("=== Checking SSH connection to GitHub ===")
    code, stdout, stderr = run_command('ssh -T git@github.com')

    if 'successfully authenticated' in stdout.lower() or code == 1:
        # GitHub返回exit code 1但消息是成功的
        if 'successfully authenticated' in stdout.lower() or 'you can use git' in stdout.lower():
            print("[OK] SSH连接正常!")
            return True

    print(f"[ERROR] SSH连接失败: {stderr or stdout}")
    print("\n请确保:")
    print("1. 已配置SSH密钥")
    print("2. 公钥已添加到GitHub账户")
    return False


def clone_skill(github_url):
    """从GitHub仓库克隆技能"""
    print(f"[CLONE] 从 {github_url} 获取技能...")

    owner, repo = parse_github_url(github_url)
    if not owner or not repo:
        print(f"[ERROR] 无法解析GitHub URL: {github_url}")
        return False

    # 目标目录
    # 检查仓库中是否有技能文件夹
    temp_dir = SKILLS_ROOT / '.temp_clone'
    clone_url = f'git@github.com:{owner}/{repo}.git'

    # 克隆到临时目录
    print(f"[DOWNLOAD] 克隆仓库到临时目录...")
    code, stdout, stderr = run_command(
        f'git clone --depth 1 "{clone_url}" "{temp_dir}"',
        cwd=SKILLS_ROOT
    )

    if code != 0:
        print(f"[ERROR] 克隆失败: {stderr}")
        return False

    print("[OK] 克隆成功!")

    # 查找技能文件夹
    skill_dirs = []
    for item in temp_dir.iterdir():
        if item.is_dir() and (item / 'SKILL.md').exists():
            skill_dirs.append(item)

    if not skill_dirs:
        # 没有找到技能文件夹，可能整个仓库就是一个技能
        if (temp_dir / 'SKILL.md').exists():
            skill_name = repo
            target_dir = SKILLS_ROOT / skill_name

            # 如果目标目录已存在，先删除
            if target_dir.exists():
                print(f"[WARN]  技能 {skill_name} 已存在，正在更新...")
                import shutil
                shutil.rmtree(target_dir)

            # 移动到目标位置
            import shutil
            shutil.move(str(temp_dir), str(target_dir))
            print(f"[OK] 技能 '{skill_name}' 已安装到 {target_dir}")
        else:
            print("[ERROR] 仓库中未找到SKILL.md文件")
            import shutil
            shutil.rmtree(temp_dir)
            return False
    else:
        # 移动每个技能目录
        for skill_dir in skill_dirs:
            skill_name = skill_dir.name
            target_dir = SKILLS_ROOT / skill_name

            if target_dir.exists():
                print(f"[WARN]  技能 {skill_name} 已存在，正在更新...")
                import shutil
                shutil.rmtree(target_dir)

            import shutil
            shutil.move(str(skill_dir), str(target_dir))
            print(f"[OK] 技能 '{skill_name}' 已安装到 {target_dir}")

        # 清理临时目录
        import shutil
        shutil.rmtree(temp_dir)

    print("\n[DONE] 技能获取完成!")
    return True


def push_skill(skill_name, github_url):
    """将本地技能推送到GitHub仓库"""
    skill_dir = SKILLS_ROOT / skill_name

    if not skill_dir.exists():
        print(f"[ERROR] 技能目录不存在: {skill_dir}")
        return False

    if not (skill_dir / 'SKILL.md').exists():
        print(f"[ERROR] 不是有效的技能目录（缺少SKILL.md）")
        return False

    print(f"[PUSH] 上传技能 '{skill_name}' 到 {github_url}...")

    owner, repo = parse_github_url(github_url)
    if not owner or not repo:
        print(f"[ERROR] 无法解析GitHub URL: {github_url}")
        return False

    # 检查是否是git仓库
    is_git_repo = (skill_dir / '.git').exists()

    if not is_git_repo:
        # 初始化git仓库
        print("📂 初始化Git仓库...")
        code, stdout, stderr = run_command('git init', cwd=skill_dir)
        if code != 0:
            print(f"[ERROR] 初始化失败: {stderr}")
            return False

        code, stdout, stderr = run_command('git add .', cwd=skill_dir)
        if code != 0:
            print(f"[ERROR] 添加文件失败: {stderr}")
            return False

        commit_msg = f"Add skill: {skill_name}"
        code, stdout, stderr = run_command(f'git commit -m "{commit_msg}"', cwd=skill_dir)
        if code != 0:
            print(f"[ERROR] 提交失败: {stderr}")
            return False

    # 添加远程仓库
    remote_url = f'git@github.com:{owner}/{repo}.git'

    # 检查远程是否已存在
    code, stdout, stderr = run_command('git remote -v', cwd=skill_dir)
    if 'origin' not in stdout:
        code, stdout, stderr = run_command(f'git remote add origin "{remote_url}"', cwd=skill_dir)
        if code != 0:
            print(f"[ERROR] 添加远程仓库失败: {stderr}")
            return False

    # 推送到远程
    print("[PUSH] 推送到GitHub...")
    code, stdout, stderr = run_command('git push -u origin main', cwd=skill_dir)

    # 如果main分支不存在，尝试master
    if code != 0:
        code, stdout, stderr = run_command('git push -u origin master', cwd=skill_dir)

    if code != 0:
        print(f"[ERROR] 推送失败: {stderr}")
        return False

    print("[OK] 推送成功!")
    print(f"\n[DONE] 技能 '{skill_name}' 已上传到 https://github.com/{owner}/{repo}")
    return True


def pull_skill(skill_name):
    """从GitHub更新技能"""
    skill_dir = SKILLS_ROOT / skill_name

    if not skill_dir.exists():
        print(f"[ERROR] 技能目录不存在: {skill_dir}")
        return False

    if not (skill_dir / '.git').exists():
        print(f"[ERROR] 技能不是Git仓库，无法更新")
        return False

    print(f"[UPDATE] 更新技能 '{skill_name}'...")

    code, stdout, stderr = run_command('git pull', cwd=skill_dir)

    if code != 0:
        print(f"[ERROR] 更新失败: {stderr}")
        return False

    print("[OK] 更新成功!")
    return True


def list_skills():
    """列出本地所有技能"""
    print("[LIST] 本地技能列表:\n")

    skills = []
    for item in SKILLS_ROOT.iterdir():
        if item.is_dir() and (item / 'SKILL.md').exists():
            # 读取技能名称
            skill_md = item / 'SKILL.md'
            content = skill_md.read_text(encoding='utf-8')

            # 提取标题
            title = item.name
            match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            if match:
                title = match.group(1)

            skills.append((item.name, title))

    if not skills:
        print("  (暂无技能)")
        return

    for name, title in sorted(skills):
        print(f"  • {name}")
        print(f"    {title}\n")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]

    if command == 'clone':
        if len(sys.argv) < 3:
            print("Usage: skill_git.py clone <github-url>")
            sys.exit(1)
        github_url = sys.argv[2]
        success = clone_skill(github_url)
        sys.exit(0 if success else 1)

    elif command == 'push':
        if len(sys.argv) < 4:
            print("Usage: skill_git.py push <skill-name> <github-url>")
            sys.exit(1)
        skill_name = sys.argv[2]
        github_url = sys.argv[3]
        success = push_skill(skill_name, github_url)
        sys.exit(0 if success else 1)

    elif command == 'pull':
        if len(sys.argv) < 3:
            print("Usage: skill_git.py pull <skill-name>")
            sys.exit(1)
        skill_name = sys.argv[2]
        success = pull_skill(skill_name)
        sys.exit(0 if success else 1)

    elif command == 'list':
        list_skills()
        sys.exit(0)

    elif command == 'check':
        success = check_ssh_connection()
        sys.exit(0 if success else 1)

    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == '__main__':
    main()
