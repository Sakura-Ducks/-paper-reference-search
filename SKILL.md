---
name: paper-reference-search
description: "Use this skill whenever the user needs to search, verify, or manage academic references for papers/theses. This includes: literature review and search via WebSearch, reference authenticity verification via DOI/CNKI/ISBN, citation marker insertion into .docx files, and rendering reference tables as publication-quality PNG images with multi-dimensional color coding (language, document type, score gradients, cold/warm row alternation). Triggers: 文献, 参考文献, reference, citation, 论文, thesis, 引用, 验证, verify, 文献搜索, 文献验证, 引用位置图, 文献验证报告, table PNG, 表格渲染, 参考文献格式, GB/T 7714, 配色. Do NOT use for general web search, general image generation, or non-academic document tasks."
---

# 论文参考文献搜寻与插入 Skill

## 触发条件
用户请求为论文添加/替换/修改参考文献时启用。

---

## 1. 工具链（必须严格遵守）

### 1.1 Docx 编辑
```
# 解包
py "C:\Users\YangShukai\.claude\skills\docx\scripts\office\unpack.py" <论文.docx> <unpacked_dir>

# 编辑正文
直接 Edit <unpacked_dir>/word/document.xml

# 打包
py "C:\Users\YangShukai\.claude\skills\docx\scripts\office\pack.py" <unpacked_dir> <输出.docx> --original <原论文.docx> --validate false
```
- **禁止**手动 ZIP 打包，必须用 skill 工具链
- `--validate false`：跳过可能因 GBK locale 报编码错误的验证器
- 中文文件名输出偶有乱码但一般能正常工作

### 1.2 XML 编辑注意事项
- unpack.py 会 pretty-print + 合并相邻 runs，XML 行号每次都不同
- **每次编辑前必须重新 Grep 搜索**目标文本位置
- 引用标记 `[N]` 直接追加到 `<w:t>` 文本节点末尾
- 参考文献条目用完整 `<w:p>` 段落，模仿已有条目格式（paraId 用唯一值）

---

## 2. 文献格式：GB/T 7714

### 期刊论文 [J]
```
[N] 作者. 文章标题[J]. 期刊名, 年份, 卷(期): 页码.
```
- 英文：作者姓在前名缩写，标题首字母大写
- 中文：保留原标点，期刊名用书名号可省略

### 书籍 [M]
```
[N] 作者. 书名[M]. 版本. 出版地: 出版社, 年份.
```

### 标准 [S]
```
[N] 标准发布机构. 标准编号 标准名称[S]. 出版地: 出版社, 年份.
```

### 正文引用
- 句末加 `[N]`，多篇用 `[1,3]` 或 `[1-3]`
- 方括号直接追加到 `<w:t>` 文本节点中

---

## 3. 文献搜索工作流

### 3.1 搜索策略
- **时间范围（CRITICAL）**：每次搜索前**必须先用 WebSearch 确认当前年份**，然后取**近5-8年**作为搜索范围
  - 例：当前为2026年 → 期刊论文搜索 2019-2026（8年窗口），优先 2021-2026（近5年）
  - 书籍和标准不受时间限制
  - 综述类论文可适当放宽至近10年
- **英文**：用 Google Scholar / 学术数据库关键词，优先 MDPI/Elsevier/Springer 等开源期刊
- **中文**：用知网/万方/维普关键词，优先北大核心期刊
- **优先搜索综述类论文**（Review），覆盖范围广、易匹配章节

### 3.2 搜索后必须验证
**每篇文献必须逐条 WebSearch 验证**：
1. 确认 DOI 可查
2. 确认期刊名称、卷期号正确
3. 确认第一作者姓名拼写正确
4. 确认出版年份在声称范围内

### 3.3 相关性评估
- 文献主题必须与论文引用位置的实际内容匹配
- 评分标准（满分10）：9+ 直接相关，7-8 间接支撑，<7 不采用
- 在正文中融入文献的实际研究内容论述，不能只加 `[N]` 标记

---

## 4. 文献数量与比例（默认配置，用户无明确要求时照此执行）

### 默认配置（25篇）
| 类型 | 数量 | 说明 |
|------|------|------|
| 英文期刊 | 5篇 | 期刊论文[J] |
| 英文书籍 | 1篇 | 选相关性最高的1本参与替换，余2本备选 |
| 中文期刊 | 15篇 | 期刊论文[J] |
| 中文书籍 | 3篇 (12%) | 保留约20%书籍[M]，选手册/工具书类 |
| 中文标准 | 1篇 | 标准[S] |

> **此为默认比例**。用户明确指定其他比例时以用户要求为准；用户未提比例要求时严格按此执行。

### 英文搜索规则
- 英文文献共6篇：期刊论文[J] 5篇 + 书籍[M] 1本（取相关性最高者）
- 英文书籍同时搜索1-3本，按相关性排序，默认取第1本加入，其余作为备选替换池
- 当某篇英文期刊论文验证失败或相关性不足时，从备选池中递补

