# GitHub 首次推送本地仓库步骤（Windows / PowerShell）

本文档记录把本地 Git 仓库首次推送到 GitHub 的完整流程，适用于 GitHub 新手。

## 0. 本次实际操作结果

- 远端仓库：`https://github.com/jiajia-cmy/TermsSpace`
- 远端默认分支：`main`
- 本地分支：`main`（已跟踪 `origin/main`）
- 已推送提交：`7c8d3b0`（合并了远端初始化的 `43d34bd` 和本地初始化的 `be56e3a`）
- 远端文件：`AGENTS.md`、`README.md`

> 注意：远端仓库名已从 `-` 改名为 `TermsSpace`。
> 如需再次修改仓库名，见第 2.1 节；改名后要同步更新本地 `origin` 地址。

## 1. 先检查本地状态

```powershell
git status
git log --oneline -5
git remote -v
```

确认要点：

- 本地已有提交（`git log` 有输出）。
- 本地没有未提交的改动（`git status` 显示工作区干净）。
- 还没有 `origin`（`git remote -v` 为空）时，下一步再添加。

## 2. 在 GitHub 上准备

### 2.1 确认或创建仓库

登录 <https://github.com>，确认仓库地址的格式为：

```text
https://github.com/<GitHub用户名>/<仓库名>
```

本次的 GitHub 用户名为 `jiajia-cmy`，实际仓库名为 `-`。

如果要修改仓库名：

1. 打开目标仓库页面。
2. 进入 **Settings**。
3. 在 **General** 的 **Repository name** 中改成新名称。
4. 点击 **Rename**。
5. 回到本地执行：

```powershell
git remote set-url origin https://github.com/jiajia-cmy/<新仓库名>.git
```

### 2.2 生成 Personal Access Token（PAT）

**GitHub 已不支持用账号密码执行 Git 推送**，必须使用 PAT。

推荐使用 Fine-grained token：

1. 点击 GitHub 右上角头像 → **Settings**。
2. 左侧最下方进入 **Developer settings**。
3. 选择 **Personal access tokens** → **Fine-grained tokens**。
4. 点击 **Generate new token**。
5. **Repository access** 选择 **Only select repositories**，勾选目标仓库。
6. 在 **Repository permissions** 中把 **Contents** 设为 **Read and write**（`Metadata` 会自动只读）。
7. 生成后立即复制 token。

如果使用 **Tokens (classic)**，勾选 `repo` 权限即可。

安全注意：

- token 只粘贴到终端或本次会话中，**不要写入仓库文件、脚本或 Git 配置**。
- token 泄露后应立即在 GitHub 的 Tokens 页面点击 **Revoke**。
- 不要把 token 提交到 Git 历史中。

## 3. 关联远端仓库

在本地仓库根目录执行：

```powershell
git remote add origin https://github.com/jiajia-cmy/TermsSpace.git
git remote -v
```

如果已经存在 `origin`，改用：

```powershell
git remote set-url origin https://github.com/jiajia-cmy/TermsSpace.git
```

## 4. 处理分支名与远端已有提交

GitHub 新仓库默认分支通常是 `main`，而本机 Git 默认可能是 `master`。先把本地分支改名为 `main`：

```powershell
git branch -m master main
```

然后分两种情况。

### 情况 A：远端是空仓库

直接跳到第 5 节推送。

### 情况 B：远端已有初始化提交（例如自动生成的 README.md）

先拉取远端 `main`，并允许合并不相关历史：

```powershell
git fetch origin main
git merge --allow-unrelated-histories origin/main
```

如果 `README.md` 等同名文件冲突：

1. 打开冲突文件，保留需要的内容。
2. 执行：

```powershell
git add README.md
git commit
```

本次实际操作中，远端只有 `README.md`，本地只有 `AGENTS.md`，没有冲突，合并自动完成。

## 5. 推送到远端

首次推送：

```powershell
git push -u origin main
```

`-u` 会把本地 `main` 与 `origin/main` 绑定，以后直接执行 `git push` 即可。

如果系统弹出登录框，选择 **Sign in with your browser** 按提示授权即可；如果要手工输入，用户名填 GitHub 用户名，密码填 **PAT**，不是 GitHub 登录密码。

### 非交互式推送（可选）

在脚本或 CI 中，可通过临时请求头传入 token，避免交互输入：

```powershell
$token = Read-Host "GitHub Token"
$b64 = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("x-access-token:$token"))
git -c credential.helper= -c "http.extraHeader=Authorization: Basic $b64" push -u origin main
```

注意：该写法只是临时使用 token，不要把 token 写入任何文件。

## 6. 验证推送结果

本地验证：

```powershell
git status --short --branch
git log --oneline --decorate -5
git ls-remote origin
```

预期看到：

- `## main...origin/main`，没有差异。
- 提交历史中包含合并提交 `7c8d3b0`。
- `git ls-remote origin` 的 `refs/heads/main` 与本地 `HEAD` 一致。

网页验证：

1. 打开 `https://github.com/jiajia-cmy/TermsSpace`。
2. 确认分支为 `main`。
3. 确认文件列表里有 `AGENTS.md` 和 `README.md`。

## 7. 以后日常更新

```powershell
git add .
git commit -m "说明本次改动"
git push
```

## 8. 建议配图清单（截图时对照）

由于本文档在命令行环境中生成，未内嵌截图，建议自行补充以下 4 张截图：

1. **Token 权限页面**：GitHub → Settings → Developer settings → Fine-grained tokens → 仓库权限里 `Contents: Read and write`。
2. **仓库重命名页面**：仓库 Settings → General → Repository name → Rename。
3. **推送后的仓库首页**：分支 `main`，文件列表包含 `AGENTS.md`、`README.md`。
4. **提交历史页面**：能看到 `7c8d3b0 Merge remote-tracking branch 'origin/main'`。

## 9. 常见问题

- **`Permission denied` / `403`**：token 权限不足。检查 token 是否包含目标仓库的 `Contents: Read and write`。
- **`non-fast-forward`**：远端已有本地没有的提交。先 `git fetch origin main` 并合并（见第 4 节情况 B）再推送。
- **`remote origin already exists`**：改用 `git remote set-url origin <地址>`。
- **推送时要求输入密码**：输入的是 PAT，不是 GitHub 登录密码。