# dappertrace.py 详细解析文档

## 文件概述

`dappertrace.py` 是用于从函数调用追踪文件（`.out`文件）中提取函数执行时间序列的脚本。该脚本将函数调用追踪数据转换为时间序列向量，用于后续的因果分析。

**主要功能：**
1. 解析函数调用追踪文件（JSON格式）
2. 提取函数名、开始时间、执行时间
3. 将函数执行时间映射到固定时间窗口
4. 生成每个函数的时间序列向量
5. 保存为pickle文件供后续分析使用

**适用场景：**
- 日志分析（logs目录下的bug数据）
- 系统指标分析（metrics目录下的bug数据）

---

## 依赖库说明

```python
import matplotlib.pyplot as plt  # 可视化（可选）
import csv                        # CSV处理（未使用）
import pickle                     # 序列化数据存储
```

---

## 核心功能详解

### 1. 文件读取和解析

**输入文件格式：**
- 文件：`{bugid}.out`（如 `9106.out`）
- 格式：JSON格式的函数调用追踪数据
- 每行包含：函数名、开始时间戳、结束时间戳等信息

**解析逻辑：**
```python
for line in lines:
    if "\"d\":" in line:  # 查找包含函数描述的行
        linesplit = line.split(",\"")
        if " " not in linesplit[4] and int(linesplit[2].split(":")[1]) > workloadstart:
            # 提取函数名
            func = linesplit[4].split(":")
            funcname = eval(func[1])
            
            # 提取开始时间和执行时间
            start = int(linesplit[2].split(":")[1])
            elapsed = int(linesplit[3].split(":")[1]) - start
            
            # 确保执行时间至少为1ms
            if (elapsed == 0):
                elapsed = 1
```

**提取的数据：**
- `functionname`: 函数名列表
- `starttime`: 函数开始执行的时间戳列表（毫秒）
- `executiontime`: 函数执行时间列表（毫秒）

---

### 2. 时间窗口配置

**关键参数：**

```python
workloadstart = 1617984807000  # 工作负载开始时间（毫秒级Unix时间戳）
workloadend = 1617984860000      # 工作负载结束时间（毫秒级Unix时间戳）
interval = 1000                 # 采样间隔（毫秒），默认1秒
```

**参数说明：**
- `workloadstart`: 分析的时间窗口起始点
- `workloadend`: 分析的时间窗口结束点
- `interval`: 时间序列的采样间隔，默认1000ms（1秒）

**时间窗口计算：**
```python
duration = int((workloadend - workloadstart) / interval)
# duration: 时间序列的长度（时间窗口数量）
```

---

### 3. 函数时间序列构建

**核心算法：**

```python
timevector = {}  # 字典：函数名 -> 时间序列列表

for i in range(len(starttime)):
    # 过滤超出时间窗口的函数调用
    if (starttime[i] >= workloadend) or starttime[i] < workloadstart:
        continue
    
    funcname = functionname[i]
    
    # 初始化函数的时间序列（全零）
    if funcname not in timevector:
        timevector[funcname] = [0 for _ in range(duration)]
    
    # 将函数执行时间分配到对应的时间窗口
    time = starttime[i]
    while time < starttime[i] + executiontime[i] and time < workloadend:
        cnt = int((time - workloadstart) / interval)  # 计算当前时间窗口索引
        # 累加函数在当前时间窗口内的执行时间
        timevector[funcname][cnt] += min(
            starttime[i] + executiontime[i], 
            (cnt + 1) * interval + workloadstart
        ) - time
        time = (cnt + 1) * interval + workloadstart  # 移动到下一个时间窗口
```

**算法说明：**
1. **时间窗口分配：** 将函数执行时间按采样间隔分配到不同的时间窗口
2. **跨窗口处理：** 如果函数执行时间跨越多个时间窗口，会按比例分配到各个窗口
3. **累加机制：** 同一函数在同一时间窗口内的多次调用会累加执行时间

**示例：**
```
假设：
- workloadstart = 1000
- interval = 1000 (1秒)
- 函数A在时间1500开始执行，执行时间2500ms

时间窗口分配：
- 窗口0 (1000-2000): 500ms (2000-1500)
- 窗口1 (2000-3000): 1000ms (完整1秒)
- 窗口2 (3000-4000): 1000ms (完整1秒)
- 窗口3 (4000-5000): 0ms (已超出执行时间)
```

---

### 4. 数据输出

**输出格式：**

```python
# 打印每个函数的时间序列
for funcname in timevector:
    print(funcname)
    print(timevector[funcname])

# 保存为pickle文件
with open('functimevector-{bugid}.pickle', 'wb') as handle:
    pickle.dump(timevector, handle, protocol=pickle.HIGHEST_PROTOCOL)
```

