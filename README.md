# Mumu Routing Rules

沐木自用的 v2rayN 分流规则。只包含域名、IP、端口/协议等分流条件和 `direct` / `proxy` / `block` 出站标签，不包含节点、订阅、密码或个人域名。

当前 v2.1.4：19 条规则，在 v2rayN 官方「V4-绕过大陆(Whitelist)」基础上扩展。

## 在线地址

```text
https://raw.githubusercontent.com/mumu922/mumu-routing-rules/main/rules/v2rayn.json
```

## 在 v2rayN 中使用

以 v2rayN 8.0.5 为例：

1. 设置 → 路由设置，点「添加规则集」新建一条规则集（不要改动自带的「V4-绕过大陆(Whitelist)」，留着回滚用）。
2. 在「别名」里填个名字，例如「沐木规则」。
3. 在「可选地址 (Url)」里填入上面的地址。
4. 点「从订阅 Url 中导入规则」。
5. 弹窗「是否追加规则？选择"是"则追加，选择"否"则全部替换。」选「否」（桌面版弹窗按钮写作「取消」）。
6. 点「确定」，看到「操作成功」。这条规则集的「数量」应为 19。
7. 回到「路由设置」，选中这条规则集，按回车或右键 →「设为活动规则」。只有设为活动规则的那条参与分流（Windows 版该行高亮，桌面版最左侧勾选框打勾）。

规则更新后，双击这条规则集，重复第 3–6 步；它已经是活动规则，不用再设置。

订阅节点更新不会自动更新这里的规则。

## 规则内容

- 第 1 条「阻断udp443」：全局拦截 UDP 443（QUIC/HTTP3），浏览器会自动回落 TCP 443。与官方 V4 模板一致。
- 代理：Google 及 AI 接口、ChatGPT/Claude、GitHub、GitHub 系域名（geosite:github，含 ghcr.io、npm 等）及 NuGet、geosite:google / youtube / twitter / facebook，以及测速与 IP 查询站点（ippure.com、fast.com）。
- 直连：局域网与私有地址、100.64.0.0/10、国内公共 DNS（域名和 IP）、AMD 开发者站点、百度网盘及百度 CDN、证书吊销查询（DigiCert、Entrust、Sectigo、USERTRUST、GlobalSign、Comodo、Let's Encrypt 的 CRL/OCSP）、微软商店与账户关键链路（目录、购买、授权、下载、登录、CDN 的固定域名）、微软账户与 Office/Windows（geosite:microsoft）、geosite:cn、geoip:cn。
- 未匹配的流量走「最终出站」，保持默认（proxy）即为走代理。

## 个人域名

公开仓库不包含个人域名。需要直连的个人域名，请在本机规则中单独添加；更新公开规则后重新添加即可。

## 回滚

任选其一：

1. 在「路由设置」里选中官方「V4-绕过大陆(Whitelist)」，按回车或右键 →「设为活动规则」。
2. 如果之前把官方规则集覆盖了：先选中被覆盖的那条，「移除所选规则」删掉，再右键 →「一键导入规则集」。它会按内置模板追加一套「V4-」规则集，不会自动设为活动；新的「V4-绕过大陆(Whitelist)」数量为 8、排在列表最后，选中它按回车或右键 →「设为活动规则」。
3. 回到上一版规则：双击这条规则集，把「可选地址 (Url)」换成下面的地址，重新导入并选「否」，再点「确定」。

```text
https://raw.githubusercontent.com/mumu922/mumu-routing-rules/v2.1.3/rules/v2rayn.json
```

## 文件

- `rules/v2rayn.json`：v2rayN 规则
- `CHANGELOG.md`：版本记录

## 版权

Copyright © 2026 mumu922. All rights reserved.

公开用于个人查看和使用；未经许可不得冒名发布或商业再分发。
