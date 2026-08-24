# image_prepare

独立的 DSH 图片附件预处理工具。它不会修改 DSH、Vision Toolkit、Provider、Profile 或 Workspace 配置，也不会覆盖或删除原图。

默认安全目标：

- 最长边不超过 1800 px
- 文件不超过 3,400,000 bytes
- 支持 JPG / JPEG / PNG / WebP
- 输出到原图同目录的 `_dsh-ready`
- 合规原图只报告 `DSH READY`，不生成无意义副本
- PNG 默认保持 PNG 和透明通道

## 安装

需要 Python 3.10+ 与 Pillow：

```bash
python -m pip install -r requirements.txt
```

## 单文件

```bash
python image_prepare.py "./samples/photo.jpg"
```

只检测：

```bash
python image_prepare.py "./samples/photo.jpg" --dry-run
```

## 文件夹批处理

默认只处理明确指定文件夹的当前层，并在处理前报告文件数量：

```bash
python image_prepare.py "./samples"
```

只有明确需要时才递归：

```bash
python image_prepare.py "./samples" --recursive
```

PNG 不会自动转 JPG。只有用户明确允许时才使用：

```bash
python image_prepare.py "./samples/image.png" --png-to-jpg
```

## 安全行为

- 原文件使用 SHA-256、大小与时间戳做处理前后校验。
- 输出文件永不覆盖；同名时使用 `-2`、`-3` 后缀。
- 图片损坏、格式不符或无法完整解码时只报告，不尝试修复。
- JPEG 从 Quality 95 开始，只有超过安全大小才逐级降低。
- PNG 使用无损优化并保留透明通道。
- 输出会重新打开并检查格式、尺寸、宽高比、大小与自动质量指标。
