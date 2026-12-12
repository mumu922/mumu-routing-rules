# Mumu Routing Rules

沐木自用的 v2rayN 分流规则。只包含域名/IP 和 `direct` / `proxy`，不包含节点、订阅或密码，也不包含个人域名。

## 在线地址

```text
https://raw.githubusercontent.com/mumu922/mumu-routing-rules/main/rules/v2rayn.json
```

## 在 v2rayN 中使用

1. 设置 → 路由设置 → 选中当前路由 → 规则设置
2. URL 填入上面的地址
3. 点「从订阅 Url 中导入规则」→ 选「替换」→ 保存

以后规则更新，重复第 3 步即可，不用下载文件。

机场订阅更新不会自动更新这里的规则。

## 个人域名

公开仓库不包含个人域名。需要直连的个人域名，请在本机规则中单独添加；更新公开规则后重新添加即可。

## 文件

- `rules/v2rayn.json`：v2rayN 规则
- `CHANGELOG.md`：版本记录

## 版权

Copyright © 2026 mumu922. All rights reserved.

公开用于个人查看和使用；未经许可不得冒名发布或商业再分发。
