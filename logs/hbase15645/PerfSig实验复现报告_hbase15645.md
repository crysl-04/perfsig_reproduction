# PerfSig 实验复现报告

**实验人员：** [您的姓名]  
**实验日期：** 2025/12/3  
**实验目标：** 复现PerfSig论文中的系统日志异常模式检测和因果分析  
**选择的Bug：** HBase Bug 15645

---

## 一、环境配置

### 1.1 环境信息
- **操作系统：** Windows 11
- **Python版本：** 3.8
- **虚拟环境：** Conda (logprocessing)
- **项目路径：** `c:\Users\Administrator\Desktop\test\PerfSig`

### 1.2 依赖包安装
成功安装以下依赖包：
- numpy
- scikit-learn
- editdistance
- distance
- prefixspan
- gensim
- sklearn-som
- **matplotlib** （步骤2需要）
- **scipy** （步骤4需要）

### 1.3 配置完成状态
✅ 环境配置成功  
✅ 所有必需依赖包已安装  
✅ 虚拟环境正常运行

---

## 二、数据完整性检查

### 2.1 问题发现
在准备运行实验时，发现原计划使用的hadoop9106缺少必需的 `9106.out` 文件（函数调用追踪文件），导致无法从头运行dappertrace.py生成函数时间序列。

### 2.2 数据完整性统计

#### ✅ 有完整数据的bug（共7个）

| Bug ID | 系统 | .out文件 | 预生成pickle | 状态 |
|--------|------|---------|-------------|------|
| **hbase15645** | HBase | ✅ 15645.out | ✅ | **本次实验使用** |
| hbase17341 | HBase | ✅ 17341.out | ✅ | 完整 |
| hdfs1490 | HDFS | ✅ 1490.out | ✅ | 完整 |
| hdfs4301 | HDFS | ✅ 1490.out | ✅ | 完整 |
| hdfs7005 | HDFS | ✅ 7005.out | ✅ | 完整 |
| mapreduce3862 | MapReduce | ✅ 3862.out | ✅ | 完整 |
| mapreduce4089 | MapReduce | ✅ 4089.out | ✅ | 完整 |

#### ❌ 缺少.out文件的bug（共4个）

| Bug ID | 系统 | .out文件 | 预生成pickle | 说明 |
|--------|------|---------|-------------|------|
| hadoop9106 | Hadoop | ❌ | ✅ functimevector-9106.pickle<br>✅ logseq-9106.pickle | 仅可用于验证步骤4 |
| hadoop11252 | Hadoop | ❌ | ✅ logseq-11252.pickle | 部分可用 |
| hbase2066 | HBase | ❌ | ❌ | 不可用 |
| mapreduce5066 | MapReduce | ❌ | ✅ functimevector-5066.pickle<br>✅ logseq-5066.pickle | 仅可用于验证步骤4 |

### 2.3 解决方案
切换到有完整数据的 **hbase15645** 进行实验，该bug包含所有必需文件，可以完整演示实验流程。

---

## 三、实验一：系统日志异常模式检测和因果分析

### 3.1 选择的Bug：HBase15645

**Bug信息：**
- **系统：** HBase
- **Bug ID：** 15645
- **数据位置：** `logs/hbase15645/`
- **工作负载时间窗口：** 
  - 开始时间：1619146866000 (23:01:06)
  - 结束时间：1619146923000 (23:02:03)
  - 持续时间：57秒
- **采样间隔：** 1000ms (1秒)

**可用文件：**
- ✅ 15645.out - 函数调用追踪文件
- ✅ 15645-mix.log - 混合日志
- ✅ 15645-normal.log - 正常日志
- ✅ 15645-tableput.log - 特定工作负载日志
- ✅ 15645-workload.log - 工作负载日志
- ✅ dappertrace.py - 生成函数时间序列脚本
- ✅ getLogSequence.py - 生成日志序列时间序列脚本
- ✅ mi.py - 因果分析脚本

---

## 四、实验步骤详细记录

### 步骤1：日志异常模式检测（已完成）

**脚本：** `logs/logprocessing.py`  
**状态：** ✅ 已成功运行  
**输出：** 生成了 `preprocess.log` 文件

**功能说明：**
- 日志语义分组
- 频繁序列挖掘
- 异常模式识别

---

### 步骤2：生成函数时间序列

**脚本：** `logs/hbase15645/dappertrace.py`

