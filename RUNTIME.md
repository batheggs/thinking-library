# 找不到 Python 时，由 Agent 处理

只读工作流和知识库不需要 Python。接入本地个人记忆需要 **Python 3.9 或更高版本**，只用标准库。请在用户自己的设备上完成下列检查，找到可用解释器就转到第 3 步。

## 1. 先查已有环境

依次试可信的 `python`、`python3`、Windows 的 `py -3` 和编辑器自带的持久解释器。Windows 探测时只在子进程设 `PYTHON_MANAGER_AUTOMATIC_INSTALL=0`，防止[启动器自动安装](https://docs.python.org/3/using/windows.html#python-install-manager)。将候选命令放在下面这行的开头替换 `python`。

```sh
python -I -B -c "import sys; print(sys.version.split()[0], sys.executable); sys.exit(sys.version_info < (3, 9))"
```

要求退出码为 0，并用输出的绝对路径再试一次。跳过商店占位、临时目录和随项目删除的环境。已有 uv 时，用 `uv python find --offline --managed-python ">=3.9"` 查已安装的独立版本，同样验证。

## 2. 确实缺少时，在已有授权内补齐

仅在用户允许下载安装、来源可信且可按当前用户安装时继续。不要提权、关闭保护、代签协议或执行网络脚本。

- **已有 [uv](https://docs.astral.sh/uv/reference/cli/#uv-python-install)**。在仓库外使用可信默认源或组织批准的源，运行 `uv python install --no-bin --no-registry 3.12`。用 `uv python find --offline --managed-python 3.12` 取得持久路径。无需改系统 PATH。
- **没有 uv**。用本机可信包管理器的用户级安装。Windows 可先用 `winget show --id Python.Python.3.13 --exact --source winget` 核对发布者和 python.org 下载地址，再用 [WinGet](https://learn.microsoft.com/windows/package-manager/winget/install) 运行 `winget install --id Python.Python.3.13 --exact --source winget --scope user`。

安装后按第 1 步验证绝对路径。缺少授权、无法安装或无法持久运行时，直接读取[工作流](superpowers-clarity/SKILL.md)和[知识索引](superpowers-clarity/knowledge/index.md)，说明“当前可使用工作流和知识库，个人记忆尚未启用”。不要让用户自行排查。

## 3. 用确认过的路径继续

回到[接入说明](SETUP.md)，把命令开头的 `python` 替换成已验证的绝对路径。PowerShell 用 `& "解释器完整路径"` 调用。执行匹配当前助手的接入和复验，确认新进程也能按该路径启动。按实际结果区分本地检查通过和助手已自动加载。
