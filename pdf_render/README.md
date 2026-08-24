# pdf_render

把明确指定的 PDF 页面渲染成高清 PNG，方便后续交给视觉模型分析。程序不会覆盖或删除原 PDF，也不会裁切或增强页面内容。

## 安装

需要 Python 3.10+：

```bash
python -m pip install -r requirements.txt
```

## 使用

页码从 1 开始，默认使用 300 DPI：

```bash
python pdf_render.py "./samples/document.pdf" 4
```

指定 DPI：

```bash
python pdf_render.py "./samples/document.pdf" 4 300
```

默认输出到输入 PDF 旁边的 `_pdf-rendered` 文件夹。也可明确指定输出目录：

```bash
python pdf_render.py "./samples/document.pdf" 4 300 --output-dir "./rendered"
```

程序会输出一行 JSON，包含页码、DPI、PNG 路径、尺寸、文件大小和重新打开验证结果。同名文件不会被覆盖。

## 已验证基线

- PyMuPDF 1.28.2
- 指定第 4 页
- 300 DPI
- 输出 PNG 为 4000 × 2250 px
- 输出文件可重新打开