#### 配置参数：
```python
workloadstart = 1619146866000  # 工作负载开始时间
workloadend = 1619146923000    # 工作负载结束时间
interval = 1000                # 采样间隔 1秒
```

#### 遇到的问题及解决：

**问题1：** 缺少matplotlib依赖
```
ModuleNotFoundError: No module named 'matplotlib'
```
**解决方案：**
```bash
conda activate logprocessing
pip install matplotlib scipy
```

**问题2：** 文件路径错误
```
FileNotFoundError: [Errno 2] No such file or directory: '15645.out'
```
**原因：** 脚本使用相对路径，但从项目根目录运行时路径不正确

**解决方案：** 修改脚本中的文件路径
```python
# 修改前
f = open("15645.out")
# 修改后
f = open("logs/hbase15645/15645.out")

# 输出文件也需要修改
# 修改前
with open('functimevector-15645.pickle', 'wb') as handle:
# 修改后
with open('logs/hbase15645/functimevector-15645.pickle', 'wb') as handle:
```

#### 运行命令：
```bash
conda activate logprocessing
python logs\hbase15645\dappertrace.py
```

#### 输出结果：
✅ 成功生成 `functimevector-15645.pickle`

**识别到的函数（共7个）：**
1. RecoverableZookeeper.exists
2. RecoverableZookeeper.getData
3. MasterService.IsMasterRunning
4. RpcClientImpl.tracedWriteRequest
5. MasterService.CreateTable
6. MasterService.getProcedureResult
7. **HBase15645** （根因函数）

每个函数的时间向量长度：57个时间点（对应57秒的工作负载）

---

### 步骤3：生成日志序列时间序列

**脚本：** `logs/hbase15645/getLogSequence.py`

#### 配置参数：
```python
workstart = 1619146866000  # 工作负载开始时间
workend = 1619146923000    # 工作负载结束时间
interval = 1000            # 采样间隔 1秒

# 异常日志的起止时间（5个异常时间段）
start = [1619146866196, 1619146877824, 1619146889449, 1619146901117, 1619146912712]
end = [1619146867387, 1619146879036, 1619146890665, 1619146902264, 1619146913913]
```

#### 遇到的问题及解决：

**问题：** 输出文件路径需要修改
```python
# 修改前
with open('logseq-15645.pickle', 'wb') as handle:
# 修改后
with open('logs/hbase15645/logseq-15645.pickle', 'wb') as handle:
```

#### 运行命令：
```bash
conda activate logprocessing
python logs\hbase15645\getLogSequence.py
```

#### 输出结果：
✅ 成功生成 `logseq-15645.pickle`

**日志序列时间向量：**
- 长度：57个时间点
- 非零值数量：5个（对应5个异常时间段）
- 显示了异常日志序列在时间轴上的分布

**可视化输出：** 弹出图表显示日志序列的时间序列（关闭图表后脚本继续）

---

### 步骤4：因果分析

**脚本：** `logs/hbase15645/mi.py`

#### 配置参数：
```python
workloadstart = 1619146866000
workloadend = 1619146923000
interval = 1000

# 根因函数名称（用于验证）
if func == 'HBase15645':
    causenum = idx
```

#### 遇到的问题及解决：

**问题1：** 缺少jpype模块
```
ModuleNotFoundError: No module named 'jpype'
```
**解决方案：** 发现jpype在脚本中被导入但未使用，注释掉该导入
```python
# from jpype import *  # Not used in this script
```

**问题2：** 文件路径需要修改
```python
# 修改前
with open('logseq-15645.pickle', 'rb') as handle:
with open('functimevector-15645.pickle', 'rb') as handle:

# 修改后
with open('logs/hbase15645/logseq-15645.pickle', 'rb') as handle:
with open('logs/hbase15645/functimevector-15645.pickle', 'rb') as handle:
```

#### 运行命令：
```bash
conda activate logprocessing
python logs\hbase15645\mi.py
```

#### 输出结果：

**基本信息：**
- 调用的函数总数：7个
- 根因函数索引：6 (HBase15645)

**1. 互信息（Mutual Information）分析结果：**

| 函数名称 | 互信息值 | 排名 |
|---------|---------|------|
| HBase15645 | **1.0000** | **1** ⭐ |
| MasterService.CreateTable | 0.8278 | 2 |
| RpcClientImpl.tracedWriteRequest | 0.7727 | 3 |
| RecoverableZookeeper.exists | 0.7104 | 4 |
| MasterService.getProcedureResult | 0.6926 | 5 |
| RecoverableZookeeper.getData | 0.6665 | 6 |
| MasterService.IsMasterRunning | 0.6195 | 7 |

