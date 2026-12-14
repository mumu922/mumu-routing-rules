# Mumu Routing Rules

沐木自用的 v2rayN 分流规则。只包含域名、IP、端口/协议等分流条件和 `direct` / `proxy` / `block` 出站标签，不包含节点、订阅、密码或个人域名。

当前 v2.2.0：11 条规则，采用 v2rayN 官方「V4-绕过大陆(Whitelist)」的 8 条骨架，只额外保留三组真实差异（微软商店与账户、CRL/OCSP、AMD 开发者站点）。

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
6. 点「确定」，看到「操作成功」。这条规则集的「数量」应为 11。
7. 回到「路由设置」，选中这条规则集，按回车或右键 →「设为活动规则」。只有设为活动规则的那条参与分流（Windows 版该行高亮，桌面版最左侧勾选框打勾）。
8. 确认这条规则集所在路由项的「最终出站」保持默认（proxy）。未匹配的流量都靠它走代理。

规则更新后，双击这条规则集，重复第 3–6 步；它已经是活动规则，不用再设置。

订阅节点更新不会自动更新这里的规则。

## 规则内容

- 第 1 条「阻断udp443」：全局拦截 UDP 443（QUIC/HTTP3），浏览器会自动回落 TCP 443。与官方 V4 模板一致。
- 第 2 条「代理-Google及AI接口」：`geosite:google` 走 proxy，与官方模板一致（它同时覆盖 YouTube、googleapis.cn、googleapis.com、gstatic.com、云代码/生成式语言等 Google 接口）。
- 第 3–6 条：局域网与私有地址（`geoip:private`、`geosite:private`）、国内公共 DNS（35 个 IP 和 5 个域名）直连，与官方模板一致。
- 第 7–9 条：官方模板没有的三组直连例外——「直连-微软商店及账户关键链路」（商店目录/购买/授权/下载、登录、账户、商店 CDN 的 16 个固定域名）、「直连-证书吊销查询(CRL/OCSP)」（DigiCert、Entrust、Sectigo、USERTRUST、GlobalSign、Comodo、Let's Encrypt）、「直连-AMD开发者站点」（academy.amd.com、academia.amd.com）。
- 第 10–11 条：`geosite:cn`、`geoip:cn` 直连，与官方模板一致。
- 未匹配的流量走「最终出站」（默认 proxy）：GitHub、ChatGPT/Claude、YouTube/Twitter/Facebook、测速与 IP 查询站点（ippure.com、fast.com）等都在这里走代理，不需要再单独写代理规则；写进规则集只会与最终出站重复。

## 规则顺序与冲突裁决

规则自上而下先匹配先生效，宽类别在后、窄例外在前。以下顺序是承重的，不要调换：

- 第 2 条 `geosite:google` 必须在第 10 条 `geosite:cn` 之前：`geosite:cn` 含 google.cn、googleapis.cn、services.googleapis.cn，靠第 2 条压住才继续走代理。
- 第 7–9 条窄直连必须在 `geosite:cn` 之前：窄清单优先；`geosite:cn` 本身也含 storeedgefd.dsx.mp.microsoft.com，两者同为 direct。
- 第 1 条「阻断udp443」必须在所有规则之前，与官方模板一致。

其他约定：

- 不要用 `geosite:microsoft` 整类直连：v2rayN 自带的 geosite 数据里它包含 github.com、nuget.org、npmjs.org、bing.com、office.com、azure.com、visualstudio.com、teams.microsoft.com、outlook.com、onedrive.com 等，会把大量应当走代理的服务拽成直连。
- 只用 `domain:`（后缀+自身）、`full:`（精确主机）、`geosite:`、`geoip:` 四种写法；不用裸域名、`keyword:`、`regexp:`。
- 一条规则只放一种条件（domain 或 ip），不混写；规则字段是 AND 语义。
- 不在规则里写兜底规则：v2rayN 8.x 把兜底项作为路由项的「最终出站」单独保存。
- `geosite:` / `geoip:` 数据来自 v2rayN 自带的 Loyalsoldier 数据包；升级 geodata 后请重跑回归脚本。

## 验证

改动 `rules/v2rayn.json` 前后跑一次回归脚本（只依赖 Python 3 标准库和 Xray 核心）：

```text
python scripts/verify_routing.py --xray <xray.exe 路径> --assets <geosite.dat、geoip.dat 所在目录>
```

脚本会起一个临时 Xray 核心（SOCKS 入口，proxy=blackhole / direct=freedom / block=blackhole），对 84 个目标（域名与 IP）逐个发起连接，读取 access log 里的出站标签并与预期比对；全部通过时退出码为 0。改规则后先跑它，再把结果写进 CHANGELOG。

## 个人域名

公开仓库不包含个人域名。需要直连的个人域名，请在本机规则中单独添加；更新公开规则后重新添加即可。

## 回滚

任选其一：

1. 在「路由设置」里选中官方「V4-绕过大陆(Whitelist)」，按回车或右键 →「设为活动规则」。
2. 如果之前把官方规则集覆盖了：先选中被覆盖的那条，「移除所选规则」删掉，再右键 →「一键导入规则集」。它会按内置模板追加一套「V4-」规则集，不会自动设为活动；新的「V4-绕过大陆(Whitelist)」数量为 8、排在列表最后，选中它按回车或右键 →「设为活动规则」。
3. 回到上一版规则：双击这条规则集，把「可选地址 (Url)」换成下面的地址，重新导入并选「否」，再点「确定」。

```text
https://raw.githubusercontent.com/mumu922/mumu-routing-rules/v2.1.5/rules/v2rayn.json
```

## 文件

- `rules/v2rayn.json`：v2rayN 规则
- `scripts/verify_routing.py`：路由回归测试脚本
- `CHANGELOG.md`：版本记录

## 版权

Copyright © 2026 mumu922. All rights reserved.

公开用于个人查看和使用；未经许可不得冒名发布或商业再分发。
