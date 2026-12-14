# ClickMend

**教程说点「导出」，你眼前却找不到这个按钮。**

把旧教程和当前截图交给 Codex 或 Claude Code。ClickMend 会圈出下一步，解释界面里明确写出的权限或版本限制。看不清时，它会告诉你还缺哪一张图。

[**在线交互演示**](https://antares-ethan.github.io/clickmend/zh/) · [离线 HTML](https://github.com/antares-ethan/clickmend/releases/download/v0.1.0/clickmend-demo-zh.html) · [安装包](https://github.com/antares-ethan/clickmend/releases/download/v0.1.0/clickmend-0.1.0.zip) · [12 组验证记录](eval/) · [English](README.md)

![拖动对照旧版与新版报表，找到 Download CSV。权限受限或截图不完整时不画箭头。](docs/clickmend-zh.gif)

## 先体验

一键打开[**在线交互演示**](https://antares-ethan.github.io/clickmend/zh/)（[英文版](https://antares-ethan.github.io/clickmend/)），也可以下载[离线 HTML 文件](https://github.com/antares-ethan/clickmend/releases/download/v0.1.0/clickmend-demo-zh.html)在本地打开。点「对照」后左右拖动，再切换到「权限受限」或「还缺一条线索」。演示用的是自制界面和预设判断，无需安装或登录，支持放大查看与导出标注 PNG。

## 安装

在终端执行下面的命令，然后选择 Codex 或 Claude Code。

```sh
npx skills add antares-ethan/clickmend --skill clickmend
```

看图判断由已有的多模态助手完成，不需要单买 API。生成 PNG 和离线报告需要助手能调用 Python 3.9+ 与 Pillow 10.4+，可在当前 Python 环境中执行 `python3 -m pip install "Pillow>=10.4"`。系统限制全局安装时请使用虚拟环境，把解释器路径告诉助手。Windows 可将 `python3` 换成 `py`。

也可以下载 [ZIP](https://github.com/antares-ethan/clickmend/releases/download/v0.1.0/clickmend-0.1.0.zip)，解压后保留整个 `clickmend` 文件夹，放到下表所示的位置。已有同名目录请先备份。需要卸载时只移走安装的这一个目录。

| 宿主 | 个人目录 | 项目内目录 |
| --- | --- | --- |
| Codex | `~/.agents/skills/clickmend` | `.agents/skills/clickmend` |
| Claude Code | `~/.claude/skills/clickmend` | `.claude/skills/clickmend` |

## 怎么用

新开会话，附上旧教程与当前截图，或者直接粘贴旧步骤。要导出完整文件，提供本地截图路径最方便。

```text
$clickmend 教程说点图表下面的 Export CSV。请看 guide.png 和 current.png，现在要点哪里？
```

Claude Code 里把开头换成 `/clickmend`。可用这两张图试跑：[旧教程](skills/clickmend/assets/demo/before.png) 和 [新版界面](skills/clickmend/assets/demo/now.png)。

- **原位置换了**，圈出当前能确认的控件，保留原始按钮文字。
- **权限受限**，引用界面给出的具体限制。单纯变灰无法证明权限不足。
- **功能已移除**，列出对应版本或公告。只在材料支持时说明替代办法。
- **证据不足**，只问一个能帮助区分原因的问题。
- **原教程仍适用**，指出原控件，无需改写路径。

结果包括可直接粘贴的 `step.md` 和可离线打开的 `index.html`，有明确目标时另附 `marked.png`。工具会检查截图指纹与坐标范围，语义判断与标注位置仍需看图核对。它不会代替你点击或修改设置。

## 实测和边界

我们按 12 条公开资料重建了 12 组截图，分别让普通助手和启用 Skill 的助手看图。两组都识别了所有案例的大致情况。在 3 组证据不足的案例里，普通助手有 2 次给出了图外路径，ClickMend 都先要求补充信息，多问了 1 次。3 张带标注的图都指中了对应的行。样本很小，无法推断在其他产品中的准确率。[查看题目、答案和复现方式](eval/)。

渲染脚本完全本地运行。宿主 AI 仍可能使用云端模型并消耗原有额度。**上传前先遮挡密钥、账号和私人信息**。HTML 包含整张截图，分享前请复查。只发文字也可以完成纠错。

## 本地试跑

```sh
git clone --depth 1 --branch v0.1.0 https://github.com/antares-ethan/clickmend.git
cd clickmend
python3 -m pip install -r requirements.txt
python3 skills/clickmend/scripts/clickmend.py demo --lang zh --out example
```

打开 `example/index.html`。也可以用 `python3 install.py codex` 安装到个人目录，参数可换成 `claude` 或 `both`。若只安装到某个项目，在目标目录下通过绝对路径调用安装脚本，加上 `--project`。安装器拒绝覆盖已有 Skill。

[渲染协议](skills/clickmend/references/render.md) · [文件校验值](https://github.com/antares-ethan/clickmend/releases/download/v0.1.0/SHA256SUMS) · [MIT 许可证](LICENSE)