- ✅ **根因函数排名：第1名**
- 📊 **比平均值高：32.34%**

**2. 皮尔逊相关系数（Pearson Correlation）分析结果：**
- ✅ **根因函数排名：第1名**
- 📊 **比平均值高：12.52%**

**3. 斯皮尔曼相关系数（Spearman Correlation）分析结果：**
- ✅ **根因函数排名：第1名**
- 📊 **比平均值高：20.85%**

**因果分析用时：** 0.061秒

**可视化输出：** 
- 弹出图表显示日志序列和根因函数的时间序列对比
- 蓝色线：日志序列执行时间
- 红色线：根因函数执行时间
- 两条线高度相关，验证了因果关系

---

## 五、实验结果分析

### 5.1 成功指标

✅ **所有步骤均成功完成**
- 步骤1：日志异常模式检测 - 成功
- 步骤2：生成函数时间序列 - 成功
- 步骤3：生成日志序列时间序列 - 成功  
- 步骤4：因果分析 - 成功

✅ **根因识别准确**
- 三种因果分析方法（互信息、皮尔逊相关、斯皮尔曼相关）**全部成功识别根因函数**
- 根因函数 `HBase15645` 在所有方法中均排名**第1**

✅ **结果可靠性高**
- 互信息值1.0000表示完全相关
- 显著高于平均值（12.52% - 32.34%）
- 可视化图表直观显示强相关性

### 5.2 关键发现

**1. 方法有效性：**
- PerfSig方法能够成功从7个候选函数中准确识别根因
- 互信息分析效果最好（比平均值高32.34%）
- 三种方法结果一致，验证了方法的稳定性

**2. 时间序列特征：**
- 工作负载持续57秒，采样得到57个时间点
- 识别出5个异常时间段
- 根因函数的时间序列与异常日志序列高度吻合

**3. 实际应用价值：**
- 分析速度快（0.061秒）
- 结果清晰易懂
- 排名机制便于定位问题

---

## 六、遇到的问题和解决方案总结

### 6.1 环境相关问题

| 问题 | 解决方案 | 经验教训 |
|-----|---------|---------|
| 缺少matplotlib/scipy | `pip install matplotlib scipy` | 提前检查所有依赖 |
| jpype安装失败 | 发现未使用，注释掉导入 | 检查是否真正需要某个库 |
| 虚拟环境未激活 | 命令前加`conda activate logprocessing` | 始终确认环境已激活 |

### 6.2 代码相关问题

| 问题 | 解决方案 | 经验教训 |
|-----|---------|---------|
| 文件路径错误 | 修改为从项目根目录的相对路径 | 理解脚本的工作目录 |
| 文件不存在 | 检查数据完整性，切换bug | 先验证数据再开始实验 |
| Windows命令语法 | 使用分号`;`而非`&&` | 熟悉目标平台的命令 |

### 6.3 数据相关问题

| 问题 | 解决方案 | 经验教训 |
|-----|---------|---------|
| hadoop9106缺少.out文件 | 切换到hbase15645 | 提前检查数据完整性 |
| 部分bug不完整 | 整理完整性统计表 | 做好数据清单管理 |

---

## 七、实验流程总结

### 7.1 完整命令序列

```bash
# 1. 激活虚拟环境
conda activate logprocessing

# 2. 安装依赖（如需要）
pip install matplotlib scipy

# 3. 步骤1：日志异常模式检测（可选，已在之前完成）
python logs\logprocessing.py

# 4. 步骤2：生成函数时间序列
python logs\hbase15645\dappertrace.py

# 5. 步骤3：生成日志序列时间序列
python logs\hbase15645\getLogSequence.py

# 6. 步骤4：因果分析
python logs\hbase15645\mi.py
```

### 7.2 关键修改文件

**dappertrace.py：**
```python
# 修改输入文件路径
f = open("logs/hbase15645/15645.out")
# 修改输出文件路径
with open('logs/hbase15645/functimevector-15645.pickle', 'wb') as handle:
```

**getLogSequence.py：**
```python
# 修改输出文件路径
with open('logs/hbase15645/logseq-15645.pickle', 'wb') as handle:
```

