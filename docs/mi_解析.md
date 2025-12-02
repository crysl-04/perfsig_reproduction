# mi.py 详细解析文档

## 文件概述

`mi.py` 是用于因果分析的核心脚本，通过计算函数时间序列与异常目标（日志序列或系统指标）之间的相关性，识别导致异常的根因函数。

**主要功能：**
1. 读取函数时间序列和异常目标时间序列
2. 数据归一化处理
3. 计算三种相关性指标：
   - 互信息（Mutual Information）
   - 皮尔逊相关系数（Pearson Correlation）
   - 斯皮尔曼相关系数（Spearman Correlation）
4. 对函数进行排名，识别根因函数
5. 可视化分析结果

**适用场景：**
- 日志异常根因分析（logs版本）
- 系统指标异常根因分析（metrics版本）

---

## 依赖库说明

```python
import matplotlib.pyplot as plt      # 数据可视化
import csv                            # CSV文件处理
import pickle                         # 数据序列化
from sklearn import metrics           # 机器学习指标（互信息）
from sklearn.preprocessing import normalize  # 数据归一化
import numpy as np                    # 数值计算
from scipy.stats import pearsonr      # 皮尔逊相关系数
from scipy.stats import spearmanr      # 斯皮尔曼相关系数
import matplotlib.ticker as ticker     # 坐标轴格式化
```

---

## 核心功能详解

### 1. 数据加载

#### logs版本的数据加载

```python
# 读取日志序列时间序列
with open('logseq-9106.pickle', 'rb') as handle:
    logseq = pickle.load(handle)

# 读取函数调用时间向量
with open('functimevector-9106.pickle', 'rb') as handle:
    functimevec = pickle.load(handle)
```

#### metrics版本的数据加载

```python
# 读取CPU利用率
cpu = []
time = []
with open('hadoop6133-cpu.csv') as csv_file:
    csv_reader = csv.reader(csv_file, delimiter=',')
    for row in csv_reader:
        cpu.append(float(row[1]))
        time.append(row[0])

# 读取函数调用时间向量
with open('functimevector-6133.pickle', 'rb') as handle:
    functimevector = pickle.load(handle)
```

**数据结构：**
- `logseq` / `cpu`: 目标变量的时间序列（列表）
- `functimevec` / `functimevector`: 字典，键为函数名，值为时间序列列表

---

### 2. 时间窗口配置

#### logs版本

```python
workloadstart = 1617984807000  # 工作负载开始时间
workloadend = 1617984860000     # 工作负载结束时间
interval = 1000                 # 采样间隔（1秒）
```

#### metrics版本

```python
workloadstart = 1620413330000   # 工作负载开始时间
bugtrigger = 1620413419000      # Bug触发时间
bugend = 1620413454000          # Bug结束时间
workloadend = 1620413529000     # 工作负载结束时间

# 计算时间窗口索引
cutstart = int((bugtrigger - workloadstart)/1000)
cutend = int((workloadend - bugtrigger)/1000)
triggertime = int((bugtrigger - workloadstart) / 1000)
```

**说明：**
- metrics版本会提取bug触发前后的时间段进行分析
- 使用时间窗口索引来切片数据

---

### 3. 数据预处理

#### 函数时间序列提取

```python
timevector = []
names = []
idx = 0
causenum = 0  # 根因函数的索引

for func in functimevec:
    timevector.append(functimevec[func])
    names.append(func)
    if func == 'IPCConnect':  # 设置根因函数名（用于验证）
        causenum = idx
    idx += 1
```

**说明：**
- 将字典转换为列表格式，便于索引
- 记录根因函数的索引，用于后续验证分析结果

#### 数据归一化

```python
def normalization(inputlist):
    tmp = np.array(inputlist)
    norm = normalize(tmp[:,np.newaxis], axis=0).ravel()
    return norm
```

**归一化方法：**
- 使用L2范数归一化：`norm = x / ||x||`
- 将数据缩放到单位长度，消除量纲影响
- 保留数据的相对关系

**应用：**
```python
# 归一化函数时间序列
funccause = []
funcname = []
for j in range(len(timevector)):
    funcname.append(names[j])
    cause = []
    for i in timevector[j]:
        cause.append(int(i))
    funccause.append(normalization(cause))

# 归一化目标变量
lognorm = normalization(logseq)  # logs版本
# 或
cpunorm = normalization(cpuchange)  # metrics版本
```

---

### 4. 因果分析方法

#### 方法1：互信息（Mutual Information）

**原理：**
- 衡量两个变量之间的相互依赖程度
- 不要求线性关系，能捕获非线性关系
- 值越大，表示两个变量越相关

