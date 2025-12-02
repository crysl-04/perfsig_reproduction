# getLogSequence.py 详细解析文档

## 文件概述

`getLogSequence.py` 是用于生成日志序列时间序列的脚本。该脚本根据异常日志的时间段，构建一个时间序列向量，表示每个时间窗口内异常日志序列的执行时间。

**主要功能：**
1. 定义异常日志序列的起止时间
2. 将异常时间段映射到固定时间窗口
3. 计算每个时间窗口内异常日志序列的执行时间
4. 生成时间序列向量
5. 保存为pickle文件并可视化

**适用场景：**
- 日志异常模式检测
- 异常时间段分析
- 与函数时间序列进行相关性分析

---

## 依赖库说明

```python
import matplotlib.pyplot as plt  # 数据可视化
import csv                        # CSV处理（未使用）
import matplotlib.ticker as ticker  # 坐标轴格式化
import pickle                     # 数据序列化存储
```

---

## 核心功能详解

### 1. 时间窗口配置

**关键参数：**

```python
workstart = 1617984807000  # 工作负载开始时间（毫秒级Unix时间戳）
workend = 1617984860000    # 工作负载结束时间（毫秒级Unix时间戳）
interval = 1000            # 采样间隔（毫秒），默认1秒
```

**参数说明：**
- `workstart`: 分析的时间窗口起始点
- `workend`: 分析的时间窗口结束点
- `interval`: 时间序列的采样间隔，默认1000ms（1秒）

---

### 2. 异常日志序列时间定义

**核心配置：**

```python
start = [1617984807000, 1617984819000, 1617984832000, 1617984844000, 1617984856000]
end = [1617984809000, 1617984821000, 1617984833000, 1617984845000, 1617984857000]
```

**数据结构：**
- `start`: 异常日志序列的开始时间列表（毫秒级时间戳）
- `end`: 异常日志序列的结束时间列表（毫秒级时间戳）
- 两个列表长度必须相同，每个 `(start[i], end[i])` 对表示一个异常时间段

**示例说明：**
```
异常时间段1: 1617984807000 - 1617984809000 (持续2秒)
异常时间段2: 1617984819000 - 1617984821000 (持续2秒)
异常时间段3: 1617984832000 - 1617984833000 (持续1秒)
...
```

---

### 3. 时间序列向量初始化

**初始化代码：**

```python
timevector = [0 for _ in range(int((workend - workstart) / interval))]
```

**说明：**
- 创建一个全零列表，长度为时间窗口数量
- 长度 = `(workend - workstart) / interval`
- 每个元素对应一个时间窗口，初始值为0

**示例：**
```python
# 如果 workstart=1000, workend=6000, interval=1000
# 则 timevector = [0, 0, 0, 0, 0]  # 5个时间窗口
```

---

### 4. 时间序列构建算法

**核心算法：**

```python
for i in range(len(start)):
    time = start[i]  # 从异常开始时间开始
    while time < end[i]:  # 直到异常结束时间
        # 计算当前时间所在的时间窗口索引
        idx = int((time - workstart) / interval)
        
        # 计算当前时间窗口内的执行时间
        # 取 min(窗口结束时间, 异常结束时间) - 当前时间
        timevector[idx] = min(
            (idx + 1) * interval + workstart, 
            end[i]
        ) - time
        
        # 移动到下一个时间窗口
        time = (idx + 1) * interval + workstart
```

**算法说明：**
1. **遍历异常时间段：** 对每个异常时间段进行处理
2. **跨窗口处理：** 如果异常时间段跨越多个时间窗口，会按比例分配到各个窗口
3. **累加机制：** 如果多个异常时间段落在同一时间窗口，会累加执行时间

**示例计算：**
```
假设：
- workstart = 1000
- interval = 1000 (1秒)
- 异常时间段: start=1500, end=3500 (持续2秒)

时间窗口分配：
- 窗口0 (1000-2000): 500ms (2000-1500)
- 窗口1 (2000-3000): 1000ms (完整1秒)
- 窗口2 (3000-4000): 500ms (3500-3000)

结果: timevector = [500, 1000, 500, 0, 0]
```

---

### 5. 数据输出和可视化

**保存数据：**

```python
with open('logseq-{bugid}.pickle', 'wb') as handle:
    pickle.dump(timevector, handle, protocol=pickle.HIGHEST_PROTOCOL)
```

**输出文件：**
- `logseq-{bugid}.pickle`: 包含日志序列时间序列的列表
  - 格式：整数列表，单位为毫秒
  - 长度：`(workend - workstart) / interval`

**可视化：**

```python
x_values = list(range(workstart, workend, interval))

fig, ax = plt.subplots(1, 1)
ax.plot(x_values, timevector, 's-', color='b')
ax.set_xlabel("Timestamp", fontsize=30)
ax.set_ylabel("Log sequence's total execution time", fontsize=30)
ax.legend(loc="best")
plt.xticks(fontsize=20)
plt.yticks(fontsize=20)
plt.show()
```

**可视化说明：**
- X轴：时间戳（毫秒）
- Y轴：日志序列的执行时间（毫秒）
- 图表类型：散点连线图（'s-'）

---

## 使用步骤

