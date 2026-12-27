# 自动上报接收端（Cloudflare Worker）

GitHub 本身不能让软件匿名写入 Issue；把令牌写进 APK 会被任何人提取盗用。
所以自动上报需要一个免费的 Cloudflare Worker 做中转：软件把上报 JSON
POST 到 Worker，Worker 校验后用只存在服务器 Secret 里的令牌创建 GitHub Issue，
再由仓库的 GitHub Actions 汇总进 `coverage/coverage.json`。

## 部署（免费，手机浏览器也能做）

1. 注册/登录 Cloudflare，进入 Workers & Pages，新建 Worker，名称 `temp-root-coverage`。
2. 把 `src/index.js` 的内容粘贴为 Worker 代码并部署，得到
   `https://temp-root-coverage.<你的子域>.workers.dev`。
3. 在 GitHub 新建 fine-grained personal access token：
   只选仓库 `temp-root-coverage`，权限只给 Issues: Read and write。
4. 在 Worker 的 Settings → Variables and Secrets 添加 Secret：
   `GITHUB_TOKEN` = 上一步的令牌。不要把令牌发到聊天或写进仓库。
5. 打开 `https://temp-root-coverage.<你的子域>.workers.dev/health`，
   返回 `{"ok":true,...}` 即部署成功。
6. 在 TempRoot 覆盖数据库卡里设置上报接口为
   `https://temp-root-coverage.<你的子域>.workers.dev/report`，再开启自动上报。

## 安全边界

- Worker 只接受 `temproot-device-report-v1` 格式、16 KB 以内；
- 只保留白名单字段，丢弃其他内容；
- 令牌只给单仓库 Issue 权限，泄露影响面最小，可随时撤销重建。
