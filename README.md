# MTProxy for Windows

在 Windows 上原生运行 Telegram MTProto 代理。基于 [alexbers/mtprotoproxy](https://github.com/alexbers/mtprotoproxy)（MIT），由 GitHub Actions 自动构建 Windows 发布包。

## 特性

- FakeTLS（`ee` 前缀 secret，伪装成访问 `TLS_DOMAIN` 的 HTTPS）
- 混淆模式（`dd` 前缀 secret）与传统明文 secret
- 多用户：`USERS` 每个用户独立 secret，支持单人连接数 / 流量配额 / 到期时间
- 广告 tag（`AD_TAG`，来自 @MTProxybot）
- Prometheus 指标（`METRICS_PORT`）
- 单文件 exe（PyInstaller），目标机无需安装 Python

## 下载与部署

从 Releases 下载 `mtproxy-windows.zip`，解压到任意目录（例如 `C:\\mtproxy`）。

1. 复制 `config.example.py` 为 `config.py`，修改 `PORT`、`USERS`、`TLS_DOMAIN`，可选 `AD_TAG`。
   生成 secret：`python -c "import secrets; print(secrets.token_hex(16))"`
2. 双击 `start.cmd`（有 exe 用 exe，否则用 `python mtprotoproxy.py`）。
3. 启动日志会打印 `tg://proxy?...` 链接，复制到 Telegram 打开即可。

## 开机自启 / 卸载

管理员 PowerShell：

```powershell
powershell -ExecutionPolicy Bypass -File .\install-task.ps1
powershell -ExecutionPolicy Bypass -File .\uninstall-task.ps1
```

注册为计划任务（SYSTEM，开机启动）。

## 防火墙

```powershell
New-NetFirewallRule -DisplayName "MTProxy" -Direction Inbound -Protocol TCP -LocalPort 443 -Action Allow
```

## 验证

```powershell
netstat -ano | findstr :443
```

## 构建

`.github/workflows/build.yml` 在 `windows-latest` 上执行：语法检查 → 源码冒烟测试（随机端口启动并验证监听与 tg:// 链接）→ PyInstaller 打包 → exe 冒烟测试 → 打包 zip → 上传 artifact；推 `v*` tag 时自动创建 Release。

## 许可

`mtprotoproxy.py`：MIT，Copyright (c) 2018 Alexander Bersenev（见 LICENSE）。
