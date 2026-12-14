# Changelog

## v2.2.0 — 2026-12-15

- 规则集精简为 11 条，采用 v2rayN 官方「V4-绕过大陆(Whitelist)」的 8 条骨架（阻断udp443、代理 `geosite:google`、`geoip:private`、`geosite:private`、国内 DNS IP/域名、`geosite:cn`、`geoip:cn`），另保留三组官方模板没有的直连例外：微软商店及账户关键链路、证书吊销查询(CRL/OCSP)、AMD 开发者站点。
- 删除 7 条与官方模板行为一致的规则：代理-ChatGPT及Claude、代理-GitHub、代理-GitHub系域名及NuGet、代理-Google及主流海外平台、代理-测速与IP查询、直连-运营商共享地址段(100.64/10)、直连-百度网盘及百度CDN；代理-Google及AI接口 由手写域名列表改为 `geosite:google`（实测已覆盖原手写域名及 YouTube 等）。
- 微软商店及账户窄清单补充 `domain:store.microsoft.com`（回归测试发现 api.store.microsoft.com 未被覆盖）。
- 新增 `scripts/verify_routing.py` 回归脚本（84 个目标，含域名与 IP），改规则前后运行。
- 本地验证：Xray 26.11.9，84/84 目标通过；与官方模板 45 项目标对照，仅微软商店/登录/账户、CRL/OCSP、AMD 三组存在预期差异，其余行为一致。
- 前提：路由项「最终出站」保持默认 proxy；若改为 direct，需要改用保留显式代理规则的版本。

## v2.1.5 — 2026-12-14

- 移除「直连-微软及账户服务」（`geosite:microsoft` 整类直连），保留「直连-微软商店及账户关键链路」，共 18 条规则。
- 原因：整类直连把 Bing、Office、OneDrive、SharePoint、Azure、Azure DevOps、Visual Studio、Teams、Outlook 一并拉成直连，偏离官方 V4「大陆直连、其余走代理」的语义，国内直连这些服务反而更慢。原本要修的问题（登录 0x80190001、商店直连）已由窄清单覆盖。
- 微软商店目录、购买、授权、下载、登录、账户、商店 CDN 仍为 direct；Bing/Office/Azure/VS 等恢复走代理。
- 本地验证：Xray 26.11.9 配置校验通过；27 项实测全部符合：商店、登录、账户、CDN、百度走 direct，Bing、Office、Azure、VS、Teams、Outlook、OneDrive、GitHub、Google、Claude、ippure、fast.com 走 proxy。

## v2.1.4 — 2026-12-14

- 新增「代理-测速与IP查询」：`ippure.com`、`fast.com` 走 proxy，共 19 条规则。
- 原因：这两个站点用于测速和查看出口 IP，必须经过代理才能反映节点出口。
- 原有 18 条规则全部保留，无删减、无出站改动。
- 本地验证：Xray 26.11.9 配置校验通过；`ippure.com`、`fast.com`、`api.fast.com` 均走 proxy；13 项回归目标（GitHub 系、NuGet、Google、YouTube、ChatGPT、Claude 走 proxy，百度、微软账户、微软商店域名走 direct）全部符合预期。

## v2.1.3 — 2026-12-14

- 新增「直连-微软商店及账户关键链路」：商店目录/购买/授权/下载（`mp.microsoft.com`、`s-microsoft.com`、`storequality.microsoft.com`、`windowsphone.com`）、登录与账户（`login.live.com`、`login.microsoftonline.com`、`login.microsoft.com`、`login.windows.net`、`account.live.com`、`account.microsoft.com`、`aadcdn.msftauth.net`、`amcdn.msftauth.net`），以及商店图片与吊销清单所在的固定主机名（`img-prod-cms-rt-microsoft-com.akamaized.net`、`cdn.content.prod.cms.rt.microsoft.com`、`storecatalogrevocation.blob.core.windows.net`）走 direct，共 18 条规则。
- 原因：微软商店的目录、购买、授权和下载都依赖这批固定主机名，单列出来后固定为直连，不随 `geosite:microsoft` 分类的后续增删而漂移。
- 原有 17 条规则全部保留，无删减、无出站改动。
- 本地验证：Xray 26.11.9 配置校验通过；51 个微软商店/下载/账户/CDN 域名全部 direct；13 项回归目标（GitHub 系、NuGet、Google、YouTube、ChatGPT、Claude 走 proxy，百度、微软账户、商店域名走 direct）全部符合预期。
- 边界说明：规则只决定已进入内核的流量往哪走。UWP 应用若被系统拦在本地环回之外，连不到代理端口，不在规则集能作用的范围内。

## v2.1.2 — 2026-12-14

- 新增「直连-证书吊销查询(CRL/OCSP)」：`digicert.com`、`entrust.net`、`sectigo.com`、`usertrust.com`、`globalsign.com`、`comodoca.com`、`letsencrypt.org` 走 direct，共 17 条规则。
- 原因：这些 CA 的 CRL/OCSP 域名不在 `geosite:microsoft` 内，微软账户登录过程中拉取吊销列表时仍走代理，多一层可能失败的依赖。
- 原有 16 条规则全部保留，无删减、无出站改动。
- 本地验证：Xray 26.11.9 配置校验通过；新增 7 个 CRL/OCSP 目标全部 direct，微软登录、GitHub、百度等回归目标路由不变。

## v2.1.1 — 2026-12-14

- 新增「代理-GitHub系域名及NuGet」：`geosite:github`，并单列 `domain:nuget.org`，共 16 条规则。
- 原因：v2.1.0 的 `geosite:microsoft` 把 GitHub 系域名（ghcr.io、npm、nuget 等）一并带入直连。
- 原有 15 条规则全部保留，无删减、无出站改动。
- 本地验证：Xray 26.11.9 配置校验通过；12 个测试目标路由实测符合预期（GitHub 系及 NuGet 走 proxy，微软及百度走 direct）。

## v2.1.0 — 2026-12-14

- 新增「直连-微软及账户服务」：`geosite:microsoft` 走 direct，共 15 条规则。
- 原因：微软账户「添加设备」等页面经代理访问报错 0x80190001；实测微软登录相关域名直连均正常且明显快于代理。
- 原有 14 条规则全部保留，无删减、无出站改动。
- 副作用：Office、OneDrive、Bing、Windows Update、Azure 等微软域名也改走直连。
- 公开文件仍不含个人域名、节点与订阅信息。

## v2.0.0 — 2026-12-14

- 以 v2rayN 官方「V4-绕过大陆(Whitelist)」为基础合并，共 14 条规则。
- 加入「阻断udp443」：全局拦截 UDP 443（QUIC/HTTP3），与官方模板第一条一致。
- 国内 DNS 域名由 3 个补到 5 个：新增 `domain:360.cn`、`domain:onedns.net`。
- 国内 DNS 服务器 IP 由 7 个补到 35 个：新增 114.114.x、180.76.76.76、1.2.4.8、OneDNS 等 28 条。
- 原有规则全部保留，无删减、无出站改动：百度网盘及百度 CDN、AMD 开发者站点、GitHub、Google 及 AI 接口、ChatGPT/Claude、geosite:cn、geoip:cn。
- 公开文件仍不含个人域名、节点与订阅信息。
- 本地验证：Xray 26.11.9 配置校验通过；16 个测试目标的路由结果与 v1.1.2 完全一致；udp443 阻断实测生效。

## v1.1.2 — 2026-12-13

- 重建仓库，公开版本移除个人域名。
- 保留 AMD 开发者站点直连。
- 规则其余内容未改动。

## v1.1.0 — 2026-12-13

- 首次发布 v2rayN 规则。
