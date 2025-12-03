# 如何运行其他Bug的完整实验

**目的：** 复制hbase15645的成功经验到其他bug  
**参考模板：** logs/hbase15645文件夹

---

## 一、可以运行完整实验的Bug清单

根据数据完整性检查，以下7个bug有完整的.out文件，可以运行完整流程：

| Bug ID | 系统 | 数据位置 | 推荐度 | 备注 |
|--------|------|---------|-------|------|
| ✅ hbase15645 | HBase | logs/hbase15645/ | ⭐⭐⭐⭐⭐ | 已完成 |
| hdfs1490 | HDFS | logs/hdfs1490/ | ⭐⭐⭐⭐⭐ | **推荐下一个** |
| mapreduce3862 | MapReduce | logs/mapreduce3862/ | ⭐⭐⭐⭐⭐ | 推荐 |
| hbase17341 | HBase | logs/hbase17341/ | ⭐⭐⭐⭐ | 可选 |
| hdfs7005 | HDFS | logs/hdfs7005/ | ⭐⭐⭐⭐ | 可选 |
| mapreduce4089 | MapReduce | logs/mapreduce4089/ | ⭐⭐⭐⭐ | 可选 |
| hdfs4301 | HDFS | logs/hdfs4301/ | ⭐⭐⭐ | 数据与1490重复 |

**建议顺序：**
1. hdfs1490（第一推荐）
2. mapreduce3862（第二推荐）
3. hbase17341（可选）

---

## 二、完整实验流程（以hdfs1490为例）

### 步骤0：准备工作

#### 0.1 检查文件完整性
```bash
# 进入目录
cd logs/hdfs1490

# 检查必需文件是否存在
dir
```

**必需文件：**
- ✅ 1490.out（函数调用追踪文件，最关键）
- ✅ dappertrace.py
- ✅ getLogSequence.py
- ✅ mi.py
- ✅ 至少一个日志文件（如1490-mix.log）

#### 0.2 查看现有配置

**查看dappertrace.py的时间窗口：**
```bash
# 用记事本或VSCode打开
notepad dappertrace.py
```

找到这几行：
```python
workloadstart = ?????  # 查看设置的开始时间
workloadend = ?????    # 查看设置的结束时间
interval = 1000        # 采样间隔，通常是1000ms
```

**查看getLogSequence.py的异常时间：**
```python
workstart = ?????
workend = ?????
start = [?????, ?????, ...]  # 异常开始时间列表
end = [?????, ?????, ...]    # 异常结束时间列表
```

**查看mi.py的根因函数名：**
```python
if func == '???':  # 查看根因函数名
    causenum = idx
```

---

### 步骤1：修改脚本文件路径

#### 1.1 修改dappertrace.py

**需要修改的地方：**

```python
# 修改输入文件路径
# 原来可能是：
f = open("1490.out")
# 改为：
f = open("logs/hdfs1490/1490.out")

# 修改输出文件路径
# 原来可能是：
with open('functimevector-1490.pickle', 'wb') as handle:
# 改为：
with open('logs/hdfs1490/functimevector-1490.pickle', 'wb') as handle:
```

#### 1.2 修改getLogSequence.py

```python
# 修改输出文件路径
# 原来可能是：
with open('logseq-1490.pickle', 'wb') as handle:
# 改为：
with open('logs/hdfs1490/logseq-1490.pickle', 'wb') as handle:

# 添加图片保存（可选但推荐）
# 在plt.show()之前添加：
plt.savefig('logs/hdfs1490/logsequence_timeseries.png', dpi=300, bbox_inches='tight')
print("Figure saved to: logs/hdfs1490/logsequence_timeseries.png")
```

#### 1.3 修改mi.py

```python
# 修改输入文件路径
# 原来可能是：
with open('logseq-1490.pickle', 'rb') as handle:
with open('functimevector-1490.pickle', 'rb') as handle:
# 改为：
with open('logs/hdfs1490/logseq-1490.pickle', 'rb') as handle:
with open('logs/hdfs1490/functimevector-1490.pickle', 'rb') as handle:

# 注释掉jpype导入（如果有）
# from jpype import *
改为：
# from jpype import *  # Not used in this script

# 添加图片保存
# 在plt.show()之前添加：
plt.savefig('logs/hdfs1490/causal_analysis_result.png', dpi=300, bbox_inches='tight')
print("\nFigure saved to: logs/hdfs1490/causal_analysis_result.png")
```

---

### 步骤2：运行实验

#### 2.1 激活环境
```bash
conda activate logprocessing
```

#### 2.2 运行步骤2：生成函数时间序列
```bash
python logs\hdfs1490\dappertrace.py
```

**预期输出：**
- 显示识别到的函数名称和时间向量
- 生成functimevector-1490.pickle

