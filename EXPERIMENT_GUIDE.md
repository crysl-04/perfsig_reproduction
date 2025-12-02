# PerfSig 实验指南

## 项目简介

PerfSig 是一个用于系统性能问题分析的工具，主要功能包括：
1. 系统日志异常模式检测和因果分析
2. 系统指标异常检测和因果分析

通过分析日志和系统指标的时间序列，识别性能问题的根本原因。

---

## 项目结构

```
PerfSig/
├── logs/                    # 日志分析相关
│   ├── logprocessing.py    # 日志异常模式检测主程序
│   ├── hadoop9106/         # 示例bug数据
│   ├── hbase2066/
│   ├── hdfs1490/
│   └── ...
├── metrics/                 # 系统指标分析相关
│   ├── hadoop6133/         # 示例bug数据
│   ├── cassandra7330/
│   └── ...
└── README                   # 项目说明文档
```

### Bug数据文件说明

#### logs 文件夹中每个bug包含：
- `{bugid}-mix.log` - 混合日志（包含正常和异常运行）
- `{bugid}-normal.log` - 正常运行日志
- `{bugid}-workload.log` - 工作负载日志（部分bug）
- `{bugid}.out` - 函数调用追踪文件
- `dappertrace.py` - 生成函数时间序列脚本
- `getLogSequence.py` - 生成日志序列时间序列脚本
- `mi.py` - 因果分析脚本
- `functimevector-{bugid}.pickle` - 函数时间向量（生成文件）
- `logseq-{bugid}.pickle` - 日志序列时间向量（生成文件）

#### metrics 文件夹中每个bug包含：
- `{bugid}-workload.txt` - 原始系统指标数据
- `{bugid}-cpu.csv` - CPU时间序列（生成文件）
- `{bugid}.out` - 函数调用追踪文件
- `drawseries.py` - 生成系统指标时间序列脚本
- `dappertrace.py` - 生成函数时间序列脚本
- `mi.py` - 因果分析脚本
- `functimevector-{bugid}.pickle` - 函数时间向量（生成文件）

---

## 实验一：系统日志异常模式检测和因果分析

### 实验目标
从系统日志中识别异常模式，并通过因果分析找到导致异常的根因函数。

### 实验步骤

#### 步骤1：日志异常模式检测（可选）

```bash
cd logs
```

**修改配置：**
- 打开 `logprocessing.py`
- 修改第45行附近的文件路径：
  ```python
  filepath = "/path/to/your/log/file.log"  # 改为实际日志文件路径
  ```

**运行：**
```bash
python logprocessing.py
```

**功能说明：**
- 对日志进行语义分组
- 使用频繁序列挖掘发现异常模式
- 支持多种聚类方法（可在main函数中取消注释尝试）：
  - 基于变量的聚类 (`clustervar`)
  - 基于TF-IDF的聚类 (`clusteridf`, `dbidf`)
  - 基于词嵌入的聚类 (`dbemb`, `splitonworkload`)
  - HDP主题模型 (`gettopics`)

#### 步骤2：生成函数时间序列

```bash
cd logs/hadoop9106  # 以hadoop9106为例
```

**修改配置：**
- 打开 `dappertrace.py`
- 确认工作负载时间窗口：
  ```python
  workloadstart = 1617984807000  # 开始时间戳
  workloadend = 1617984860000    # 结束时间戳
  ```
- 确认采样间隔：
  ```python
  interval = 1000  # 1000ms = 1秒
  ```

**运行：**
```bash
python dappertrace.py
```

**输出：**
- `functimevector-9106.pickle` - 每个函数的时间序列向量
- 控制台显示所有函数名及其时间向量

#### 步骤3：生成日志序列时间序列

```bash
cd logs/hadoop9106
```

**修改配置：**
- 打开 `getLogSequence.py`
- 设置工作负载时间窗口：
  ```python
  workstart = 1617984807000
  workend = 1617984860000
  ```
- 设置异常日志的起止时间：
  ```python
  start = [1617984807000, 1617984819000, ...]  # 异常开始时间列表
  end = [1617984809000, 1617984821000, ...]    # 异常结束时间列表
  ```

**运行：**
```bash
python getLogSequence.py
```

**输出：**
- `logseq-9106.pickle` - 日志序列的时间向量
- 可视化图表（可选）

#### 步骤4：因果分析

```bash
cd logs/hadoop9106
```

**修改配置：**
- 打开 `mi.py`
- 设置根因函数名称（用于评估）：
  ```python
  if func == 'IPCConnect':  # 改为实际的根因函数名
      causenum = idx
  ```

**运行：**
```bash
python mi.py
```

**输出结果：**
1. **互信息（Mutual Information）分析**
   - 显示每个函数与异常日志序列的互信息值
   - 排序结果
   - 根因函数的排名

2. **皮尔逊相关系数（Pearson Correlation）分析**
   - 线性相关性分析
   - 根因函数排名

3. **斯皮尔曼相关系数（Spearman Correlation）分析**
   - 单调相关性分析
   - 根因函数排名

4. **可视化图表**
   - 日志序列和根因函数的时间序列对比图

**结果解读：**
- 排名越高的函数越可能是根本原因
- 比较三种方法的结果，找出一致性高的候选函数
- 查看具体的相关系数/互信息值

---

## 实验二：系统指标异常检测和因果分析

### 实验目标
分析系统指标（如CPU使用率）的异常，并找到导致异常的根因函数。

### 实验步骤

#### 步骤1：生成系统指标时间序列

