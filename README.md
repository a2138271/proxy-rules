# 统一分流规则

分流分两步。仓库里的规则集匹配域名、地址或进程，私有 OpenClash 主配置将匹配结果交给策略组。节点、订阅链接和凭据只放在本机。修改策略组里的选择无需提交 GitHub。

[OpenClash 规则示例](openclash-custom.example.yaml) 展示新版七个规则集的引用和优先级。导入前需要在主配置中定义相应的策略组。

| 规则提供者 | 规则文件 | 分流目标 |
| --- | --- | --- |
| claude | [clash-claude.yaml](clash-claude.yaml) | Claude 专用组 |
| netflix | [clash-netflix.yaml](clash-netflix.yaml) | Netflix 专用组，含 Fast.com |
| hbo | [clash-hbo.yaml](clash-hbo.yaml) | HBO 专用组，含 Max |
| ai | [clash-ai.yaml](clash-ai.yaml) | 其他 AI 专用组 |
| proxy | [clash-proxy.yaml](clash-proxy.yaml) | 通用代理 |
| direct | [clash-direct.yaml](clash-direct.yaml) | DIRECT |
| reject | [clash-reject.yaml](clash-reject.yaml) | 广告拦截 |

## 更新和兼容性

- 日常编辑对应文件的 `payload`，无需附加策略名。示例每小时检查一次更新。各设备独立保存节点选择。节点改名时请复核地区筛选和当前选择。
- `persistent.oaistatic.com` 优先直连。专用组优先于通用代理和直连，旧列表中重复的 Claude 和 HBO 条目不会覆盖专用组。
- 旧版六组配置继续使用 [clash-streaming.yaml](clash-streaming.yaml) 和影视专用组。更新 Netflix 或 HBO 规则时，如需兼容旧版，请将两份规则按表中顺序合并到该文件。旧设备还可继续使用 `clash-openai.yaml` 和 `clash-home-direct.yaml`。
- 变更组名或增减分组时，同步修改私有主配置、示例和生成脚本。设备例外留在所属路由器。

## Shadowrocket

[shadowrocket.conf](shadowrocket.conf) 沿用旧版自动生成流程。[build_unified_shadowrocket.py](build_unified_shadowrocket.py) 支持新旧两种分组，在本机从仓库和主配置生成独立规则，依赖 PyYAML。先在客户端导入节点，再确认各组选择。规则更新后重新生成并导入。

在仓库根目录运行以下命令，输出须为仓库外的新文件。请勿提交私有配置。

```sh
python3 build_unified_shadowrocket.py ../OpenClash-Unified.yaml ../Shadowrocket-Unified.conf
```
