# Codex Safe Backup Kit (P030)

> 对应备选清单编号：**12**（面向 AI 编程工作区的白名单脱敏备份与断点续接方案）

## 简介 / Overview
针对本地 AI 编程工作区迁移与备份场景设计的白名单防泄密工具与规范：
- 仅导出安全源码与脱敏文档，自动跳过 `.env`、私钥、数据库、媒体大文件与机器绑定配置；
- 内置正则脱敏过滤器，防止 API Key、GitHub Token 或私钥误入备份；
- 配套 `docs/SAFE_CODEX_BACKUP.md` 与 `docs/CONTINUE_IN_CODEX.md` 交接规范（注：原私有仓库中的个人项目快照与历史会话已 100% 剔除，绝不随本工具公开）。

## 快速开始
```bash
python scripts/safe_backup.py --source /path/to/project --target /path/to/clean-backup
```
