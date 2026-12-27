# TempRoot 自动上报服务器版

适用于用户自己的免费 Linux 服务器（VPS/云主机），替代 Cloudflare Worker。
纯 Python 标准库，无第三方依赖。

## 部署

1. 把 `report_server.py` 放到服务器 `/opt/temp-root-report/`。
2. 创建 `/etc/temp-root-report.env`（权限 600）：
   ```
   PORT=8787
   GITHUB_REPO=crongkun7-ai/temp-root-coverage
   GITHUB_TOKEN=<只限该仓库 Issues 读写权限的 fine-grained token>
   ```
3. 把 `temp-root-report.service` 放到 `/etc/systemd/system/`，
   执行 `systemctl daemon-reload && systemctl enable --now temp-root-report`。
4. 用域名 + HTTPS 反向代理到 127.0.0.1:8787（Caddy/Nginx 均可），
   软件里填 `https://你的域名/report`。
   没有域名时也可先用 `http://服务器IP:8787/report` 测试，
   但正式分发应使用 HTTPS，避免上报内容明文传输。
5. 验证：`curl https://你的域名/health` 返回 `{"ok": true, ...}`。

令牌只存在服务器环境文件，不要发聊天、不要写进仓库或 APK。
