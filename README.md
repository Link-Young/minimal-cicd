# minimal-cicd：最简可跑通的 CI/CD 示例项目

一个 20 行的 Flask 应用 + 一条 GitHub Actions 流水线。效果：

**push 代码 → 自动跑测试 → 测试通过 → 自动构建 Docker 镜像并发布到 GitHub 镜像仓库（GHCR）**

全程只用 GitHub 免费额度：不需要注册任何额外账号，不需要服务器，不需要信用卡。

## 一、流水线全景

```
你写代码 --git push--> GitHub 仓库
                        |
                        v  自动触发 Actions
                [ Job 1: 单元测试 ]          pip install -> pytest
                        |
                        |  测试通过才继续 (needs: test)
                        v
                [ Job 2: 构建并推送镜像 ]    docker build -> push
                        |
                        v
        ghcr.io/<你的用户名>/<仓库名>/demo:latest
        （任何机器 docker pull 下来就能运行）
```

对应到概念：

- Job 1 就是 **CI（持续集成）**：每次提交自动验证代码没坏
- Job 2 就是 **CD（持续交付）**：自动打包成标准制品（Docker 镜像）并发布出去

## 二、项目结构

```
minimal-cicd/
├── .github/
│   └── workflows/
│       └── ci-cd.yml     <- 流水线定义，本项目的主角
├── app.py                <- Flask 应用（约 20 行）
├── test_app.py           <- 单元测试（2 个用例）
├── requirements.txt      <- Python 依赖清单
├── Dockerfile            <- 打包成镜像的配方
├── .dockerignore         <- 打镜像时排除无关文件
└── .gitignore            <- git 忽略清单
```

## 三、前置准备

只需要前两项；第三项用于最后「拉镜像验证」环节。

1. 一个 GitHub 账号（github.com 免费注册）
2. 本机安装 git：终端执行 `git --version` 有输出即可
3. 本机安装 Docker（选做）：`docker --version` 有输出即可

## 四、手把手跑通（5 步，约 10 分钟）

下文命令统一以仓库名 `minimal-cicd` 为例，你换了仓库名就同步替换。

### 第 1 步：把项目推到 GitHub

1. 解压本项目，在项目根目录（能看到 `app.py` 的那层）打开终端。
2. 在 GitHub 上新建仓库：右上角 **+ → New repository**

   - Repository name 填 `minimal-cicd`（随意）
   - 选 **Public**（公共仓库 Actions 额度充足，镜像也方便拉取）
   - **不要**勾选 "Add a README"，避免和本地文件冲突
   - 点击 **Create repository**

3. 本地依次执行（把 `<你的用户名>` 换成你的）：

```bash
git init
git add .
git commit -m "init: 最简 CI/CD 示例"
git branch -M main
git remote add origin https://github.com/<你的用户名>/minimal-cicd.git
git push -u origin main
```

> 提示：首次 push 会要求登录。Windows/Mac 装的 Git 一般会弹出浏览器让你授权 GitHub，点同意即可；如果要求输入密码，那个位置要填 Personal Access Token（GitHub → Settings → Developer settings → Personal access tokens 生成），不是账号密码。

**预期结果：** 终端最后出现 `main -> main`，GitHub 仓库页面能看到全部文件。

### 第 2 步：打开 Actions 页签，看流水线自动跑

进入仓库页面，点顶部页签 **Actions**。

push 完成后几秒内就会出现一条名为 **CI/CD** 的运行记录（黄色圆点表示进行中），点进去可以看到两个 Job：

- 先执行 **单元测试**：检出代码 → 装 Python → 装依赖 → 跑 pytest
- 通过后自动执行 **构建并推送镜像**
- 点进任意 Job 可以展开查看每一步的日志，pytest 输出的 `2 passed` 就在「运行测试」步骤里

**预期结果：** 1~3 分钟后整条记录变成绿色对勾。

### 第 3 步：找到自动发布的 Docker 镜像

两个入口任选其一：

- 你的 GitHub 个人主页 → 顶部 **Packages** 页签
- 仓库首页右侧栏的 **Packages** 区域

会看到一个叫 `minimal-cicd/demo` 的镜像包，里面有 `latest` 和一长串提交哈希两个版本（哈希版本用来追溯是哪次提交构建的）。

**预期结果：** 镜像列表里出现 demo 包。以后每次 push，这里都会自动多一个新版本。

### 第 4 步：本地拉镜像运行验证（装了 Docker 再做）