#### 2.3 运行步骤3：生成日志序列时间序列
```bash
python logs\hdfs1490\getLogSequence.py
```

**预期输出：**
- 显示日志序列时间向量
- 生成logseq-1490.pickle
- 保存logsequence_timeseries.png（如果添加了保存代码）
- 弹出图表窗口（关闭后继续）

#### 2.4 运行步骤4：因果分析
```bash
python logs\hdfs1490\mi.py
```

**预期输出：**
- 显示互信息分析结果
- 显示三种方法的排名
- 保存causal_analysis_result.png（如果添加了保存代码）
- 弹出图表窗口

#### 2.5 保存完整输出（可选）
```bash
python logs\hdfs1490\mi.py > logs\hdfs1490\causal_analysis_output.txt 2>&1
```

---

### 步骤3：整理结果

#### 3.1 创建实验报告
复制hbase15645的报告模板，修改：
- Bug编号：hbase15645 → hdfs1490
- 函数数量、时间点等数据
- 结果数据

#### 3.2 创建运行记录
记录本次运行的：
- 运行时间
- 识别到的函数
- 互信息值排名
- 根因函数是否正确识别

---

## 三、快速运行脚本

### 方法1：手动运行（推荐，便于学习）

按照上面的步骤，逐步修改和运行。

### 方法2：批量运行（适合熟练后）

创建一个批处理脚本（run_experiment.bat）：

```batch
@echo off
echo ========================================
echo Running experiment for %1
echo ========================================

echo Step 2: Generating function time series...
conda activate logprocessing
python logs\%1\dappertrace.py

echo.
echo Step 3: Generating log sequence time series...
python logs\%1\getLogSequence.py

echo.
echo Step 4: Causal analysis...
python logs\%1\mi.py > logs\%1\causal_analysis_output.txt 2>&1

echo.
echo ========================================
echo Experiment completed for %1
echo Results saved in logs\%1\
echo ========================================
```

**使用方法：**
```bash
run_experiment.bat hdfs1490
run_experiment.bat mapreduce3862
```

---

## 四、不同Bug的特殊配置

### hdfs1490

**预期配置：**
- 工作负载时间窗口：需查看脚本中的设置
- 根因函数名：可能是HDFS相关的函数名
- 异常时间段：需查看getLogSequence.py

**特点：**
- HDFS系统bug
- 涉及分布式文件系统操作

### mapreduce3862

**预期配置：**
- 工作负载时间窗口：需查看脚本中的设置
- 根因函数名：可能是MapReduce相关的函数名
- 异常时间段：需查看getLogSequence.py

**特点：**
- MapReduce系统bug
- 涉及分布式计算框架

### hbase17341

**预期配置：**
- 与hbase15645类似
- 同样是HBase系统

**优势：**
- 可以与hbase15645对比
- 看HBase bug的共同模式

---

## 五、实验对比分析

运行多个bug后，可以进行对比分析：

### 5.1 创建对比表格

| Bug ID | 系统 | 函数数量 | 根因排名 | 互信息值 | 分析时间 |
|--------|------|---------|---------|---------|---------|
| hbase15645 | HBase | 7 | 1 | 1.0000 | 0.06s |
| hdfs1490 | HDFS | ? | ? | ? | ? |
| mapreduce3862 | MapReduce | ? | ? | ? | ? |

### 5.2 对比分析要点

1. **方法稳定性：**
   - 三种方法在不同bug上是否都能识别根因？
   - 排名是否一致？

2. **系统差异：**
   - 不同系统（HBase、HDFS、MapReduce）的bug有何特点？
   - 函数数量、时间序列长度是否有差异？

3. **准确性验证：**
   - 互信息值是否都很高？
   - 是否有识别失败的情况？

---

## 六、常见问题处理

### Q1：运行时提示文件路径错误

**解决方案：**
- 确认从项目根目录运行命令
- 检查脚本中的文件路径是否正确修改
- 使用绝对路径或正确的相对路径

### Q2：生成的pickle文件找不到

**解决方案：**
- 检查输出路径是否正确
- 确认上一步是否成功执行
- 查看是否有错误信息

### Q3：mi.py运行时找不到根因函数

**解决方案：**
- 先运行dappertrace.py看识别了哪些函数
- 修改mi.py中的根因函数名
- 如果不知道根因函数名，可以先不设置，看排名第1的是谁

### Q4：不同bug的时间窗口如何确定？

**解决方案：**
- 查看现有脚本中的配置
- 参考预生成的pickle文件
- 如果不确定，保持脚本原有设置

---

## 七、推荐的实验计划

### 计划1：快速验证（1-2小时）

**目标：** 验证方法在不同系统上的通用性

