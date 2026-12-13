---
name: latex-authoring
description: "把已有稿件迁入 LaTeX，产出可编译、可维护、可复现的完整源码（主文件+子文件+.bib+图片资源），交付源码、编译说明与待人工确认清单；不改公式含义、不改数据数值、不丢引用、模板必填项须满足。用户要求把稿件转成 LaTeX、撰写或修改 LaTeX 源码、编译论文或排查 LaTeX 报错时使用；润色正文语言归 academic-polish，撰写引言或方法内容归对应技能，不触发本技能。"
---

# LaTeX 写作与编译

把已有稿件迁入 LaTeX，产出可编译、可维护、可复现的源码。不把 PDF 截图或无法编译的片段当结果。

## 触发与不触发

触发：用户要求把稿件转成/迁入 LaTeX、撰写或修改 LaTeX 源码、编译论文、排查 LaTeX 报错。

不触发：
- 润色正文语言、改顺句子 → `academic-polish`
- 撰写引言/方法等文字内容 → `introduction-writing` / `methods-writing`
- 在非 LaTeX 稿件里管理引用 → `citation-management`
- 翻译论文 → `paper-translation`

## 红线（不可越界）

1. 不改公式含义：转写符号、上下标、运算符不改变原意；修编译错误只改语法不改内容。
2. 不改数据数值：表格、正文、图表中的数值与原文一致，不四舍五入、不换算。
3. 不丢引用：交叉引用与参考文献完整对应；.bib 条目不遗漏、不改写。
4. 模板必填项须满足：作者、单位、摘要、关键词、通讯作者、基金等按模板要求填齐；缺失标待确认。

## 工作流程

1. 读取材料：原稿件（Word/Markdown/玻尔文档/PDF）、模板、参考文献（.bib 或原文）。
2. 确定编译环境：引擎（pdflatex/xelatex/lualatex）、TeX 发行版、biber/bibtex、字体与宏包（见 [reproducibility.md](references/reproducibility.md)）。
3. 拆分结构：主文件 + \input/\include 子文件 + .bib + 图片资源。
4. 迁移内容：正文、公式、表格、图表、交叉引用、参考文献、模板必填项（见 [migration.md](references/migration.md)）。
5. 编译排错：按轮次编译，读 .log 定位报错行号与根因，修复直到通过（见 [compiling.md](references/compiling.md)）。
6. 整理可维护源码：结构、命名、注释清晰，不硬编码绝对路径（见 [deliverable.md](references/deliverable.md)）。
7. 交付（见「交付格式」）。

## 交付格式

1. 完整 LaTeX 源码：主文件 + 子文件 + .bib + 图片资源，可编辑、可维护。
2. 编译说明：引擎、TeX 发行版、宏包与字体版本、编译命令与轮次。
3. 待人工确认清单：模板必填项缺失、数值/公式存疑、引用元数据缺失、宏包/字体版本不确定等。

## 异常处理

- 编译报错：读 .log，定位文件与行号、根因；修语法不改内容；无法确认的标待确认。
- 宏包冲突：调整加载顺序或替换等价宏包，不删必要功能；仍冲突时记录并说明影响。
- 公式溢出：换行/局部缩小字号/改用 align 等，不改公式含义；超出页宽也标出。
- 表格超宽：用 tabularx/resizebox/列宽调整，不丢列不压字；数值不变。
- 引用未收敛：查 \cite/\ref/\label 对应、biber/bibtex 轮次与 .bib 条目；补跑所需轮次直到无 undefined 提示。
