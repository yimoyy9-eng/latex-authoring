# 玻尔科学空间 · LaTeX 写作与编译 / v3.0

## 好任务

有 PDF 仍可能存在未解析引用或旧构建残留。每轮保留命令、返回码和诊断，区分能编译与内容正确。

## 好作品

将本目录放在 Agent 可读取处，加载 [SKILL.md](SKILL.md)。向 Agent 提供材料及目标，指定“使用 latex-authoring 按原任务交付可复核结果”。先按任务定位原件，按技能正文处理，调用本目录的 [run.py](run.py) 辅助复核，再按任务格式提交。脚本与示例由本项目提供，Python 3.10+，无需联网。需 PATH 中有匹配模板的 TeX Live 引擎和书目工具。本地验证用 [TinyTeX](https://github.com/rstudio/tinytex-releases/releases/tag/v2026.12.04) 的 TeX Live 2026；未打包发行版。

参数为入口、引擎（pdflatex/xelatex/lualatex）及后端（auto/none/bibtex/biber）。在新建的独立副本中构建，至多四轮 TeX。标准输出为 JSON，逐轮日志 pass-N.txt 在 directory 中。compiled 表示生成新 PDF 且末轮未命中所查诊断，仍需核对内容。partial 时先查最后一轮日志。自定义多书目工程按模板另跑。

每轮工作目录由报告 directory 给出。layout 警告单列，不等同于编译失败。保留源码，复核最终页的编号、数据与版面。执行前只提供已检查的专用工程目录，不得指向整个工作区。旧 .bbl 须先核对适用性。

### 最小调用示例（合成演示）

输入见 [main.tex](main.tex)。从本目录运行 `python run.py main.tex pdflatex auto`。请将示例复制至空目录，使用脚本绝对路径。

## 好效果

示例同时复制 demo.bib。实测正常样例跑通 pdfLaTeX、BibTeX 和两轮 pdfLaTeX，交叉引用解析。将引用目标改成不存在的标签时，即使 PDF 生成也报告 partial。未覆盖所有期刊模板。

追加带 hyperref 和残留 .aux 两种构建测试。原版均返回 partial，新版均生成可读 PDF。缺失引用和非法命令仍报告 partial。

这里只记录微型功能测试。没有组织方固定案例或基础 Agent 的本地对照，不能据此推算正式分数。复核时固定输入版本、工具和时间预算，统计错误条目、可定位条目与应处理总数，记录重跑及人工处理成本。更换语料时保留原始 ID 和版本，更新示例副本并重跑，逐条记录误报与漏报。程序异常时检查输入键、路径和编码，按 SKILL.md 人工复核受影响的部分。

## 仓库版本

根目录为第三版参赛文件。references/ 保留旧版参考资料，第三版运行无需加载。
