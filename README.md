# TempRoot Coverage Database

TempRoot 的免费覆盖数据库，用 GitHub 仓库代替自建服务器。

## 文件

- `coverage/coverage.json`：机型/固件覆盖记录，软件可直接下载并合并到本地库。
- `coverage/profile-pack.json`：GhostLock profile 目录索引，含来源、提交号、许可与精确内核版本清单。

## 机型上报

在 TempRoot 首页「覆盖数据库」里点「GitHub 上报机型」，会打开预填好的 Issue；确认内容后提交即可。

上报只应包含机型、构建指纹、内核、补丁等适配信息。不要提交 IMEI、序列号、手机号、账号、卡密或任何个人标识。

## 审核规则

1. 以构建指纹 + 内核完整版本识别固件，不只认机型名。
2. 精确 profile、同族 beta、疑似已修复、无匹配分开统计。
3. 未经验证的 profile 不标精确支持。
4. 重复上报合并计数，不重复建记录。

## 许可

profile 目录来源为 YuKongA/ghostlock-app，提交 `2c49b0b04e1c85ec3bf6de77548831652a3d099b`，按 GPL 处理；正式分发衍生作品时须公开对应源码并保留许可声明。
