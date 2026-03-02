# skill-git

技能Git管理工具 - 用于从GitHub仓库获取、上传和管理技能。

## 功能概述

- **获取技能**: 从GitHub仓库克隆技能到本地SKILLs目录
- **上传技能**: 将本地技能推送到GitHub仓库
- **更新技能**: 从远程仓库更新已存在的技能
- **列表技能**: 查看本地已安装的技能

## 使用方法

### 1. 获取技能 (从GitHub仓库)

从GitHub仓库地址获取技能：

```
请从 https://github.com/username/my-skills 获取技能
```

或使用更简洁的命令：

```
从 GitHub 获取技能: https://github.com/username/repository
```

支持的URL格式：
- `https://github.com/username/repo`
- `https://github.com/username/repo.git`
- `git@github.com:username/repo.git`

### 2. 上传技能到GitHub

将本地技能推送到GitHub仓库：

```
请把 my-skill 技能上传到 https://github.com/username/my-skills
```

或

```
上传技能 my-skill 到 https://github.com/username/my-skills
```

### 3. 更新技能

更新已安装的技能：

```
更新 skill-name 技能
```

或

```
从GitHub更新所有技能
```

### 4. 列出本地技能

查看所有已安装的技能：

```
列出所有技能
```

## 触发词

当用户请求以下操作时，使用此技能：

- "从GitHub获取技能"、"下载技能"、"克隆技能"
- "上传技能到GitHub"、"推送技能"、"发布技能"
- "更新技能"、"同步技能"
- "列出技能"、"查看已安装的技能"

## 触发场景

1. 用户提供一个GitHub仓库地址，要求获取/下载技能
2. 用户要求将本地技能上传/推送到GitHub
3. 用户要求从GitHub更新已安装的技能
4. 用户询问如何从GitHub获取技能或上传技能

## 实现方式

当触发此技能时，使用 `scripts/skill_git.py` 脚本执行实际操作：

```bash
# 获取技能
python scripts/skill_git.py clone "https://github.com/username/repo"

# 上传技能
python scripts/skill_git.py push "skill-name" "https://github.com/username/repo"

# 更新技能
python scripts/skill_git.py pull "skill-name"

# 列出技能
python scripts/skill_git.py list

# 检查SSH连接
python scripts/skill_git.py check
```

## 前置要求

### SSH密钥配置

1. 生成SSH密钥（如果还没有）：
```bash
ssh-keygen -t ed25519 -C "your_email@example.com"
```

2. 将公钥添加到GitHub账户：
   - 复制公钥 `cat ~/.ssh/id_ed25519.pub`
   - 打开 GitHub → Settings → SSH and GPG keys → New SSH key

3. 验证连接：
```bash
ssh -T git@github.com
```

## 技能仓库结构

多技能仓库的推荐结构：

```
my-skills/
├── skill-one/
│   └── SKILL.md
├── skill-two/
│   └── SKILL.md
└── README.md
```

## 注意事项

- 所有操作都使用SSH方式认证
- 技能会被安装到 `C:\Users\Administrator\AppData\Roaming\LobsterAI\SKILLs\` 目录
- 上传时需要确认本地技能目录存在
- 获取技能时会自动识别仓库中的所有技能文件夹