**mi.py：**
```python
# 注释掉未使用的导入
# from jpype import *
# 修改输入文件路径
with open('logs/hbase15645/logseq-15645.pickle', 'rb') as handle:
with open('logs/hbase15645/functimevector-15645.pickle', 'rb') as handle:
```

---

## 八、实验心得与建议

### 8.1 实验心得

1. **数据准备很重要**
   - 提前检查数据完整性可避免中途更换
   - 完整的.out文件对实验至关重要

2. **环境配置需仔细**
   - 虚拟环境管理避免依赖冲突
   - 按需安装依赖，不必一次性全部安装

3. **问题解决有章法**
   - 仔细阅读错误信息
   - 分析代码逻辑找到根本原因
   - 先尝试简单方案（如注释未用代码）

4. **实验记录要详细**
   - 记录每个步骤的命令和结果
   - 记录遇到的问题和解决方案
   - 方便后续复现和向老师汇报

### 8.2 对老师汇报的建议

**汇报要点：**
1. ✅ 成功复现了PerfSig论文实验
2. ✅ 发现了部分数据不完整的问题并妥善解决
3. ✅ 三种因果分析方法都准确识别了根因函数
4. ✅ 理解了整个系统性能问题分析的流程

**可展示内容：**
- 数据完整性统计表
- 完整的实验步骤和命令
- 因果分析的输出结果
- 可视化图表（时间序列对比）
- 遇到的问题和解决方案

**进一步工作（可选）：**
- 对比不同bug的分析结果
- 尝试调整采样间隔参数
- 运行实验二（系统指标异常检测）

---

## 九、附录

### 9.1 实验环境详情

```
操作系统: Windows 11
Python: 3.8
工作目录: c:\Users\Administrator\Desktop\test\PerfSig

已安装包:
- numpy==1.24.3
- scikit-learn (latest)
- matplotlib==3.7.5
- scipy==1.10.1
- editdistance
- distance
- prefixspan
- gensim
- sklearn-som
```

### 9.2 生成的文件

```
logs/hbase15645/
├── 数据文件
│   ├── functimevector-15645.pickle      # 函数时间序列向量（步骤2生成）
│   └── logseq-15645.pickle              # 日志序列时间向量（步骤3生成）
│
├── 可视化图表（高清PNG，300 DPI）
│   ├── logsequence_timeseries.png       # 日志序列时间图（步骤3生成）
│   └── causal_analysis_result.png       # 因果分析结果图（步骤4生成）
│
├── 文本输出结果
│   └── causal_analysis_output.txt       # 完整分析输出（步骤4生成）
│
└── 文档
    └── 实验结果文件清单.md              # 本次实验的所有文件说明
```

**图片说明：**

1. **logsequence_timeseries.png** - 日志序列时间序列图
   - 展示了5个异常时间段的分布
   - 蓝色方块标记的线图
   - 用于直观理解异常模式

2. **causal_analysis_result.png** - 因果分析核心结果
   - 蓝色线：异常日志序列
   - 红色线：根因函数执行时间
   - 两线高度重叠，直观验证因果关系
   - **这是向老师汇报的关键图表**

3. **causal_analysis_output.txt** - 完整分析输出
   - 包含所有7个函数的互信息值
   - 三种因果分析方法的详细结果
   - 根因函数的排名和统计数据
   - 可用于详细分析和写报告

4. **实验结果文件清单.md** - 结果文件说明文档
   - 详细说明每个文件的用途
   - 提供向老师汇报的建议
   - 包含常见问题解答

### 9.3 参考文档

- `EXPERIMENT_GUIDE.md` - 详细实验指南
- `SETUP_ENVIRONMENT.md` - 环境配置指南
- `README` - 项目说明
- `docs/` - 项目文档目录

---

## 十、结论

本次实验成功复现了PerfSig论文中的系统日志异常模式检测和因果分析方法。通过对HBase Bug 15645的完整分析流程，验证了该方法的有效性：

1. ✅ **方法有效：** 三种因果分析方法均成功识别根因函数，排名第1
2. ✅ **结果准确：** 互信息值1.0000，显著高于其他函数
3. ✅ **效率高：** 分析用时仅0.061秒
4. ✅ **易于理解：** 可视化结果清晰直观

实验过程中遇到的问题都得到了妥善解决，积累了宝贵的实验经验。这些经验对于理解论文方法、掌握实验技能都有重要意义。

---

**报告创建时间：** 2025/12/3 上午9:42  
**报告更新时间：** 2025/12/3 上午9:58  
**实验状态：** ✅ 完成
