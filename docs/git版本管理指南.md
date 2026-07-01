# Git 版本管理指南

> 从 0 开始用 Git 管理项目：保存、查看、更新。  
> 结合 `resume-agent` 项目的实际操作整理。

---

## 一、先搞清楚三个概念

| 概念 | 是什么 | 类比 |
|------|--------|------|
| **工作区** | 你正在改的文件 | 桌上的草稿 |
| **暂存区** | `git add` 之后 | 装进信封、还没寄 |
| **版本库** | `git commit` 之后 | 存档点，可随时回看 |

```text
改文件 → git add → git commit → 保存了一个版本
```

**标签（tag）** 是给某个 commit 起的名字，如 `v0.1`，方便以后找到某个里程碑版本。  
**标签必须打在 commit 上**——没有 commit，标签打不上。

---

## 二、从零开始：第一次保存

### 1. 初始化仓库

在项目根目录执行：

```powershell
cd "D:\agent项目\resume-agent"
git init
```

出现 `.git` 文件夹，项目变成 Git 仓库。

### 2. 配置 `.gitignore`（重要）

把**不该提交**的文件写进去，例如：

```gitignore
.env          # API Key，绝不能提交
venv/
__pycache__/
```

### 3. 第一次提交

```powershell
git status              # 看哪些文件还没纳入版本管理
git add .               # 把要保存的文件放进暂存区
git status              # 确认 .env 不在列表里
git commit -m "完成简历分析 Agent 基础逻辑"
```

到这里 = **保存了第一个版本**。

### 4. 打标签（可选，推荐）

```powershell
git tag -a v0.1 -m "Day4: agent 循环跑通"
```

---

## 三、日常开发：更新并保存新版本

每次改完代码，重复下面几步：

```powershell
git status                    # 看改了什么
git diff                      # 看具体改动内容（可选）
git add .                     # 或 git add src/agent.py 只加某个文件
git commit -m "说明这次改了什么"
```

需要里程碑时，再打标签：

```powershell
git tag -a v0.2 -m "Day5: 命令行分析跑通"
```

### 提交说明怎么写

写**为什么改**，不必罗列每个文件名：

- ✅ 好：`修复 agent 工具调用时 messages 参数拼写错误`
- ❌ 差：`update`

---

## 四、查看版本：常用命令

### 看当前状态

```powershell
git status
```

| 显示 | 含义 |
|------|------|
| `nothing to commit, working tree clean` | 所有改动都已提交，很干净 |
| `modified: src/agent.py` | 有文件改了，还没 commit |
| `Untracked files` | 新文件，Git 还没跟踪 |

### 看提交历史

```powershell
git log --oneline
```

示例输出：

```text
36f7540 (HEAD -> master, tag: v0.1) 完成简历分析 Agent 基础逻辑...
```

- `HEAD`：当前所在版本
- `tag: v0.1`：这个提交打了 v0.1 标签

### 看所有标签

```powershell
git tag -l
```

### 看某个标签 / 提交的详情

```powershell
git show v0.1
```

会进入**分页器**，最后一行出现 `:` 表示在等你操作：

| 按键 | 作用 |
|------|------|
| **`q`** | **退出**（最常用） |
| 空格 | 向下翻一页 |
| 回车 | 向下翻一行 |

不想看大段 diff，可以用：

```powershell
git show v0.1 --stat        # 只看改了哪些文件
git show v0.1 --no-patch    # 只看提交说明，不看代码 diff
```

### 看某次提交改了什么

```powershell
git diff                    # 还没 add 的改动
git diff --staged           # 已经 add、还没 commit 的改动
```

---

## 五、一张图串起来

```text
【从零】
  git init
  写 .gitignore
  git add .
  git commit -m "第一个版本"
  git tag -a v0.1 -m "说明"        ← 可选

【日常改代码】
  编辑文件
  git status                       ← 看状态
  git add .
  git commit -m "第二次更新"
  git tag -a v0.2 -m "..."         ← 需要时

【查看】
  git log --oneline                ← 历史
  git tag -l                       ← 标签
  git show v0.1                    ← 详情（按 q 退出）
```

---

## 六、最小命令清单（可收藏）

```powershell
# 保存
git add .
git commit -m "说明"
git tag -a v0.x -m "里程碑说明"

# 查看
git status
git log --oneline
git tag -l
git show v0.1          # 看完按 q

# 看改动
git diff
```

---

## 七、还没用到的（以后再说）

- `git push`：把本地版本推到 GitHub（需要远程仓库）
- `git branch`：开分支做实验
- `git checkout v0.1`：切回旧版本看代码（**分离头指针**，看完要切回 `master`）

当前阶段掌握 **init → add → commit → tag → log → show** 就够用。
