import re

text="技能 abcdefg 项目经历 19923376299 1774490132@qq.com   https://github.com/accustomedforget/mini-agent-from-scratch"


 # TODO 1: 用正则提取手机号（11 位，1 开头）
phone = re.search(r'1\d{10}',text).group() # 替换这里

    # TODO 2: 用正则提取邮箱
email = re.search(r'[\w.+-]+@[\w.+]+\.[a-zA-Z]{2,}',text).group() # 替换这里

    # TODO 3: 用正则提取 GitHub 链接（可选，找不到返回 ""）
github = re.search(r'https?://(github\.com)/[\w.+-]+/[\w.+-]+',text).group() # 替换这里

print(phone,email,github)


skills=re.findall(r'(?<=技能)[\w]+(?=项目经历|实习经历|自我评价)',"".join(text.split()))
print(skills)

raw="1.xxx 2.yyy"
parts=re.split(r'\d\.',raw)
if parts:
    print(parts)
experience=[p.strip() for p in parts if p.strip()]
print(experience[0])

name={"Poject":"项目经历","Internship":"实习经历","Self-Evaluation":"自我评价"}
title=list(name.values())
print(title)