```bash
# 公共仓库的镜像是公开的，直接拉取
docker pull ghcr.io/<你的用户名>/minimal-cicd/demo:latest

# 运行（宿主机 8000 -> 容器 5000；用 8000 是为了避开 macOS 上占用 5000 端口的 AirPlay）
docker run -d -p 8000:5000 --name demo ghcr.io/<你的用户名>/minimal-cicd/demo:latest

# 验证两个接口
curl http://localhost:8000/
curl http://localhost:8000/health
```

**预期结果：**

```json
{"message":"CI/CD Demo is running!"}
{"status":"ok"}
```

到这里，一条完整的 CI/CD 流水线就跑通了。

### 第 5 步：改一行代码再 push，体会「持续」

1. 修改 `app.py` 里的 `message` 字符串（比如改成 `v2 is running!`）
2. 执行：

```bash
git add .
git commit -m "v2"
git push
```

3. 回到 Actions 页签：不需要你做任何事，整条流水线**自动重跑**
4. 跑完后再执行 `docker pull ghcr.io/<你的用户名>/minimal-cicd/demo:latest`，会发现镜像已更新为 v2

这就是「持续集成/持续交付」的体感：**代码推上去的那一刻，测试、打包、发布全部自动完成**。

## 五、流水线逐行解读

核心文件 `.github/workflows/ci-cd.yml` 已带中文注释，对照下表理解关键概念：

| YAML 片段 | 作用 | 通俗理解 |
| --- | --- | --- |
| `on: push: branches: [main]` | 触发条件 | 「有人推代码到 main 分支就叫醒流水线」 |
| `jobs:` | 工序集合 | 一条流水线由多个 Job 组成，默认并行执行 |
| `needs: test` | 依赖关系 | 「先测试，通过了我才开工」——CI 与 CD 的衔接点 |
| `if: github.event_name == 'push'` | 条件执行 | 「Pull Request 只跑测试，不推镜像」 |
| `runs-on: ubuntu-latest` | 执行环境 | GitHub 免费提供的一台临时 Linux 虚拟机 |
| `steps:` + `uses:` | 步骤 | `uses` 引用官方/社区写好的标准件，`run` 执行你自己的命令 |
| `permissions: packages: write` | 权限声明 | 允许本次构建往你的镜像仓库推送 |
| `${{ secrets.GITHUB_TOKEN }}` | 内置令牌 | GitHub 每次运行自动发放的临时密码，无需手动创建 |
| `tags: ...:latest` + `:${{ github.sha }}` | 镜像版本 | `latest` 方便取用；提交哈希版本永久可追溯 |

所有 CI 工具（GitLab CI、Jenkins、Gitee Go）都有这套概念的对应物，学会一个即可迁移。

## 六、常见报错速查

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| Actions 页签没有运行记录 | workflow 文件路径不对，或没推到 main 分支 | 确认文件在 `.github/workflows/ci-cd.yml`，且已 push 到 main |
| 推送镜像的 Job 报 `permission denied` | 包权限未关联仓库 | Packages → demo → Package settings → Manage Actions access，给你的仓库加 Write 权限 |
| 本地 `docker pull` 报 `denied` | 仓库建成了 Private（镜像默认私有） | 仓库改 Public；或先 `docker login ghcr.io` 登录再拉 |
| Job 内报 `ModuleNotFoundError: flask` | 依赖没装上 | 确认 `requirements.txt` 已提交，看「安装依赖」步骤日志 |
| 首次 push 卡在要求输密码 | GitHub 已不支持账号密码推代码 | 用浏览器弹窗授权，或生成 Personal Access Token 当密码 |

## 七、本地不起 GitHub，也能先手动跑一遍（可选）

流水线里的命令在本地依次执行一遍，等于一次「人肉 CI」，也能验证项目本身没问题：

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows 用 Git Bash；PowerShell 执行 .venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -v                        # 模拟 Job 1 的测试步骤
python app.py                    # 本地启动，浏览器访问 http://127.0.0.1:5000
```

## 八、下一步练什么

1. **故意让测试挂一次**：把 `test_app.py` 里的断言改错再 push，看流水线变红、镜像不会被推送——体会 CI 如何拦住坏代码，然后改回来
2. **加部署环节**：租一台最便宜的云服务器，在 build Job 后面加一个用 `appleboy/ssh-action` 远程执行 `docker pull && docker restart` 的 Job，就是真正的自动上线
3. **加缓存**：给 `setup-python` 步骤加 `cache: pip`，对比流水线提速
4. **对照学习**：把同一套流程用 GitLab CI 再实现一遍（`.gitlab-ci.yml`），你会发现概念完全一样，只是语法不同
