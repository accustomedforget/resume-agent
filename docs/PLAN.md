# 简历分析 Agent — 项目规划

## 目标

做一个**能写进简历、能部署演示**的 Agent 项目，而不是纯玩具对话。

## 工具设计（4 个）

| 工具 | 实现方式 | 作用 |
|------|----------|------|
| `extract_contact` | 正则 | 手机、邮箱、GitHub |
| `extract_skills` | 关键词/规则 | 从技能区提取技能列表 |
| `analyze_resume` | LLM | 优缺点、改进建议 |
| `match_jd` | LLM | 与岗位描述匹配度分析 |

## 架构（最终形态）

```
用户输入（简历文本 + 问题）
        ↓
   agent.py（Agent 循环）
        ↓
   模型选择工具 → run_tool 执行
        ↓
   FastAPI / Streamlit（对外接口）
        ↓
   云部署 Demo 链接
```

## 学习周计划

### 第 1 周

| 天 | 任务 |
|----|------|
| Day 1 | `extract_contact` 正则 + 本地测试 |
| Day 2 | `extract_skills` + schema |
| Day 3 | `analyze_resume` tool + schema |
| Day 4 | `agent.py` 骨架（自己敲，参考 mini-agent 思路） |
| Day 5 | 命令行跑通「分析这份简历」 |
| Day 6-7 | FastAPI `POST /analyze` |

### 第 2 周

| 天 | 任务 |
|----|------|
| Day 8-9 | `match_jd` + 多工具联调 |
| Day 10 | Streamlit 简单页面 |
| Day 11 | 请求日志、输入校验 |
| Day 12-13 | 部署（Railway / 云服务器） |
| Day 14 | README 架构图 + 简历描述定稿 |

## 工程化检查清单

- [ ] `.env` 管理 Key，不提交 Git
- [ ] `samples/` 测试样例 + 预期输出
- [ ] 空输入 / 超长文本有处理
- [ ] README 别人能 clone 跑起来
- [ ] 有在线 Demo 链接（第 2 周末）

## 简历描述（完成后参考）

> 简历分析 Agent：基于 DeepSeek 的多工具 Agent，正则提取联系方式与技能，LLM 完成评价与 JD 匹配；提供 FastAPI 接口与在线 Demo。
