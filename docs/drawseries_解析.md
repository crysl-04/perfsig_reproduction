# drawseries.py 详细解析文档

## 文件概述

`drawseries.py` 是用于从系统指标数据文件中提取CPU利用率时间序列的脚本。该脚本解析工作负载文件，提取CPU利用率数据，生成CSV文件并可视化。

**主要功能：**
1. 解析系统指标工作负载文件（`.txt`文件）
2. 提取时间戳和CPU利用率数据
3. 生成CSV格式的时间序列文件
4. 可视化CPU利用率趋势

**适用场景：**
- 系统指标异常检测
- CPU利用率分析
- 为因果分析准备数据

**文件位置：** `metrics/{bugid}/drawseries.py`

---

## 依赖库说明

```python
import matplotlib.pyplot as plt  # 数据可视化
import csv                        # CSV文件写入
import matplotlib.ticker as ticker  # 坐标轴格式化
```

---

## 核心功能详解

### 1. 文件读取和解析

**输入文件格式：**
- 文件：`{bugid}-workload.txt`（如 `hadoop6133-workload.txt`）
- 格式：文本文件，包含时间戳和CPU利用率信息

**解析逻辑：**

```python
f = open("hadoop6133-workload.txt")
lines = f.readlines()
timepoint = []
cpuusage = []

for line in lines:
    # 提取时间戳（包含两个冒号的行）
    if line.count(":", 0, len(line)) == 2:
        timepoint.append(line[:-1])  # 移除换行符
    
    # 提取CPU利用率
    if "cpu utilization:" in line:
        linesplit = line.split(": ")
        print(linesplit[1])
        # 提取数值并移除百分号和换行符
        cpuusage.append(float(linesplit[1][:-2]))
```

**数据提取：**
- `timepoint`: 时间戳列表（字符串格式）
- `cpuusage`: CPU利用率列表（浮点数，百分比）

**示例输入格式：**
```
2021/05/08 14:48:50
cpu utilization: 45.2%
2021/05/08 14:48:51
cpu utilization: 46.8%
...
```

---

### 2. 数据验证和处理

**数据复制（可选）：**

```python
timepoint2 = timepoint[0:]  # 复制时间戳列表
cpuusage2 = cpuusage[0:]    # 复制CPU利用率列表
```

**说明：**
- 保留原始数据，用于后续处理
- 如果需要对数据进行过滤或处理，可以在副本上进行

---

### 3. 数据可视化

**可视化代码：**

```python
tick_spacing = 40  # X轴刻度间隔
fig, ax = plt.subplots(1, 1)
ax.plot(timepoint2, cpuusage2, 's-', color='b', label="Hadoop-6133")
ax.xaxis.set_major_locator(ticker.MultipleLocator(tick_spacing))
ax.set_xlabel("Time")
ax.set_ylabel("CPU Utilization")
ax.legend(loc="best")
plt.show()
```

**可视化参数：**
- `'s-'`: 散点连线图（方形标记）
- `color='b'`: 蓝色
- `tick_spacing=40`: X轴每40个数据点显示一个刻度
- `label`: 图例标签

**图表内容：**
- X轴：时间戳
- Y轴：CPU利用率（百分比）
- 类型：散点连线图

---

### 4. CSV文件生成

**CSV写入代码：**

```python
with open('hadoop6133-cpu.csv', 'w', newline='') as csvfile:
    fieldnames = ['time', 'CPU']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    
    writer.writeheader()  # 写入表头
    for i in range(len(timepoint2)):
        writer.writerow({
            'time': str(timepoint2[i]), 
            'CPU': str(cpuusage2[i])
        })
```

**输出文件格式：**
- 文件名：`{bugid}-cpu.csv`
- 格式：CSV文件，包含两列
  - `time`: 时间戳
  - `CPU`: CPU利用率（百分比）

**示例CSV内容：**
```csv
time,CPU
2021/05/08 14:48:50,45.2
2021/05/08 14:48:51,46.8
2021/05/08 14:48:52,47.5
...
```

---

## 使用步骤

### 步骤1：准备输入文件

确保当前目录下有工作负载文件：
```python
f = open("hadoop6133-workload.txt")  # 改为实际的bug ID
```

### 步骤2：运行脚本

```bash
cd metrics/hadoop6133  # 进入对应的bug目录
python drawseries.py
```

### 步骤3：检查输出

- 控制台会打印CPU利用率数据
- 生成 `{bugid}-cpu.csv` 文件
- 弹出可视化图表窗口

---

## 关键参数调整

### 1. 时间戳格式识别

**当前逻辑：**
```python
if line.count(":", 0, len(line)) == 2:
    timepoint.append(line[:-1])
```

**说明：**
- 通过统计冒号数量来识别时间戳行
- 如果时间戳格式不同，需要调整识别逻辑

**示例调整：**
```python
# 如果时间戳格式为 "2021-05-08 14:48:50"
if ":" in line and "/" not in line:
    timepoint.append(line.strip())
```

### 2. CPU利用率提取

**当前逻辑：**
```python
if "cpu utilization:" in line:
    linesplit = line.split(": ")
    cpuusage.append(float(linesplit[1][:-2]))  # 移除 "%\n"
```

