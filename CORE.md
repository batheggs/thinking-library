# 已有记忆系统时，怎样接入公共能力

普通接入和日常更新走[接入说明](SETUP.md)。只有需要沿用已有存储的助手才走下面这条路径。整个过程保留原有权限、项目边界、暂停设置、审批和本地笔记。

## 选版本

在独立的公开工作区核对来源和差异。运行前检查将执行的脚本及引用的模块，单独审查新增指令。清单只能检查文件一致性，不能替你判断内容是否可信。用 Python 3.9 或更新版本执行，目录参数选一个全新、独立的本机绝对路径。

```text
python -I -B library.py preview --home <目录>
python -I -B library.py install --home <目录> --accept <本次预览的target>
python -I -B library.py status --home <目录>
python -I -B library.py rollback --home <目录> --accept <上个版本的manifest>
```

预览只列差异。完成审核并在临时环境测试后才安装。安装只保存版本和切换 `active.json`，不会改助手设置、创建个人笔记或自动追随新版本。由现有助手入口读取 `current.release`，定位 `releases/<版本>/superpowers-clarity/`。第一次安装没有上一版。以后由 `status` 的 `previous` 取得回退目标，回退后重新验证。

## 按需调用

- 在选定版本中运行 `python -I -S -B catalog.py --list`。判断、认知指南、方法和知识卡各有独立 ID。`--get judgment:using-superpowers` 只取一个条目，`--goal 图解 过程` 按目的选取最多三张卡。
- 只给本次查询加 `--extension <本地目录> --get extension:example` 可读取目录内的 `example.md`。文件须有一级标题，文件名用小写字母开头，可加数字和短横线。重名、链接和其他类型会被拒绝。移除参数就停用。扩展内容仅供参考，不授予权限。
- 已有存储只接入需要的[记忆判断函数](superpowers-clarity/memory/policy.py)。宿主先检查授权范围，再按需传状态、日期或匹配编号。宿主负责持久化和所有写入审查。代码变更需重新审核。接入异常时保留原服务，不自动换用另一套个人库。

## 修改与验证

通用改进在公开工作区独立撰写，使用合成样例。禁止导入个人笔记、工作记录、路径和历史。在本地对照旧版和候选版本，核实项目隔离、拒绝条件、回退和原数据保留。

知识卡的单字段建议可用 `python -I -B improve.py propose card:cue 可试做法 "一句通用建议。"` 生成。把同一份 UTF-8 JSON 从标准输入依次传给 `improve.py preview` 和经人工审核后的 `improve.py apply --accept <digest>`。摘要绑定本次修改，不能证明内容适合公开。工具只改本地公开副本，不会发布。其他模块按代码或文档变更单独审核。

发布前检查 Git 跟踪范围，使用 `python -I -B superpowers-clarity/integrity.py --build` 重建清单。运行 `check.py`、`check_setup.py`、`check_catalog.py`、`check_policy.py`、`check_improve.py` 和 `check_exchange.py`。最后一项需要 Git，用两个临时账户模拟双方更新和单方回退。它不验证真实聊天客户端是否加载了新规则。
