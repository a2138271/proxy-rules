# 统一分流规则

家庭和公司共用六个规则集。OpenClash 的节点与策略组定义留在私有主配置中。仓库中的 [openclash-custom.example.yaml](openclash-custom.example.yaml) 仅含规则集引用和顺序，不能单独作为主配置导入。

| 规则提供者 | 修改这个文件 | 分流目标 | OpenClash 初始选择 |
| --- | --- | --- | --- |
| claude | [clash-claude.yaml](clash-claude.yaml) | Claude 专用组 | 美国，可选日本、新加坡 |
| streaming | [clash-streaming.yaml](clash-streaming.yaml) | 影视专用组 | 新加坡，Netflix 和 HBO Max |
| ai | [clash-ai.yaml](clash-ai.yaml) | 其他 AI 专用组 | 日本，可选美国、新加坡 |
| proxy | [clash-proxy.yaml](clash-proxy.yaml) | 通用代理 | 日本，可选美国、直连 |
| direct | [clash-direct.yaml](clash-direct.yaml) | DIRECT | 直连 |
| reject | [clash-reject.yaml](clash-reject.yaml) | 广告拦截 | REJECT，可切换为直连 |

## 更新和检查

- 家庭和公司使用相同的主配置与六个规则集。日常修改表中对应文件的 `payload`，无需附加策略名。每小时尝试更新一次，也可手动刷新。节点选择由两台路由器分别保存。路由器本机覆写仍可能影响最终配置。
- `persistent.oaistatic.com` 最先匹配直连。Claude、影视和其他 AI 优先于通用代理与直连，因此旧列表中重复的 Claude 和 HBO 条目不会覆盖新分类。私有主配置还保留本地补充规则。设备例外只配置在所属路由器。
- 旧版 `clash-openai.yaml` 和 `clash-home-direct.yaml` 留给旧设备。新主配置不使用它们。变更组名或增减分组时，须同步主配置、示例和对应生成脚本。
- [shadowrocket.conf](shadowrocket.conf) 沿用旧版自动生成流程。新版的 [build_unified_shadowrocket.py](build_unified_shadowrocket.py) 可在本机读取最新仓库和私有主配置生成独立文件，依赖 PyYAML。不会导入服务器凭据。先确认使用的节点已在客户端导入，再核对选择。影视组识别 `reality-Singapore-proxy` 或 `新加坡 · 影视`。规则更新后需要重新生成并导入。
- 在仓库根目录执行下列命令。输出需为仓库外的新文件，请勿提交私有配置。

```sh
python3 build_unified_shadowrocket.py ../OpenClash-Unified.yaml ../Shadowrocket-Unified.conf
```