```bash
cd metrics/hadoop6133  # 以hadoop6133为例
```

**修改配置：**
- 打开 `drawseries.py`
- 确认输入文件名：
  ```python
  f = open("hadoop6133-workload.txt")
  ```

**运行：**
```bash
python drawseries.py
```

**输出：**
- `hadoop6133-cpu.csv` - CPU利用率时间序列
- 可视化图表

#### 步骤2：生成函数时间序列

```bash
cd metrics/hadoop6133
```

**配置和运行方式与实验一步骤2相同**

**注意：** 根据具体bug调整 `dappertrace.py` 中的：
- `workloadstart` 和 `workloadend`
- 输出文件名

#### 步骤3：因果分析

```bash
cd metrics/hadoop6133
```

**修改配置：**
- 打开 `mi.py`（metrics版本与logs版本类似）
- 设置根因函数名称
- 确保正确读取CPU时间序列和函数时间序列

**运行：**
```bash
python mi.py
```

**输出结果：**
- 与实验一类似，显示每个函数与CPU异常之间的因果关系
- 识别导致CPU异常的根因函数

---

## 核心技术说明

### 1. 时间序列构建
- **采样间隔**：默认1000ms（1秒）
- **窗口化**：将连续事件离散化为固定时间窗口
- **归一化**：使用L2范数归一化，消除量纲影响

### 2. 日志模式提取
- **基于编辑距离的聚类**：使用DBSCAN算法
- **词嵌入方法**：Word2Vec + SOM聚类
- **TF-IDF方法**：基于词频-逆文档频率
- **变量聚类**：基于日志中的可变参数

### 3. 因果分析方法
- **互信息（MI）**：衡量两个变量之间的依赖程度
- **皮尔逊相关**：衡量线性相关性
- **斯皮尔曼相关**：衡量单调相关性

### 4. 异常序列挖掘
- **频繁模式挖掘**：使用PrefixSpan算法
- **时间间隔分析**：基于统计阈值分组
- **闭合序列提取**：减少冗余模式

---

## 环境要求

### Python依赖包
```bash
pip install numpy
pip install scikit-learn
pip install gensim
pip install editdistance
pip install distance
pip install prefixspan
pip install matplotlib
pip install scipy
pip install sklearn-som
```

### Python版本
- 推荐 Python 3.6+

---

## 常见问题

### Q1: 如何确定时间窗口（workloadstart/workloadend）？
**A:** 根据日志文件或工作负载文件中的时间戳确定：
- 查看日志文件的第一条和最后一条记录的时间
- 或者根据已知的异常发生时间段设定
- 时间戳格式为毫秒级Unix时间戳

### Q2: 如何确定异常日志的起止时间？
**A:** 
- 手动分析日志，找出异常模式出现的时间段
- 或者使用 `logprocessing.py` 自动发现异常序列
- 在 `getLogSequence.py` 中设置 `start` 和 `end` 列表

### Q3: 采样间隔如何选择？
**A:**
- 默认1000ms（1秒）适合大多数场景
- 如果事件密集，可以减小到500ms或更小
- 如果事件稀疏，可以增大到2000ms或更大
- 需要在时间分辨率和数据稀疏性之间平衡

### Q4: 根因函数名如何确定？
**A:**
- 如果已知根因（用于验证），在 `mi.py` 中设置
- 如果未知，可以不设置，直接查看排名最高的函数
- 也可以结合多个bug的结果进行交叉验证

### Q5: 三种因果分析方法的结果不一致怎么办？
**A:**
- 优先考虑互信息的结果（更通用）
- 如果怀疑是线性关系，参考皮尔逊相关
- 如果是单调关系，参考斯皮尔曼相关
- 综合分析排名靠前的几个函数

---

## 实验示例

### 完整实验流程示例（以hadoop9106为例）

```bash
# 1. 日志异常模式检测（可选）
cd logs
# 修改 logprocessing.py 中的文件路径
python logprocessing.py

# 2. 进入具体bug目录
cd hadoop9106

# 3. 生成函数时间序列
# 修改 dappertrace.py 的时间窗口设置
python dappertrace.py

# 4. 生成日志序列时间序列
# 修改 getLogSequence.py 的时间设置
python getLogSequence.py

# 5. 执行因果分析
# 修改 mi.py 的根因函数名
python mi.py

# 查看结果
# - 控制台输出显示排名和相关系数
# - 弹出可视化图表
```

---

## 扩展实验

### 实验1：比较不同聚类方法的效果
在 `logprocessing.py` 的 main 函数中，尝试不同的聚类方法：
```python
# 方法1：基于变量聚类
labels = clustervar(logentries, 50)

# 方法2：基于TF-IDF
labels = dbidf(logentries)

# 方法3：基于词嵌入
wordemb = getallembedding(logentries)
labels = splitonworkload(wordemb, logentries)
```
比较不同方法检测到的异常模式。

### 实验2：调整采样间隔的影响
修改 `interval` 参数（如500ms, 1000ms, 2000ms），观察对因果分析结果的影响。

### 实验3：跨bug分析
对多个bug执行相同的分析流程，找出共同的根因模式。

---

## 参考文献

本项目实现了以下论文中的方法：
- 日志异常检测
- 因果关系分析
- 性能问题诊断

---

## 联系方式

如有问题，请参考项目的 GitHub 仓库：
https://github.com/jhe16/PerfSig.git

---

**文档版本：** 1.0  
**最后更新：** 2025/12/2



