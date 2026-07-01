# resume-agent 学习日志

简历分析 Agent 学习项目（DeepSeek API）。

项目路径：`D:\agent项目\resume-agent`

## 项目结构

```
resume-agent/
├── src/
│   ├── config.py       # 环境变量（load_dotenv）
│   ├── tools.py        # 工具函数 + Schema
│   └── agent.py        # Agent 主循环（Day 4）
├── samples/
│   └── resume_sample.txt   # 测试用简历
├── docs/
│   └── PLAN.md         # 完整规划
├── .env                # API Key（不要提交 Git）
├── .env.example
├── requirements.txt
├── README.md
└── date.md             # 本文件：每日任务 + 学习日志
```

## 环境准备

```powershell
cd "D:\agent项目\resume-agent"

python -m venv venv

.\venv\Scripts\python.exe -m pip install -r requirements.txt

copy .env.example .env
# 编辑 .env，填入 DeepSeek API Key
```

---



## Day 1 任务

- [x] 完成 `src/tools.py` TODO 1-3：`extract_contact`（手机、邮箱、GitHub）
- [x] 用 `re.search` + `if match else ""` 处理找不到的情况
- [x] 在文件底部测试：读取 `samples/resume_sample.txt` 并打印
- [ ] 期望输出：phone / email / github 正确



## Day 1 学习日志

- 今天我亲手写了：
- 我之前不懂、现在懂了：
- 明天要做：
- 今日卡点：

---



## Day 2 任务

- [x] 完成 `extract_skills`：截取技能段落 + 按符号拆分
- [x] 完成 `Extract_skills_tool` schema
- [x] 加入 `ALL_TOOLS` 列表
- [x] 运行 `.\venv\Scripts\python.exe src\tools.py` 验证技能提取



## Day 2 学习日志

- 今天我亲手写了：
- 我之前不懂、现在懂了：
- 明天要做：
- 今日卡点：

---



## Day 3 任务

- [x] 完成 `extract_experience`（项目经历 / 实习经历 / 自我评价）
- [x] 完成 `analyze_resume`（LLM 分析优缺点与建议）
- [x] 完成对应 tool schema，加入 `ALL_TOOLS`
- [x] 确认 `import config` 能加载 `.env`
- [ ] 本地测试 `analyze_resume` 能正常返回



## Day 3 学习日志

- 今天我亲手写了：
- 我之前不懂、现在懂了：  
1.analyze_resume函数要传入字典，使用json,jumps(data, ensure_ascii=False, indent=2)来传入  
2.extract_experience函数和前面skill提取思路一致，因为是一个函数提取三个部分，所以使用字典先写出要提取的部分，然后转成列表，根据列表下标去判断和提取对应的内容，其中要使用re.escape()去将字符串中的符号转义，写prompt时要使用f-string--也就是rf"{re.escape(title)}\s*\n(.*?)(?={next_part})"来拼入正则（能够去寻找到对应限制，而不是简单的字符串）；前瞻断言的内容用join来先写入。注意，提取最后一个部分的文本时需要使用贪婪写法避免提取0个字符；之后就是使用re.seaech()，判断是否为空，不为空就获取group(1),然后根据数字切分，最后re.strip()去头尾的空字符，存入result
- 明天要做：
- 今日卡点：

---



## Day 4 任务

- [x] 完成 `src/agent.py`：`run_tool` 函数（根据工具名分发）
- [x] API 调用时传入 `tools=ALL_TOOLS`
- [x] 处理 `tool_calls`：执行工具 → 结果 append 进 `messages`
- [x] 实现 Agent 循环（参考 mini-agent Day 3）
- [x] 测试：模型能选择合适的工具



## Day 4 学习日志

- 今天我亲手写了：
- 我之前不懂、现在懂了：
- 明天要做：
- 今日卡点：

---



## Day 5 任务

- [x] 命令行跑通：「分析这份简历」完整流程
- [x] 多工具联调：extract → analyze 串联
- [x] 整理 `samples/` 预期输出
- [x] 更新 README 当前进度



## Day 5 学习日志

- 今天我亲手写了：
- 我之前不懂、现在懂了：
- 明天要做：
- 今日卡点：

---



## Day 6-7 任务

- [x] 搭建 FastAPI：`POST /analyze`
- [x] 请求体：简历文本 + 可选问题
- [x] 本地启动服务并 curl / Postman 测试
- [x] 基础错误处理（空输入、Key 缺失）



## Day 6-7 学习日志

- 今天我亲手写了：
- 我之前不懂、现在懂了：
- 明天要做：
- 今日卡点：

---



## Day 8-9 任务

- [x] 完成 `match_jd` 工具 + schema（LLM 匹配岗位描述）
- [x] 多工具联调：contact / skills / experience / analyze / match_jd
- [x] Agent 能根据用户问题选择正确工具组合



## Day 8-9 学习日志

- 今天我亲手写了：
- 我之前不懂、现在懂了：
- 明天要做：
- 今日卡点：

---



## Day 10 任务

- [ ] Streamlit 简单页面（上传/粘贴简历 + 展示分析结果）
- [ ] 对接 Agent 或 FastAPI



## Day 10 学习日志

- 今天我亲手写了：
- 我之前不懂、现在懂了：
- 明天要做：
- 今日卡点：

---



## Day 11 任务

- [ ] 请求日志
- [ ] 输入校验（空文本、超长文本）
- [ ] 异常提示友好化



## Day 11 学习日志

- 今天我亲手写了：
- 我之前不懂、现在懂了：
- 明天要做：
- 今日卡点：

---



## Day 12-13 任务

- [ ] 部署（Railway / 云服务器）
- [ ] 环境变量在云端配置
- [ ] 验证在线 Demo 可访问



## Day 12-13 学习日志

- 今天我亲手写了：
- 我之前不懂、现在懂了：
- 明天要做：
- 今日卡点：

---



## Day 14 任务

- [ ] README 补充架构图
- [ ] 简历项目描述定稿
- [ ] 工程化检查清单全部打勾



## Day 14 学习日志

- 今天我亲手写了：
- 我之前不懂、现在懂了：
- 项目复盘：
- 还能改进的地方：

---



## 工程化检查清单

- [ ] `.env` 管理 Key，不提交 Git
- [ ] `samples/` 测试样例 + 预期输出
- [ ] 空输入 / 超长文本有处理
- [ ] README 别人能 clone 跑起来
- [ ] 有在线 Demo 链接



## 简历描述（完成后参考）

> 简历分析 Agent：基于 DeepSeek 的多工具 Agent，正则提取联系方式与技能，LLM 完成评价与 JD 匹配；提供 FastAPI 接口与在线 Demo。