---

## 5. 引用位置分配

| 章节 | 文献数 | 特点 |
|------|--------|------|
| 第1章 绪论 | 10篇 | 英文5+中文5，综述为主 |
| 第2章 模型设计 | 3篇 | 材料+标准 |
| 第3章 注塑机选择 | 3篇 | 工艺+手册 |
| 第4章 模具设计 | 5篇 | 含1英文 |
| 第5章 仿真加工 | 3篇 | CAM+仿真 |
| 第6章 结论 | 1篇 | 英文展望 |

---

## 6. 输出物

| 文件 | 格式 | 内容 |
|------|------|------|
| `初稿 - 已引用.docx` | docx | 修改后的完整论文 |
| `引用位置图.png` | PNG | 编号/章节/摘要/语种/类别 + **引用具体位置**（精确到段落或句子） |
| `文献验证报告.png` | PNG | 每篇文献真实性验证结果+相关性评分+文献类别 |
| `参考文献.txt` | TXT | 25条完整GB/T 7714条目，按编号排序 |

### 6.1 引用位置图 · Markdown 表格模板

先按以下列结构生成 `引用位置图.md`，再渲染为 PNG：

```
# 论文参考文献引用位置图

| 编号 | 章节 | 引用具体位置 | 关键内容摘要 | 语种 | 文献类别 |
|------|------|-------------|-------------|------|---------|
| [1] | 第1章 绪论 | 第3段"注塑模具设计..." | 综述注塑模具CAD/CAE/CAM集成技术 | 英文 | 期刊论文[J] |
| [2] | 第1章 绪论 | 第4段"随着制造业..." | 模具工业4.0与智能制造发展趋势 | 中文 | 期刊论文[J] |
| ... | ... | ... | ... | ... | ... |
```

- **引用具体位置**：精确到段落，标注段落起始关键词
- **关键内容摘要**：15字以内概括文献核心内容
- **文献类别**：期刊论文[J] / 书籍[M] / 国家标准[S]

### 6.2 文献验证报告 · Markdown 表格模板

```
# 论文参考文献验证报告

| 编号 | 第一作者 | 文献标题(简) | 发表年份 | DOI/来源验证 | 相关性评分 | 文献类别 |
|------|---------|------------|---------|-------------|-----------|---------|
| [1] | Smith J | CAD/CAE/CAM integration... | 2022 | doi.org/10.xxx ✓ | 9/10 | 期刊论文[J] |
| [2] | 张伟 | 注塑模具设计优化研究 | 2021 | 知网检索 ✓ | 8/10 | 期刊论文[J] |
| ... | ... | ... | ... | ... | ... | ... |
```

- **DOI/来源验证**：标注验证方式（DOI / 知网 / 万方 / Google Scholar），✓ 表示验证通过
- **相关性评分**：满分10分，9+直接相关，7-8间接支撑

### 6.3 PNG 生图流程

两个 PNG 均采用 **weasyprint 方案**（与降重报告 PNG 相同）：

1. **生成 MD 文件**：按上述模板整理文献数据，写入 `.md` 文件
2. **配置脚本**：修改 `render-ref-png-template.py` 中的 `MD_PATH`、`PNG_PATH`、`TITLE`
3. **运行渲染**：`python render-ref-png-template.py`
4. **验证输出**：检查 PNG 尺寸和清晰度，确认中文正常显示

> 脚本模板路径：`skills/scripts/render-ref-png-template.py`
> 依赖：`markdown`, `weasyprint`, `pymupdf`, `Pillow` + GTK3 Runtime（Windows）

---

## 7. 常见问题与解决方案

| 问题 | 原因 | 解决 |
|------|------|------|
| pack.py 报 PermissionError | 中文文件名编码问题 | 先用英文输出再手动重命名 |
| 验证器 GBK 编码错误 | Windows locale 为 GBK | 加 `--validate false` |
| Edit 工具匹配失败 | XML 中 rsidR 等属性不同 | 用 Grep 搜实际文本内容后重新构造匹配串 |
| 英文文献不足 | 搜索范围太窄 | 放宽至近5-8年，加入综述类论文 |
| 正文只有标记无内容 | 简单加 `[N]` 不算引用 | 必须融入文献实际研究内容论述 |
| PNG 生成失败/中文乱码 | 缺依赖或字体 | 参见第10节生图脚本的依赖安装和问题排查 |

---

## 8. 文献替换规则

当需要将书籍[M]替换为期刊论文[J]时：
1. 搜索同主题的最新期刊论文（近5-8年）
2. WebSearch 验证真实存在
3. 在 XML 中将参考文献列表条目的 `[M]` 改为 `[J]`，同时更新作者/标题/期刊/年份等全部字段
4. 正文引用标记 `[N]` 一般保持不变（编号不变）
5. 不要自动替换——先完成全部搜索和验证，再统一用脚本批量替换

---

## 9. 注意事项