**实现：**
```python
result = []
for cause in funccause: 
    subresult = metrics.normalized_mutual_info_score(cause, lognorm)
    print("Mutual information: %.4f " % (subresult))
    result.append(float(subresult))
```

**输出：**
- 每个函数与目标变量的互信息值
- 值范围：0到1，1表示完全相关

#### 方法2：皮尔逊相关系数（Pearson Correlation）

**原理：**
- 衡量两个变量之间的线性相关性
- 值范围：-1到1
- 绝对值越大，线性相关性越强

**实现：**
```python
pvalueresult = []
for cause in funccause: 
    pvalue, _ = pearsonr(cause, lognorm)
    print("person coefficient: %.4f " % (abs(pvalue)))
    pvalueresult.append(abs(pvalue))
```

**说明：**
- 使用绝对值，只关心相关性的强度，不关心方向
- 适合检测线性关系

#### 方法3：斯皮尔曼相关系数（Spearman Correlation）

**原理：**
- 基于秩的相关系数
- 衡量两个变量的单调关系（不要求线性）
- 对异常值不敏感

**实现：**
```python
corrresult = []
for cause in funccause: 
    corr, _ = spearmanr(cause, lognorm)
    print("Spearmans correlation: %.4f " % (abs(corr)))
    corrresult.append(abs(corr))
```

**说明：**
- 适合检测单调关系
- 对非线性但单调的关系也能检测

---

### 5. 结果排名和分析

**排名算法：**

```python
# 对结果进行排序
npresult = np.array(result)
sortidx = np.argsort(npresult)  # 从小到大排序的索引

# 计算平均值
avg = np.average(result)

# 查找根因函数的排名
for i in range(len(sortidx)):
    if sortidx[i] == causenum:
        break

# 输出排名（从高到低）
rank = len(sortidx) - i
print('the rank of root cause function is: ' + str(rank))

# 计算相对于平均值的提升百分比
print('xx percent higher than average: ' + str((result[causenum]/avg - 1) * 100))
```

**排名说明：**
- 排名1表示相关性最高（最可能是根因）
- 排名越高，相关性越强
- 同时输出相对于平均值的提升百分比

---

### 6. 可视化（logs版本）

```python
timeline = list(range(workloadstart, workloadend, interval))

fig, ax = plt.subplots(1, 1)
ax.plot(timeline, logseq, color='b', label='Log sequence')
ax.plot(timeline, timevector[causenum], color='r', label='root cause function')
ax.legend(fontsize=20)
ax.set_xlabel("Timestamp", fontsize=30)
ax.set_ylabel("Time vectors (ms)", fontsize=30)
plt.xticks(fontsize=20)
plt.yticks(fontsize=20)
plt.show()
```

**可视化内容：**
- 蓝色线：日志序列时间序列
- 红色线：根因函数的时间序列
- 用于直观对比两者的时间关系

---

### 7. metrics版本的特殊处理

#### CPU数据过滤

```python
# 提取bug触发前后的时间段
cpuepisode = cpu[(triggertime-cutstart) : (triggertime+cutend)]

# 使用Butterworth滤波器过滤噪声
b, a = signal.butter(3, 0.5)
cpufigure = signal.filtfilt(b, a, cpuepisode)
```

**说明：**
- 只分析bug触发前后的时间段
- 使用低通滤波器去除高频噪声
- 保留趋势信息

#### CPU斜率计算（可选）

```python
cpuslope = []
for i in range(len(cpufigure)-1):
    cpuslope.append(cpufigure[i+1] - cpufigure[i])
cpuslope.append(cpuslope[-1])
```

**说明：**
- 计算CPU利用率的变化率
- 可用于检测CPU的突变点

---

## 使用步骤

### logs版本使用步骤

#### 步骤1：准备数据文件

确保当前目录下有：
- `logseq-{bugid}.pickle`: 日志序列时间序列
- `functimevector-{bugid}.pickle`: 函数时间序列

#### 步骤2：配置参数

```python
workloadstart = 1617984807000  # 改为实际开始时间
workloadend = 1617984860000     # 改为实际结束时间
interval = 1000                 # 采样间隔

# 设置根因函数名（用于验证）
if func == 'IPCConnect':  # 改为实际的根因函数名
    causenum = idx
```

#### 步骤3：运行脚本

```bash
cd logs/hadoop9106
python mi.py
```

#### 步骤4：查看结果

- 控制台输出三种相关性分析的结果
- 显示每个函数的排名
- 弹出可视化图表

---

### metrics版本使用步骤

#### 步骤1：准备数据文件

确保当前目录下有：
- `{bugid}-cpu.csv`: CPU利用率数据
- `functimevector-{bugid}.pickle`: 函数时间序列

#### 步骤2：配置参数

