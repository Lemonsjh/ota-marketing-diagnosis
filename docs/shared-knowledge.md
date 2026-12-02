# 共享课程知识问答

多个酒店共用一份内部课程资料，现有诊断机器人负责回答。线上有 `three-teacher.json` 时使用三师知识库 v1.0.4 的追加审读资料。原 42 篇课程与原生 Memory 索引保留作对照和回滚。

## 固定目录

```text
/var/lib/hotel-ota-ai/shared-knowledge/
  three-teacher.json  # 当前三师课程快照，存在时启用
  memory/            # 原课程正文，每篇一个 Markdown
  courses.json       # 原课程编号清单
  openclaw.json      # 原生 memory 检索配置
  state/             # 原索引和临时问答上下文
```

## 三师资料发布

在交付包的临时副本运行 `tools/portable_query.py --verify` 准备并验证独立运行目录。将准备好的 `runtime/module/releases/v1.0.4` 传给 `scripts/export_three_teacher_knowledge.py --release <目录> --output <文件>`。导出的快照包含现行且已追加审读的课件或转写证据、老师和原文定位、经营概念匹配规则。历史版本、验收答卷和飞书原话留在交付包。

把导出结果与原课程同题对照后，原子替换固定知识目录下的 `three-teacher.json`。一次问答只走一套检索。将该文件移到同目录另存即可回滚到原生 Memory。切换前已经发出的检索凭证按其对应资料校验，三师快照发生变化时重新检索。

## 原课程维护

`courses.json` 是课程编号数组，例如编号 `OP-008` 对应 `memory/OP-008.md`，标题从正文首行 `# 标题` 读取。

`openclaw.json` 中的 `hotel-shared-knowledge` 使用上述固定目录作为 workspace，`memorySearch.provider=local`、`sources=["memory"]`，并指定现有本地模型的 `local.modelPath`。课程正文与酒店会话、经营报告及主机器人记忆分开。

修改现有课程时，直接编辑 `memory/` 下的 Markdown，再更新原生索引：

```bash
OPENCLAW_CONFIG_PATH=/var/lib/hotel-ota-ai/shared-knowledge/openclaw.json \
OPENCLAW_STATE_DIR=/var/lib/hotel-ota-ai/shared-knowledge/state \
openclaw memory status --agent hotel-shared-knowledge --index --json
```

新增或撤下课程时，同时调整 `memory/` 中的文件和 `courses.json` 清单，再运行上述命令。增加已批准课程不需要修改程序或创建新版本。管理记录、酒店数据和 YAML 管理字段不放进正文。

原始整理资料可用 `scripts/export_shared_knowledge.py --source 原始目录 --target 上述固定目录` 转成纯正文。工具导出输入目录中所有 `scope=shared` 的课程，不再按待复核标记筛掉整篇；管理字段不进入正文。之后直接维护正文和清单即可。

程序根据原生 SQLite 索引中的文件及内容摘要，确认索引与当前正文一致，不再另外维护就绪标记。资料改动后尚未更新索引时，查询会提示暂不可用；已有向量缓存会在更新索引时复用。

## 问答入口

在对应 S14 机器人已加入 `groupAllowFrom` 白名单的群中直接问“酒店动态定价怎么做”“浏览多但订单少怎么排查”等通用方法。知识问答不要求选择数据库或上传 Excel；实际经营报告仍走原有诊断流程。

`hotel-shared-knowledge` Skill 先通过 `s14_feishu_entry.py --knowledge-context` 按本条可信 `accountId` 检查该启用账号已路由到 S14、当前群在它的 `groupAllowFrom` 内，再检索课程并由现有模型组织答案。三师模式下，模型按 `citation` 标出采用的资料，`--knowledge-answer` 校验编号并添加相应老师、课程标题和页码或源段。两次调用都须传 `--account-id`、`--chat-id` 和 `--sender-id`，不能借用其他账号的群白名单。知识问答不再查询 SQLite 酒店绑定，诊断报告仍保留原校验。检索 JSON 只供模型内部使用。

同账号、同群、同发送者的检索上下文有效期 10 分钟，保存在 `state/qa.sqlite`；每个账号/群/发送者组合只保留最新一条。最终回复仍经过主项目现有的 Feishu 输出闸门，知识问答不执行调价或其他业务写入。

## 配置项

- `S14_KNOWLEDGE_ROOT`：默认 `/var/lib/hotel-ota-ai/shared-knowledge`。
- `S14_OPENCLAW_BIN`：默认 `openclaw`。
- `S14_OUTPUT_GATE_FILE`：默认 `/opt/openclaw/workspaces/hotel-ota-ai/runtime/safety/feishu_output.py`。
- `S14_GATEWAY_CONFIG`：主网关配置路径；默认沿用 `OPENCLAW_CONFIG_PATH`，未设置时使用 `/root/.openclaw/openclaw.json`。不要指向知识库的独立检索配置。
- `HOTEL_OTA_DB`：仅酒店诊断报告继续使用 SQLite 酒店绑定；共享课程不依赖此绑定，也不创建绑定或授予酒店数据权限。

## 诊断 Agent 与技能名

主网关诊断 Agent ID 为 `operation-diagnosis`，各酒店 `*-s14` 账号的 binding 指向该 ID。Agent 的技能白名单保留 `s14-operation-diagnosis` 和 `hotel-shared-knowledge`；技能名和目录不随 Agent ID 更名。Agent 私有目录为 `/root/.openclaw/agents/operation-diagnosis/agent`，迁移时保留其中的模型鉴权配置及上级目录中的会话。