- **一次只处理一篇**文献（小步快跑，避免出错）
- 每插入5-10篇后 pack 验证一次
- 参考文献列表从空段落开始，每插入一个条目替换一个空 `<w:p>` 或动态新建
- 中文文献搜索优先"塑料科技""模具工业""工程塑料应用""制造技术与机床"等核心期刊
- 英文文献优先 Polymers, IJAMT, J Manuf Process, Automation 等开源期刊
- **文献替换后必须同步更新所有输出文件**：引用位置图、验证报告、参考文献txt 均需重新生成

---

## 10. PNG 生图实现

使用 WeasyPrint + PyMuPDF 工具链，直接构建 HTML（不经过 MD 转换），以获得对行色、文本色的完全控制。

### 10.1 工具链

Python 构建 HTML → `weasyprint.HTML().write_pdf()` → `fitz.Matrix(2.0,2.0).get_pixmap()` → PIL 裁剪底部空白

**页面尺寸**: CSS px → 输出 px = CSS_px × 1.5（Matrix 2.0 下）。`page_w` ≈ 目标宽 / 1.5，`page_h` 设 1800，渲染后裁剪。

**CSS 陷阱**: 花括号与 `.format()` 冲突，用 `%(key)s` 占位符。CSS 中 `%` 须转义为 `%%`。

### 10.2 CSS 配色规范

| 用途 | 色值 | 说明 |
|------|------|------|
| 表头背景 / 表头文字 | `#2D4169` / `#FFFFFF` | |
| 正文文字（中文/英文）| `#141E32` / `#007A73` | 不同色相，不能仅靠明度差 |
| 冷色行交替 | `#EBF2FF` / `#F5FBFF` | 按章节或文献类别分组 |
| 暖色行交替 | `#FFFBF5` / `#FFF5EB` | 另一组用 |
| 边框 / ✓验证 | `#D7DAE1` / `#00783C` | |
| 评分 6→10 | `#D32F2F`→`#E67E22`→`#F4B400`→`#7CB342`→`#2E7D32` | 红→橙→金→黄绿→绿渐变 |
| [M]书籍 / [S]标准 | `#8B4513` bold / `#643CB4` bold | 独立色相+加粗 |

**行色**: 按内容分组赋予冷/暖色系，组内深浅交替，组边界色系切换形成视觉分隔。
**文本色**: 不同色相区分语种，独立色相+bold区分文献类别。
**评分色**: 每个分值一个颜色，CSS 类 `score-6` 到 `score-10`，图例展示完整渐变。

### 10.3 核心渲染骨架

```python
css = """
@page { size: %(page_w)spx %(page_h)spx; margin: 0; }
body { font-family: "Microsoft YaHei", sans-serif; background: white; }
th { background-color: #2D4169; color: #FFFFFF; border: 1px solid #2D4169; }
td { color: #141E32; border: 1px solid #D7DAE1; }
tr.cool-even td { background-color: #EBF2FF; }
tr.cool-odd  td { background-color: #F5FBFF; }
tr.warm-even td { background-color: #FFFBF5; }
tr.warm-odd  td { background-color: #FFF5EB; }
.lang-en { color: #007A73; }
.type-book { color: #8B4513; font-weight: bold; }
.type-standard { color: #643CB4; font-weight: bold; }
.score-6 { color: #D32F2F; } .score-7 { color: #E67E22; }
.score-8 { color: #F4B400; } .score-9 { color: #7CB342; }
.score-10 { color: #2E7D32; }
""" % {'page_w': 1850, 'page_h': 1800}

HTML(string=f"<html><style>{css}</style><body>...表格HTML...</body></html>").write_pdf(pdf_path)
doc = fitz.open(pdf_path)
doc[0].get_pixmap(matrix=fitz.Matrix(2.0, 2.0)).save(output_name)
# 裁剪: 从底部向上扫, sum(p[:3]) < 750 的行即为内容截止线
```

### 10.4 底部图例

每张 PNG 底部必须包含 `<div class="legend">`，用色块说明行背景含义，用 `<span style="color:...">` 说明文本颜色、评分的红→绿渐变和 ✓ 验证标记。

### 10.5 依赖与常见问题

```powershell
pip install weasyprint pymupdf Pillow
winget install --id tschoonj.GTKForWindows  # Windows GTK3
```

| 问题 | 原因 | 解决 |
|------|------|------|
| PNG 正方形 | `@page { size: 900px; }` 只设一个值 | 设两个值 `size: 3200px 2000px` |
| 像素超标 | `page_h` 太大 × Matrix | page_h ≤ 3000，Matrix ≤ 2.0 |
| CSS KeyError | `format()` 解析了花括号 | 用 `%(key)s` 格式化 |
| 中文乱码 | 缺中文字体 | `font-family: "Microsoft YaHei"` |
| 列太宽 | `page_w` 太大 | 列宽总和+内边距 ≈ content_w |
| 评分色不可见 | 未按分值映射CSS类 | 检查 score-N 类与评分值的对应 |