```python
workloadstart = 1620413330000
bugtrigger = 1620413419000
bugend = 1620413454000
workloadend = 1620413529000

# 设置根因函数名
if func == 'hadoop6133':  # 改为实际的根因函数名
    causenum = idx
```

#### 步骤3：运行脚本

```bash
cd metrics/hadoop6133
python mi.py
```

---

## 结果解读

### 1. 互信息结果

**解读：**
- 值接近1：函数与异常高度相关
- 值接近0：函数与异常无关
- 排名靠前的函数更可能是根因

**示例输出：**
```
Mutual information: 0.8234
the rank of root cause function is: 1
xx percent higher than average: 245.67%
```

### 2. 皮尔逊相关系数结果

**解读：**
- 适合检测线性关系
- 如果互信息高但皮尔逊相关低，可能是非线性关系

### 3. 斯皮尔曼相关系数结果

**解读：**
- 适合检测单调关系
- 对异常值不敏感

### 4. 综合分析

**建议：**
- 优先考虑互信息的结果（更通用）
- 如果三种方法都显示某个函数排名靠前，该函数很可能是根因
- 查看具体的相关系数值，而不仅仅是排名

---

## 关键参数调整

### 1. 采样间隔（interval）

**影响：**
- 必须与 `dappertrace.py` 和 `getLogSequence.py` 中的间隔一致
- 影响时间序列的分辨率

### 2. 归一化方法

**当前方法：** L2范数归一化
- 优点：保留相对关系，消除量纲影响
- 缺点：可能放大噪声

**替代方法：**
- Min-Max归一化：`(x - min) / (max - min)`
- Z-score标准化：`(x - mean) / std`

### 3. 滤波器参数（metrics版本）

```python
b, a = signal.butter(3, 0.5)  # 3阶，截止频率0.5
```

**调整：**
- 阶数越高，滤波效果越强，但可能过度平滑
- 截止频率越低，过滤的噪声越多，但可能丢失细节

---

## 常见问题

### Q1: 为什么根因函数的排名不是第一？

**A:** 可能原因：
1. 设置的根因函数名不正确
2. 该函数确实不是主要根因
3. 时间窗口设置不当，没有包含关键时间段
4. 数据质量问题

### Q2: 三种方法的结果不一致怎么办？

**A:** 
- 优先考虑互信息的结果（更通用）
- 如果怀疑是线性关系，参考皮尔逊相关
- 如果是单调关系，参考斯皮尔曼相关
- 综合分析排名靠前的几个函数

### Q3: 如何确定根因函数名？

**A:**
- 如果已知根因（用于验证），在代码中设置
- 如果未知，可以不设置，直接查看排名最高的函数
- 也可以结合多个bug的结果进行交叉验证

### Q4: 归一化是否必要？

**A:** 是的，归一化很重要：
- 消除不同函数执行时间的量纲差异
- 使相关性计算更准确
- 如果不归一化，执行时间长的函数可能总是排名靠前

### Q5: metrics版本为什么要过滤CPU数据？

**A:**
- 去除高频噪声，保留趋势信息
- 使相关性分析更准确
- 如果不过滤，噪声可能影响相关性计算

---

## 代码优化建议

### 1. 添加命令行参数

```python
import sys
bugid = sys.argv[1]
root_cause_func = sys.argv[2] if len(sys.argv) > 2 else None
```

### 2. 支持批量分析

```python
bug_list = ['9106', '5066', '4089']
for bugid in bug_list:
    # 分析每个bug
    pass
```

### 3. 结果导出

```python
import json
results = {
    'mutual_info_rank': rank1,
    'pearson_rank': rank2,
    'spearman_rank': rank3
}
with open('results.json', 'w') as f:
    json.dump(results, f)
```

### 4. 添加统计信息

```python
print(f"Total functions analyzed: {len(funcname)}")
print(f"Average correlation: {avg:.4f}")
print(f"Top 5 functions: {top5_names}")
```

---

## 总结

`mi.py` 是根因分析的核心脚本，通过多种相关性分析方法，识别导致异常的根因函数。

**核心价值：**
- 自动识别根因函数，减少人工分析时间
- 使用多种方法，提高分析准确性
- 提供可视化，便于理解结果

**适用场景：**
- 系统性能问题诊断
- 异常根因定位
- 函数级别的性能分析

**分析流程：**
```
函数时间序列 + 异常目标时间序列
         ↓
    数据归一化
         ↓
  三种相关性分析
         ↓
    函数排名
         ↓
  根因函数识别
```

---

**文档版本：** 1.0  
**最后更新：** 2025/12/2  
**相关文件：** `dappertrace.py`, `getLogSequence.py`, `drawseries.py`

