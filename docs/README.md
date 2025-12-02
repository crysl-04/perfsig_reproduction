# 项目文档索引

欢迎来到日志分析项目的文档中心！本文档提供了项目中所有主要文件的详细解析和使用指南。

---

## 📚 文档目录

### 核心模块文档

#### 1. [logprocessing.py 解析](./logprocessing_解析.md)
**功能：** 日志异常模式检测和频繁序列挖掘  
**位置：** `logs/logprocessing.py`  
**主要内容：**
- 日志预处理和时间戳提取
- 日志模式提取（可变参数替换）
- 多种聚类方法（Word2Vec、SOM、DBSCAN等）
- 频繁序列模式挖掘（PrefixSpan算法）

**适用场景：** 从原始日志中提取异常模式，识别频繁出现的日志序列

---

#### 2. [dappertrace.py 解析](./dappertrace_解析.md)
**功能：** 从函数调用追踪文件生成函数时间序列  
**位置：** `logs/{bugid}/dappertrace.py` 和 `metrics/{bugid}/dappertrace.py`  
**主要内容：**
- 解析函数调用追踪文件（.out文件）
- 提取函数名、开始时间、执行时间
- 将函数执行时间映射到固定时间窗口
- 生成每个函数的时间序列向量

**适用场景：** 将离散的函数调用事件转换为连续的时间序列，用于后续分析

---

#### 3. [getLogSequence.py 解析](./getLogSequence_解析.md)
**功能：** 生成日志序列时间序列  
**位置：** `logs/{bugid}/getLogSequence.py`  
**主要内容：**
- 定义异常日志序列的起止时间
- 将异常时间段映射到固定时间窗口
- 计算每个时间窗口内异常日志序列的执行时间
- 生成时间序列向量并可视化

**适用场景：** 为因果分析准备目标变量（异常日志序列的时间序列）

---

#### 4. [mi.py 解析](./mi_解析.md)
**功能：** 因果分析 - 识别根因函数  
**位置：** `logs/{bugid}/mi.py` 和 `metrics/{bugid}/mi.py`  
**主要内容：**
- 读取函数时间序列和异常目标时间序列
- 数据归一化处理
- 三种相关性分析方法：
  - 互信息（Mutual Information）
  - 皮尔逊相关系数（Pearson Correlation）
  - 斯皮尔曼相关系数（Spearman Correlation）
- 函数排名和根因识别
- 结果可视化

**适用场景：** 识别导致异常的根本原因函数

---

#### 5. [drawseries.py 解析](./drawseries_解析.md)
**功能：** 从系统指标数据生成CPU利用率时间序列  
**位置：** `metrics/{bugid}/drawseries.py`  
**主要内容：**
- 解析系统指标工作负载文件（.txt文件）
- 提取时间戳和CPU利用率数据
- 生成CSV格式的时间序列文件
- 可视化CPU利用率趋势

**适用场景：** 为系统指标异常分析准备数据

---

## 🔄 工作流程

### 日志分析流程（logs目录）

```
1. logprocessing.py
   ↓ 提取日志模式，识别异常序列
   
2. dappertrace.py
   ↓ 生成函数时间序列
   
3. getLogSequence.py
   ↓ 生成日志序列时间序列
   
4. mi.py
   ↓ 因果分析，识别根因函数
```

### 系统指标分析流程（metrics目录）

```
1. drawseries.py
   ↓ 生成CPU利用率时间序列
   
2. dappertrace.py
   ↓ 生成函数时间序列
   
3. mi.py
   ↓ 因果分析，识别根因函数
```

---

## 📁 项目结构

```
log-analysis/
├── docs/                          # 文档目录
│   ├── README.md                  # 本文档（文档索引）
│   ├── logprocessing_解析.md      # logprocessing.py详细解析
│   ├── dappertrace_解析.md        # dappertrace.py详细解析
│   ├── getLogSequence_解析.md      # getLogSequence.py详细解析
│   ├── mi_解析.md                 # mi.py详细解析
│   └── drawseries_解析.md         # drawseries.py详细解析
│
├── logs/                          # 日志分析相关
│   ├── logprocessing.py           # 日志异常模式检测主程序
│   └── {bugid}/                   # 每个bug的数据目录
│       ├── {bugid}-normal.log     # 正常日志
│       ├── {bugid}-mix.log        # 混合日志
│       ├── {bugid}.out            # 函数调用追踪
│       ├── dappertrace.py         # 生成函数时间序列
│       ├── getLogSequence.py      # 生成日志序列时间序列
│       ├── mi.py                  # 因果分析
│       ├── functimevector-{bugid}.pickle  # 函数时间序列（生成）
│       └── logseq-{bugid}.pickle  # 日志序列时间序列（生成）
│
├── metrics/                       # 系统指标分析相关
│   └── {bugid}/                   # 每个bug的数据目录
│       ├── {bugid}-workload.txt  # 原始系统指标数据
│       ├── {bugid}.out            # 函数调用追踪
│       ├── drawseries.py          # 生成系统指标时间序列
│       ├── dappertrace.py         # 生成函数时间序列
│       ├── mi.py                  # 因果分析
│       ├── {bugid}-cpu.csv        # CPU时间序列（生成）
│       └── functimevector-{bugid}.pickle  # 函数时间序列（生成）
│
├── README                         # 项目说明
├── EXPERIMENT_GUIDE.md            # 实验指南
└── SETUP_ENVIRONMENT.md           # 环境设置指南
```

