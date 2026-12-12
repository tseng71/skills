# 存档与操作协议

工具：`python3 <skill-dir>/scripts/board.py`。仅用 Python 标准库；保存脚本适用于 macOS/Linux（使用文件锁）。其他环境有文件工具时可按同一协议顺序写入并保留快照，不宣称运行过本脚本。

```sh
python3 <skill-dir>/scripts/board.py init <session-dir> --topic '主题'
python3 <skill-dir>/scripts/board.py show <session-dir>
python3 <skill-dir>/scripts/board.py commit <session-dir> <candidate.json>
python3 <skill-dir>/scripts/board.py show <session-dir> --id I003
```

`init` 不覆盖已有存档。`show` 展示概要；展开细节可用 `--id`，恢复工作先完整读取 state.json。`commit` 接受完整候选状态，其 revision 必须等于刚读到的版本；成功后加一，原状态留在 history/。脚本校验稳定编号、不丢节点、关系引用和树循环，原子替换 state.json，再生成可重建的 map.md。禁止并行写入同一会话。map.md 是视图，不手工修改它来改变状态。

## 状态格式

顶层必需字段：schemaVersion=1、revision、topic、phase（diverge/converge/action）、goal、constraints（字符串数组）、criteria（字符串数组）、ideas（数组）、events（数组）、summary、nextStep。初始化会生成空值。

节点示例：
```json
{
  "id": "I001",
  "title": "截图提取待办",
  "kind": "idea",
  "parent": null,
  "detail": "把用户主动选择的截图转成可确认的待办。",
  "author": "user",
  "source": "用户：可以从截图里直接提取吗？",
  "status": "open",
  "decisionBy": null,
  "reason": "",
  "assessment": "识别准确率与隐私预期仍需验证。",
  "links": [{"type": "related", "target": "I002"}]
}
```

kind: direction/idea/step；author: user/assistant；decisionBy: null/user/assistant；links.type: derived_from/depends_on/related/merged_into。

只有真实存在的目标才能被引用；同一批提交中可相互引用。parent 不能成环；衍生与依赖也不应构成各自的有向循环，related 可双向。merged 节点需有一个 merged_into，不能合并到另一个已 merged 的节点。复杂重组时同步更新合并目标的引用，保留来源。

每次提交在 events 末尾追加至少一条：
```json
{"actor":"user","action":"shortlist","ids":["I001"],"note":"用户要求：把截图方案留到下一轮"}
```
事件记录实际变更和依据，不伪造逐字引用。旧 events 不改写。每个旧节点必须保留，淘汰用状态，合并用状态加链接；不重用旧编号。新编号取已有最大数加一。summary 是滚动摘要，覆盖目标、硬约束、已决定事项和待核实问题；nextStep 写下一轮最有用的动作。

读取 state.json → 形成完整 candidate.json（放 work/ 等临时目录）→ commit → 检查成功及 map.md → 用自然语言返回实际内容。版本冲突时重读后整合，不强行改 revision 覆盖。恢复时展示精简现状并直接衔接 nextStep，避免重新访谈。

需要撤回时读取 history 中的旧快照，识别对应操作，仅反向修改相关字段，在当前版本新增 undo 事件后提交。不要把旧快照直接覆盖当前状态。脚本只保证结构和版本，决定是否获用户授权仍由助手根据对话判断。
