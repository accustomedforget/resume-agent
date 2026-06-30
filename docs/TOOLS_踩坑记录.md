# tools.py 开发踩坑记录

> 写 `src/tools.py` 过程中遇到的问题与解决思路，方便回头查阅。  
> 对应项目：`resume-agent` | 更新至 Day 3 工具阶段（含 `match_jd`）

---

## 速查表


| #   | 模块      | 现象 / 报错                                             | 一句话解法                                      |
| --- | ------- | --------------------------------------------------- | ------------------------------------------ |
| 1   | 正则      | ``(` 未闭合`                                           | `r'...'` 里别嵌套 `'`；外层改用 `"` 或 `rf"..."`     |
| 2   | 正则      | `AttributeError: NoneType has no attribute 'group'` | 先判断 `match`，再 `.group()`                   |
| 3   | 正则      | 技能 / 经历提不到或提不全                                      | 先截段落 `(.*?)`，再 `split`；别指望 `[\w]+` 跨过标点    |
| 4   | 正则      | `自我评价` 结果是 `[]`                                     | 最后一节用 `(.*)\Z`，别用裸 `(.*?)`                 |
| 5   | Python  | 打印出 `<function xxx at 0x...>`                       | 要加括号：`extract_skills(text)`                |
| 6   | Python  | `TypeError: list indices must be integers`          | `result = {}` 用字典当 key；列表只能用 `idx`         |
| 7   | Python  | `import X from Y` 语法错误                              | 用 `from tools import X`                    |
| 8   | 环境      | `Missing credentials`                               | `tools.py` 里也要 `import config` 加载 `.env`   |
| 9   | LLM API | 调 API 直接报错 / 无返回                                    | 参数是 `messages=`；记得 `return ...content`     |
| 10  | Schema  | 模型填参异常                                              | `type` 写 `object`/`string`，别写 `dict`/`str` |
| 11  | 设计      | `analyze_resume` 放哪、传什么                             | 放 `tools.py`；入参用提取后的 `dict` + `json.dumps` |


---



## 一、正则提取（extract_contact / skills / experience）



### 1.1 字符串提前结束 →「未闭合」

**现象**：`tools.py` 第 26 行附近报 ``(` 未闭合`。

**原因**：在 `r'...'` 里写了 `'http'` 等单引号，Python 以为字符串在第一个 `'` 处就结束了。

```python
# ❌
r'['http''https']://...'

# ✅
r"https?://github\.com/..."
```

**规则**：`r'...'` 内不能再出现未转义的 `'`；拼变量用 `rf"{re.escape(title)}..."`。

---



### 1.2 直接 `.group()` 导致 None 崩溃

**现象**：`AttributeError: 'NoneType' object has no attribute 'group'`。

**原因**：`re.search` 找不到时返回 `None`，立刻 `.group()` 就崩。`if not github` 写在 `.group()` **之后**也来不及。

```python
# ❌
github = re.search(...).group()
if not github:
    github = ""

# ✅
match = re.search(...)
github = match.group() if match else ""
```

**规则**：永远 **先 match，再 group**。

---



### 1.3 `https?` 的含义

- `?` 只修饰紧前面一个字符 `s`
- `https?` = `http` + 可选的 `s` → 匹配 `http` 或 `https`

---



### 1.4 技能提取思路错误

**现象**：输出空列表、或只拿到一个词；`print(extract_skills)` 打印函数地址。

**原因**：

1. `print(extract_skills)` 没加 `()` → 打印的是函数对象（内存地址）
2. `"".join(text.split())` 去掉换行，段落结构被破坏
3. `(?<=技能：)[\w]+` 遇到 `、`、空格就停；lookahead 要求紧挨「项目经历」，中间有大段文字，条件不满足

**正确思路**：

```python
# 1. 按标题截取整块
block = re.search(r"技能\s*\n(.*?)(?=项目经历|...)", text, re.DOTALL)
# 2. 再按顿号、逗号等拆分
parts = re.split(r'[、,，\n|]', block.group(1))
```

---



### 1.5 经历提取：前瞻 + 捕获组

**现象**：前瞻「没实现」；`group(1)` 报错。

**原因**：

1. `r"name[i]"` 是字面量，不会变成「项目经历」→ 要用 `rf"{re.escape(title)}..."`
2. 只有 `(?=下一节)` 没有 `(.*?)` → 捕获不到中间正文
3. `name.vaule[]` 既不是合法 Python 也不是合法正则

**正确结构**：

```text
标题 + 换行 + (.*?) + (?=下一节标题)
```

循环时动态拼 `next_part`；最后一节用 `(.*)\Z` 匹配到文末。

---



### 1.6 `result = []` 却用 `result[title]`

**现象**：`TypeError: list indices must be integers or slices, not str`。

**原因**：列表只能用数字下标；`title` 是字符串「项目经历」。

```python
# ✅ 用字典
result = {}
result[title] = [...]
```

---



### 1.7 自我评价为空列表

**现象**：`'自我评价': []`，其他段正常。

**原因**：`else` 分支用了 `(.*?)`（非贪婪）。在文本末尾，`*?` 可以匹配 **0 个字符**，`group(1)` 是 `""`，过滤后变 `[]`。

```python
# ❌ 最后一节
pattern = rf'{title}\s*\n(.*?)'

# ✅
pattern = rf'{title}\s*\n(.*)\Z'
```

**规则**：有「下一节」前瞻时用 `(.*?)`；**最后一节到文末**用贪婪 `(.*)` 或 `(.*)\Z`。

---



### 1.8 `re.split` 与列表下标（在 1.py 里练过）

- `re.split` 返回 **list**
- `experience[0]` 取第一项；`p.strip()` 去首尾空白
- `if p.strip()` 可过滤 `re.split` 产生的空串（如开头 `1.` 前的 `''`）

---



## 二、Python 基础（写 tools 时踩的坑）



### 2.1 `for i in name.keys()` 里 `i` 是什么

`name = {"Poject": "项目经历", ...}` 时，`i` 是 **字符串 key**（如 `"Poject"`），`name[i]` 才是中文 value（如 `"项目经历"`）。

---



### 2.2 f-string 与正则拼变量

```python
# ❌ 变量不会代入，只是字面量
pattern = r'name[i]\s*\n'

# ✅
pattern = rf"{re.escape(title)}\s*\n(.*?)(?={next_part})"
```

**规则**：要把 Python 变量拼进字符串，用 `f`/`rf` + `{}`，或字符串 `+` 拼接。

---



## 三、LLM 工具（analyze_resume / match_jd）



### 3.1 函数应该放在哪


| 按 PLAN              | 位置         |
| ------------------- | ---------- |
| 工具实现 + schema       | `tools.py` |
| Agent 循环、`run_tool` | `agent.py` |


`analyze_resume`、`match_jd` 是 **工具**，不是 Agent 主逻辑。

---



### 3.2 入参：原文 vs 提取后的 dict

**你的设计**：传入 `extract_`* 合并后的 **dict**，不是整份简历原文——**合理**。

注意：

- API 的 `content` 必须是 **字符串** → 用 `json.dumps(data, ensure_ascii=False, indent=2)`
- `ensure_ascii=False`：中文不变成 `\uXXXX`
- `indent=2`：格式化缩进，便于调试

Agent 侧要先 extract，再 analyze / match_jd；或在 `analyze_resume` 内部自己调 extract（另一种做法）。

---



### 3.3 API 调用常见错误


| 错误写法                           | 正确写法                                         |
| ------------------------------ | -------------------------------------------- |
| `message=messages`             | `messages=messages`                          |
| `response.choices[0].messsage` | `message`（拼写）                                |
| 没有 `return`                    | `return response.choices[0].message.content` |


`match_jd` 曾漏 `return`，函数实际返回 `None`。

---



### 3.4 两条 user 消息 vs 一条

两条 `role: user` 也能跑，但建议合并并加标签，模型更易区分：

```python
f"【简历数据】\n{resume_json}\n\n【岗位 JD】\n{jd_text}"
```

---



## 四、环境变量与 Schema



### 4.1 Missing credentials

**现象**：直接 `python src/tools.py` 报 `Missing credentials`。

**原因**：只有 `agent.py` 有 `import config`，`tools.py` 没有 → `.env` 未加载，`os.getenv("DEEPSEEK_API_KEY")` 为 `None`。

**解法**：在 `tools.py` 顶部（创建 `client` 之前）加 `import config`。

---



### 4.2 Schema 的 type 不能写 Python 类型名

**现象**：工具 schema 里写了 `"type": "dict"`、`"type": "str"`。

**原因**：Function Calling 使用 **JSON Schema**，合法类型只有：

```text
string | number | integer | boolean | array | object
```


| Python | JSON Schema |
| ------ | ----------- |
| `dict` | `object`    |
| `str`  | `string`    |
| `list` | `array`     |


---



### 4.3 其他 schema 小提示

- 键名是 `description`，你早期工具里写成了 `descrption`（拼写错误，建议统一改）
- `parameters.type` 固定为 `"object"`
- `required` 列出必填字段名

---



## 五、测试与运行



### 5.1 本地测试结构（`if __name__ == "__main__"`）

```text
1. 读 samples/resume_sample.txt、jd_sample.txt
2. 跑 extract_* 并打印
3. 合并 data = { contact, skills, experience }
4. analyze_resume(data)
5. match_jd(data, jd_text)
```



### 5.2 Windows 终端中文 / emoji

**现象**：`UnicodeEncodeError: 'gbk' codec can't encode character ...`

**解法**（测试块内）：

```python
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
```

---



## 六、当前工具清单与状态


| 工具                   | 实现方式       | 状态                |
| -------------------- | ---------- | ----------------- |
| `extract_contact`    | 正则         | ✅ 可用              |
| `extract_skills`     | 正则 + split | ✅ 可用              |
| `extract_experience` | 正则 + split | ✅ 可用（注意最后一节 `\Z`） |
| `analyze_resume`     | LLM        | ✅ 可用              |
| `match_jd`           | LLM        | ✅ 可用              |
| `agent.py` 循环        | —          | ⏳ Day 4           |


---



## 七、写新工具时的自检清单

- [ ] 正则：`match` 判空后再 `.group()`
- [ ] 正则：动态标题用 `rf"{re.escape(...)}"`，不用字面量 `name[i]`
- [ ] 段落截取：`(.*?)(?=下一节)` + 最后一节 `(.*)\Z`
- [ ] LLM：`import config`、`messages=`、有 `return`
- [ ] dict 传给 API：`json.dumps(..., ensure_ascii=False)`
- [ ] schema：`type` 用 `object` / `string`，函数名与 `name` 一致
- [ ] 加入 `ALL_TOOLS`
- [ ] `samples/` 有样例 + `__main__` 可一键测

---



## 相关文件

- 实现：`src/tools.py`
- 规划：`docs/PLAN.md`
- 学习日志：`date.md`
- 样例：`samples/resume_sample.txt`、`samples/jd_sample.txt`