**输出文件：**
- `functimevector-{bugid}.pickle`: 包含所有函数时间序列的字典
  - 键：函数名（字符串）
  - 值：时间序列列表（整数列表，单位为毫秒）

**数据结构示例：**
```python
{
    'IPCConnect': [0, 0, 150, 200, 0, 0, ...],
    'getFileInfo': [100, 150, 200, 0, 50, ...],
    ...
}
```

---

## 使用步骤

### 步骤1：配置时间窗口

修改脚本中的时间参数：
```python
workloadstart = 1617984807000  # 改为实际开始时间
workloadend = 1617984860000     # 改为实际结束时间
interval = 1000                 # 根据需要调整采样间隔
```

### 步骤2：确认输入文件

确保当前目录下有对应的 `.out` 文件：
```python
f = open("9106.out")  # 改为实际的bug ID
```

### 步骤3：运行脚本

```bash
cd logs/hadoop9106  # 进入对应的bug目录
python dappertrace.py
```

### 步骤4：检查输出

- 控制台会打印每个函数名及其时间序列
- 生成 `functimevector-{bugid}.pickle` 文件

---

## 关键参数调整

### 1. 采样间隔（interval）

**影响：**
- **较小值（如500ms）：** 时间分辨率高，但数据量大，可能包含更多噪声
- **较大值（如2000ms）：** 时间分辨率低，但数据平滑，适合长期趋势分析

**建议：**
- 默认1000ms（1秒）适合大多数场景
- 如果函数调用频繁，可以减小到500ms
- 如果函数调用稀疏，可以增大到2000ms或更大

### 2. 时间窗口范围

**选择原则：**
- 包含完整的异常时间段
- 包含异常前后的正常时间段（用于对比）
- 避免包含无关的时间段

**示例：**
```python
# 如果异常发生在12:13:27到12:14:20之间
workloadstart = 1617984807000  # 12:13:27
workloadend = 1617984860000     # 12:14:20
```

---

## 常见问题

### Q1: 为什么某些函数的时间序列全为0？

**A:** 可能原因：
1. 该函数在工作负载时间窗口内没有被调用
2. 函数执行时间太短，被过滤掉
3. 函数调用时间戳格式不正确

**解决方法：**
- 检查 `.out` 文件中是否包含该函数的调用记录
- 确认时间窗口设置是否正确

### Q2: 如何处理跨时间窗口的函数执行？

**A:** 脚本已经自动处理了跨窗口的情况。算法会按比例将执行时间分配到各个时间窗口。

### Q3: 时间序列的单位是什么？

**A:** 时间序列中的值表示函数在对应时间窗口内的**累计执行时间**，单位为**毫秒**。

### Q4: 如何验证时间序列的正确性？

**A:** 
1. 检查打印输出的函数名和时间序列
2. 验证时间序列长度：`len(timevector[funcname]) == duration`
3. 对比原始追踪文件，确认关键函数的执行时间是否匹配

---

## 与metrics版本的差异

**logs版本的dappertrace.py：**
- 只处理工作负载时间窗口内的数据
- 输出文件名：`functimevector-{bugid}.pickle`

**metrics版本的dappertrace.py：**
- 可能包含bug触发时间的特殊处理
- 可能有额外的bug注入逻辑（注释掉的代码）
- 其他逻辑基本相同

---

## 输出数据的使用

生成的时间序列文件会被以下脚本使用：

1. **mi.py（因果分析）：**
   ```python
   with open('functimevector-9106.pickle', 'rb') as handle:
       functimevec = pickle.load(handle)
   ```

2. **后续分析：**
   - 与日志序列时间序列进行相关性分析
   - 与系统指标（如CPU）进行相关性分析
   - 识别根因函数

---

## 代码优化建议

### 1. 添加错误处理

```python
try:
    f = open("9106.out")
except FileNotFoundError:
    print("Error: File not found")
    exit(1)
```

### 2. 参数化配置

可以将时间参数提取为命令行参数或配置文件：
```python
import sys
workloadstart = int(sys.argv[1])
workloadend = int(sys.argv[2])
```

### 3. 添加日志输出

```python
import logging
logging.info(f"Processing {len(functionname)} function calls")
```

---

## 总结

`dappertrace.py` 是日志分析流程中的关键步骤，它将原始的函数调用追踪数据转换为结构化的时间序列数据，为后续的因果分析提供了基础。

**核心价值：**
- 将离散的函数调用事件转换为连续的时间序列
- 支持时间窗口化的分析
- 为根因分析提供数据基础

**适用场景：**
- 系统性能问题诊断
- 函数级别的性能分析
- 异常检测和根因定位

---

**文档版本：** 1.0  
**最后更新：** 2025/12/2  
**相关文件：** `getLogSequence.py`, `mi.py`

