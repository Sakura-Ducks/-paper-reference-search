# Paper Reference Search — Claude Code Skill

Search, verify, and visualize academic references for papers and theses.

## What It Does

Given a thesis (.docx), this skill:

1. **Searches** for relevant academic references via WebSearch (Google Scholar, CNKI, Wanfang)
2. **Verifies** each reference's authenticity — DOI, journal name, volume/issue, first author
3. **Inserts** citation markers `[N]` into the paper body, and full reference entries in GB/T 7714 format into the reference list
4. **Renders** two publication-quality PNG tables with multi-dimensional color coding

## Output Files

| File | Content |
|------|---------|
| `xxx_已引用.docx` | Paper with citations inserted |
| `引用位置图.png` | Citation location map — chapter, position, summary, language, type |
| `文献验证报告.png` | Verification report — DOI/CNKI proof, relevance score, reference type |
| `参考文献.txt` | Full GB/T 7714 reference list (plain text) |

## Color Scheme

### Row Colors (cold/warm dual-tone by content group)

| Group | Alternating Colors |
|-------|-------------------|
| Cool (English journals, books) | `#EBF2FF` / `#F5FBFF` |
| Warm (Chinese journals, standards) | `#FFFBF5` / `#FFF5EB` |

### Text Colors (multi-dimensional)

| Dimension | Category | Color | Hex |
|-----------|----------|-------|-----|
| Language | English | Teal green | `#007A73` |
| Language | Chinese | Blue-black | `#141E32` |
| Type | `[M]` Book | Brown bold | `#8B4513` |
| Type | `[S]` Standard | Purple bold | `#643CB4` |
| Score | 6 → 10 | Red → Orange → Gold → Lime → Green | |

### Score Gradient

| 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|
| `#D32F2F` | `#E67E22` | `#F4B400` | `#7CB342` | `#2E7D32` |

## Installation

```bash
# Dependencies
pip install weasyprint pymupdf Pillow

# Windows only: GTK3 Runtime for WeasyPrint
winget install --id tschoonj.GTKForWindows

# Place skill file
cp SKILL.md ~/.claude/skills/paper-reference-search.md
cp -r scripts/ ~/.claude/skills/scripts/
```

## Usage

Just mention any of these in Claude Code: `文献`, `参考文献`, `reference`, `论文`, `引用`, `验证`, `引用位置图`, `文献验证报告`, `GB/T 7714`

Example:
```
帮我给这篇论文搜索和验证25篇参考文献，并生成引用位置图和验证报告
```

## File Structure

```
paper-reference-search/
├── SKILL.md                       # Skill definition
├── README.md                      # This file
├── LICENSE.txt                    # License
└── scripts/
    └── render-ref-png-template.py # PNG rendering engine
```

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| PNG square aspect | `@page { size: 900px; }` single value | Use two values: `size: 3200px 2000px` |
| Pixel overflow | `page_h` too large × Matrix | `page_h ≤ 3000`, `Matrix ≤ 2.0` |
| CSS KeyError | `format()` parses CSS braces | Use `%` formatting |
| Chinese garbled | Missing CJK font | `font-family: "Microsoft YaHei"` |
| Columns too wide | `page_w` too large | Sum widths + padding ≈ `content_w` |

## License

See [LICENSE.txt](LICENSE.txt).