**说明：**
- 假设格式为 "cpu utilization: 45.2%"
- 如果格式不同，需要调整提取逻辑

**示例调整：**
```python
# 如果格式为 "CPU: 45.2"
if "CPU:" in line or "cpu:" in line.lower():
    value = line.split(":")[1].strip()
    cpuusage.append(float(value))
```

### 3. 可视化参数

**刻度间隔：**
```python
tick_spacing = 40  # 根据数据量调整
```

**说明：**
- 数据点多时，增大此值，减少刻度密度
- 数据点少时，减小此值，增加刻度密度

---

## 常见问题

### Q1: 为什么没有提取到数据？

**A:** 可能原因：
1. 文件路径不正确
2. 文件格式与预期不符
3. 时间戳或CPU利用率行的识别逻辑不匹配

**解决方法：**
- 检查输入文件格式
- 打印前几行数据，确认格式
- 调整识别逻辑

### Q2: 时间戳和CPU利用率数量不匹配？

**A:** 可能原因：
1. 文件中某些行格式不正确
2. 数据缺失

**解决方法：**
```python
# 添加验证
if len(timepoint) != len(cpuusage):
    print(f"Warning: timepoint count ({len(timepoint)}) != cpuusage count ({len(cpuusage)})")
    # 取较小值
    min_len = min(len(timepoint), len(cpuusage))
    timepoint = timepoint[:min_len]
    cpuusage = cpuusage[:min_len]
```

### Q3: CSV文件格式不正确？

**A:** 检查：
1. 文件编码（确保是UTF-8）
2. 分隔符（当前使用逗号）
3. 数据格式（时间戳和数值）

### Q4: 可视化图表不显示？

**A:** 可能原因：
1. matplotlib后端问题
2. 数据为空

**解决方法：**
```python
# 检查数据
print(f"Data points: {len(timepoint2)}")
if len(timepoint2) == 0:
    print("Error: No data to plot")
else:
    plt.show()
```

---

## 与mi.py的配合使用

生成的CSV文件会被 `mi.py` 使用：

```python
# 在mi.py中读取
cpu = []
time = []
with open('hadoop6133-cpu.csv') as csv_file:
    csv_reader = csv.reader(csv_file, delimiter=',')
    for row in csv_reader:
        cpu.append(float(row[1]))
        time.append(row[0])
```

**数据流：**
```
drawseries.py → {bugid}-cpu.csv
         ↓
      mi.py (因果分析)
         ↓
  根因函数识别
```

---

## 代码优化建议

### 1. 添加错误处理

```python
try:
    f = open("hadoop6133-workload.txt")
except FileNotFoundError:
    print("Error: File not found")
    exit(1)
```

### 2. 支持多种文件格式

```python
import os
if os.path.exists("hadoop6133-workload.txt"):
    filename = "hadoop6133-workload.txt"
elif os.path.exists("hadoop6133-workload.csv"):
    filename = "hadoop6133-workload.csv"
    # 使用CSV解析逻辑
```

### 3. 添加数据验证

```python
# 验证数据有效性
if len(timepoint) == 0:
    raise ValueError("No timepoint data found")
if len(cpuusage) == 0:
    raise ValueError("No CPU usage data found")

# 验证数据范围
if any(cpu < 0 or cpu > 100 for cpu in cpuusage):
    print("Warning: CPU usage values out of range [0, 100]")
```

### 4. 支持命令行参数

```python
import sys
bugid = sys.argv[1] if len(sys.argv) > 1 else "hadoop6133"
filename = f"{bugid}-workload.txt"
```

### 5. 添加日志输出

```python
import logging
logging.info(f"Processing {len(timepoint)} data points")
logging.info(f"CPU usage range: {min(cpuusage):.2f}% - {max(cpuusage):.2f}%")
```

---

## 扩展功能

### 1. 支持其他系统指标

可以扩展脚本以支持其他指标：
```python
memory_usage = []
if "memory utilization:" in line:
    # 提取内存利用率
    pass
```

### 2. 数据过滤

可以添加数据过滤功能：
```python
# 过滤异常值
cpuusage_filtered = [c for c in cpuusage if 0 <= c <= 100]

# 平滑处理
from scipy import signal
cpuusage_smooth = signal.savgol_filter(cpuusage, window_length=5, polyorder=2)
```

### 3. 多指标可视化

可以同时可视化多个指标：
```python
fig, (ax1, ax2) = plt.subplots(2, 1)
ax1.plot(timepoint, cpuusage, label='CPU')
ax2.plot(timepoint, memory_usage, label='Memory')
```

---

## 总结

`drawseries.py` 是系统指标分析流程中的第一步，它将原始的工作负载数据转换为结构化的CSV格式，为后续的因果分析提供了目标变量。

**核心价值：**
- 提取系统指标时间序列
- 生成标准化的CSV格式
- 提供可视化预览

**适用场景：**
- 系统性能监控
- CPU利用率分析
- 为根因分析准备数据

**数据流程：**
```
原始工作负载文件 (.txt)
         ↓
    数据解析和提取
         ↓
    CSV文件生成 (.csv)
         ↓
    可视化预览
         ↓
    供mi.py使用
```

---

**文档版本：** 1.0  
**最后更新：** 2025/12/2  
**相关文件：** `mi.py`, `dappertrace.py`