**步骤：**
1. 选择hdfs1490
2. 修改文件路径
3. 完整运行一次
4. 对比hbase15645的结果

**输出：**
- 两个bug的对比分析
- 验证方法的通用性

### 计划2：深入研究（3-4小时）

**目标：** 对比三个不同系统的bug

**步骤：**
1. hdfs1490（HDFS系统）
2. mapreduce3862（MapReduce系统）
3. hbase17341（HBase系统，与15645对比）

**输出：**
- 三个系统的对比报告
- 找出共同模式
- 分析系统差异

### 计划3：完整研究（1-2天）

**目标：** 运行所有有完整数据的bug

**步骤：**
- 运行全部7个bug
- 建立完整的数据库
- 深入分析

**输出：**
- 完整的实验数据集
- 深入的对比分析报告
- 方法改进建议

---

## 八、文件组织建议

### 每个bug的文件夹结构（参考hbase15645）

```
logs/hdfs1490/
├── 📝 文档
│   ├── PerfSig实验复现报告_hdfs1490.md
│   ├── 完整运行记录_[日期].md
│   └── 实验结果文件清单.md
│
├── 📊 可视化图表
│   ├── causal_analysis_result.png
│   └── logsequence_timeseries.png
│
├── 💾 数据文件
│   ├── functimevector-1490.pickle
│   └── logseq-1490.pickle
│
├── 📄 文本输出
│   └── causal_analysis_output.txt
│
├── 🐍 脚本（已修改）
│   ├── dappertrace.py
│   ├── getLogSequence.py
│   └── mi.py
│
└── 📋 原始数据
    └── ...
```

### 项目根目录可以创建

```
PerfSig/
├── logs/
│   ├── hbase15645/ ✅ 已完成
│   ├── hdfs1490/ ⏭️ 下一个
│   ├── mapreduce3862/
│   └── ...
│
├── 实验对比分析.md （汇总所有bug的结果）
├── 如何运行其他Bug实验.md （本文档）
└── ...
```

---

## 九、快速开始检查清单

准备运行新bug时，按此清单检查：

### 运行前检查
- [ ] 确认bug有.out文件
- [ ] 查看现有脚本配置
- [ ] 确认虚拟环境已激活
- [ ] 了解需要修改的文件路径

### 修改脚本
- [ ] dappertrace.py的输入输出路径
- [ ] getLogSequence.py的输出路径和图片保存
- [ ] mi.py的输入路径和图片保存
- [ ] 注释掉jpype（如果有）

### 运行实验
- [ ] 步骤2：dappertrace.py成功
- [ ] 步骤3：getLogSequence.py成功
- [ ] 步骤4：mi.py成功
- [ ] 所有图片和文件都生成

### 整理结果
- [ ] 创建实验报告
- [ ] 保存输出文本
- [ ] 记录关键数据
- [ ] 与之前结果对比

---

## 十、下一步建议

### 建议1：运行hdfs1490（第一推荐）

**理由：**
- HDFS是分布式文件系统，与HBase不同
- 可以验证方法在不同系统上的通用性
- 数据完整，配置可能相对简单

**预期时间：** 1小时（含修改脚本）

### 建议2：运行mapreduce3862（第二推荐）

**理由：**
- MapReduce是分布式计算框架，又是另一个系统
- 三个不同系统（HBase、HDFS、MapReduce）形成对比
- 可以写更完整的对比报告

**预期时间：** 1小时

### 建议3：运行hbase17341（可选）

**理由：**
- 同样是HBase系统，可以找共同模式
- 看两个HBase bug的根因函数是否有相似性

**预期时间：** 1小时

---

## 十一、向老师汇报时的价值

运行多个bug后，向老师汇报时可以：

### 额外的亮点

1. **验证了方法的通用性**
   > "我不仅复现了hbase15645，还验证了hdfs1490和mapreduce3862，三个不同系统的bug都成功识别了根因，证明方法是通用的。"

2. **进行了对比分析**
   > "通过对比三个系统的结果，我发现互信息方法在所有情况下都最准确，这验证了论文选择这个方法的合理性。"

3. **发现了模式**
   > "HBase的两个bug（15645和17341）都涉及某类函数，这可能是HBase系统的一个常见问题模式。"

4. **展示了主动性**
   > "在成功复现一个bug后，我主动验证了其他bug，这让我对方法有了更深入的理解。"

---

## 总结

**最简单的开始方式：**

1. 选择hdfs1490作为下一个bug
2. 按照本文档的步骤修改脚本
3. 运行完整流程
4. 对比hbase15645的结果

**用时：** 约1-2小时

**收获：**
- 验证方法通用性
- 加深对流程的理解
- 为汇报增加内容

---

**准备好了吗？** 可以从hdfs1490开始！按照本指南一步步来，很快就能完成！