### 步骤1：配置时间窗口

修改脚本中的时间参数：
```python
workstart = 1617984807000  # 改为实际开始时间
workend = 1617984860000     # 改为实际结束时间
interval = 1000             # 根据需要调整采样间隔
```

### 步骤2：定义异常时间段

根据日志分析结果，定义异常日志序列的起止时间：
```python
start = [1617984807000, 1617984819000, ...]  # 异常开始时间列表
end = [1617984809000, 1617984821000, ...]    # 异常结束时间列表
```

**如何确定异常时间段？**
1. 使用 `logprocessing.py` 进行日志模式提取和频繁序列挖掘
2. 手动分析日志文件，找出异常模式出现的时间段
3. 结合系统监控数据，确定异常发生的时间窗口

### 步骤3：运行脚本

```bash
cd logs/hadoop9106  # 进入对应的bug目录
python getLogSequence.py
```

### 步骤4：检查输出

- 控制台会打印时间序列向量
- 生成 `logseq-{bugid}.pickle` 文件
- 弹出可视化图表窗口

---

## 关键参数调整

### 1. 采样间隔（interval）

**影响：**
- **较小值（如500ms）：** 时间分辨率高，能更精确地定位异常时间点
- **较大值（如2000ms）：** 时间分辨率低，数据更平滑，但可能丢失细节

**建议：**
- 默认1000ms（1秒）适合大多数场景
- 如果异常持续时间短，可以减小到500ms
- 如果异常持续时间长，可以增大到2000ms

### 2. 异常时间段定义

**原则：**
- 包含完整的异常日志序列
- 避免包含正常日志
- 如果异常有多个阶段，分别定义每个阶段

**示例：**
```python
# 单个异常阶段
start = [1617984807000]
end = [1617984809000]

# 多个异常阶段
start = [1617984807000, 1617984819000, 1617984832000]
end = [1617984809000, 1617984821000, 1617984833000]
```

---

## 常见问题

### Q1: 如何确定异常时间段？

**A:** 方法：
1. **使用logprocessing.py：** 运行日志模式提取，识别异常模式
2. **手动分析：** 查看日志文件，找出异常日志出现的时间
3. **结合监控：** 参考系统监控数据（CPU、内存等）确定异常时间窗口

### Q2: 时间序列中的值代表什么？

**A:** 每个值表示对应时间窗口内**异常日志序列的总执行时间**，单位为毫秒。

### Q3: 为什么某些时间窗口的值为0？

**A:** 表示该时间窗口内没有异常日志序列执行，或者异常时间段没有覆盖该窗口。

### Q4: 如何处理重叠的异常时间段？

**A:** 脚本会自动累加。如果两个异常时间段有重叠，重叠部分的时间会被累加到对应的时间窗口。

### Q5: 时间序列的长度如何计算？

**A:** 
```python
length = (workend - workstart) / interval
```
例如：`(1617984860000 - 1617984807000) / 1000 = 53` 个时间窗口

---

## 与dappertrace.py的配合使用

这两个脚本生成的时间序列会被 `mi.py` 用于因果分析：

**数据流：**
```
dappertrace.py → functimevector-{bugid}.pickle (函数时间序列)
getLogSequence.py → logseq-{bugid}.pickle (日志序列时间序列)
         ↓
      mi.py (因果分析)
         ↓
    根因函数识别
```

**时间窗口一致性：**
- 两个脚本必须使用相同的 `workstart`、`workend` 和 `interval`
- 确保时间序列长度一致，才能进行相关性分析

---

## 输出数据的使用

生成的时间序列文件会被 `mi.py` 使用：

```python
# 在mi.py中读取
with open('logseq-9106.pickle', 'rb') as handle:
    logseq = pickle.load(handle)

# 与函数时间序列进行相关性分析
# 识别导致异常日志序列的根因函数
```

---

## 代码优化建议

### 1. 添加输入验证

```python
if len(start) != len(end):
    raise ValueError("start and end lists must have the same length")

if any(s >= e for s, e in zip(start, end)):
    raise ValueError("start time must be less than end time")
```

### 2. 参数化配置

可以将时间参数提取为命令行参数：
```python
import sys
workstart = int(sys.argv[1])
workend = int(sys.argv[2])
```

### 3. 添加日志输出

```python
import logging
logging.info(f"Processing {len(start)} anomaly periods")
logging.info(f"Time vector length: {len(timevector)}")
```

### 4. 支持配置文件

可以读取配置文件来定义异常时间段：
```python
import json
with open('anomaly_periods.json') as f:
    config = json.load(f)
    start = config['start']
    end = config['end']
```

---

## 总结

`getLogSequence.py` 是日志分析流程中的重要环节，它将异常日志序列转换为时间序列数据，为后续的因果分析提供了目标变量。

**核心价值：**
- 将异常日志序列映射到时间序列
- 支持多个异常时间段的处理
- 为根因分析提供目标变量

**适用场景：**
- 异常检测和定位
- 日志序列分析
- 与函数调用的相关性分析

---

**文档版本：** 1.0  
**最后更新：** 2025/12/2  
**相关文件：** `dappertrace.py`, `mi.py`, `logprocessing.py`

