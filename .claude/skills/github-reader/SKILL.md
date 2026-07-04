---
name: github-reader
description: 读取和分析 GitHub 仓库代码、文档、Issues 和 PRs
---

# GitHub Reader

读取和分析 GitHub 上的仓库内容。支持：
- 读取仓库文件结构
- 查看具体文件内容
- 分析 README 和文档
- 查看 Issues 和 PRs

## 使用方式

用户输入 `/github-reader <GitHub URL>` 即可读取对应内容。

例如：
- `/github-reader https://github.com/kleinlee/DH_live` — 查看仓库结构和 README
- `/github-reader https://github.com/kleinlee/DH_live/blob/main/README.md` — 查看具体文件
- `/github-reader https://github.com/user/repo/tree/main/src` — 查看目录结构

## 实现

使用 WebFetch 读取 GitHub 页面，并将 HTML 转换为 markdown 进行分析。
对于代码文件，使用 `https://raw.githubusercontent.com/` 原始文件链接获取纯文本。