---

## 🚀 快速开始

### 1. 日志异常模式检测

```bash
# 步骤1：修改logprocessing.py中的文件路径
cd logs
python logprocessing.py

# 步骤2：进入具体bug目录
cd hadoop9106

# 步骤3：生成函数时间序列
python dappertrace.py

# 步骤4：生成日志序列时间序列
python getLogSequence.py

# 步骤5：执行因果分析
python mi.py
```

### 2. 系统指标异常分析

```bash
# 步骤1：进入具体bug目录
cd metrics/hadoop6133

# 步骤2：生成CPU利用率时间序列
python drawseries.py

# 步骤3：生成函数时间序列
python dappertrace.py

# 步骤4：执行因果分析
python mi.py
```

---

## 📖 文档使用指南

### 如何阅读文档

1. **从总览开始：** 先阅读本文档，了解项目整体结构
2. **按需深入：** 根据你的任务，阅读对应的详细文档
3. **参考示例：** 每个文档都包含使用示例和常见问题

### 文档结构

每个详细文档包含：
- **文件概述：** 功能说明和适用场景
- **依赖库说明：** 所需的Python库
- **核心功能详解：** 每个函数的详细说明
- **使用步骤：** 实际操作指南
- **关键参数调整：** 参数说明和调整建议
- **常见问题：** FAQ和解决方案
- **代码优化建议：** 改进方向

---

## 🔧 关键概念

### 时间序列

时间序列是将连续事件离散化为固定时间窗口的数据表示。每个时间窗口对应一个值，表示该窗口内的累计执行时间或指标值。

**示例：**
```python
# 时间窗口：每1秒一个窗口
# 函数A的时间序列：[0, 150, 200, 0, 50, ...]
# 表示：第1秒执行0ms，第2秒执行150ms，第3秒执行200ms，...
```

### 归一化

归一化是将数据缩放到统一范围的过程，用于消除量纲影响，使不同函数的时间序列可以进行比较。

**方法：** L2范数归一化
```python
norm = x / ||x||
```

### 相关性分析

通过计算函数时间序列与异常目标之间的相关性，识别可能导致异常的函数。

**三种方法：**
1. **互信息：** 衡量相互依赖程度（非线性）
2. **皮尔逊相关：** 衡量线性相关性
3. **斯皮尔曼相关：** 衡量单调相关性

---

## 📝 注意事项

### 1. 时间窗口一致性

**重要：** 所有脚本必须使用相同的：
- `workloadstart` / `workstart`
- `workloadend` / `workend`
- `interval`（采样间隔）

否则时间序列长度不一致，无法进行相关性分析。

### 2. 文件路径

每个脚本中的文件路径需要根据实际的bug ID进行修改：
```python
# 示例
f = open("9106.out")  # 改为实际的bug ID
```

### 3. 根因函数设置

在 `mi.py` 中，如果已知根因函数（用于验证），需要设置：
```python
if func == 'IPCConnect':  # 改为实际的根因函数名
    causenum = idx
```

---

## 🐛 常见问题

### Q1: 如何确定时间窗口参数？

**A:** 
- 查看日志文件或工作负载文件中的时间戳
- 确保包含完整的异常时间段
- 包含异常前后的正常时间段（用于对比）

### Q2: 如何确定异常日志序列的时间段？

**A:**
- 使用 `logprocessing.py` 自动发现
- 手动分析日志文件
- 结合系统监控数据

### Q3: 三种相关性分析方法的结果不一致怎么办？

**A:**
- 优先考虑互信息的结果（更通用）
- 如果怀疑是线性关系，参考皮尔逊相关
- 综合分析排名靠前的几个函数

### Q4: 如何验证分析结果的正确性？

**A:**
- 查看根因函数的排名
- 查看具体的相关系数值
- 可视化时间序列，直观对比
- 结合领域知识进行验证

---

## 📚 相关资源

### 项目文件

- [README](../README) - 项目基本说明
- [EXPERIMENT_GUIDE.md](../EXPERIMENT_GUIDE.md) - 实验指南
- [SETUP_ENVIRONMENT.md](../SETUP_ENVIRONMENT.md) - 环境设置指南

### 外部资源

- **PrefixSpan算法：** 频繁序列模式挖掘
- **Word2Vec：** 词向量模型
- **SOM：** 自组织映射神经网络
- **DBSCAN：** 基于密度的聚类算法

---

## 🔄 文档更新日志

- **2025/12/2：** 创建初始文档集
  - logprocessing.py 解析
  - dappertrace.py 解析
  - getLogSequence.py 解析
  - mi.py 解析
  - drawseries.py 解析
  - 项目文档索引

---

## 💡 贡献指南

如果你发现文档中的错误或需要补充的内容，请：

1. 检查现有文档是否已涵盖相关内容
2. 提供清晰的修改建议
3. 包含示例代码或使用场景

---

## 📧 联系方式

如有问题或建议，请参考项目的其他文档或联系项目维护者。

---

**文档版本：** 1.0  
**最后更新：** 2025/12/2  
**维护者：** AI Assistant

