# 创建 Conda 环境运行 logprocessing.py

本文档提供使用 Conda 创建虚拟环境并运行 `logs/logprocessing.py` 脚本的完整步骤。

## 环境要求

- Anaconda 或 Miniconda
- Python 3.8+

## 步骤 1: 创建 Conda 虚拟环境

```bash
conda create -n logprocessing python=3.8 -y
```

**说明：**
- `-n logprocessing`: 环境名称为 "logprocessing"
- `python=3.8`: 使用 Python 3.8 版本
- `-y`: 自动确认，无需手动输入 yes

## 步骤 2: 激活虚拟环境

```bash
conda activate logprocessing
```

**验证环境激活：**
```bash
# 查看当前 Python 版本和位置
python --version
where python

# 查看 pip 位置（确认在虚拟环境中）
where pip
pip --version
```

## 步骤 3: 安装依赖包

### 3.1 使用 Conda 安装基础库

```bash
conda install numpy scikit-learn -y
```

### 3.2 使用 pip 安装其他依赖

**使用默认源：**
```bash
pip install editdistance distance prefixspan gensim sklearn-som
```

**使用国内镜像源加速（推荐）：**

```bash
# 使用清华源
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple editdistance distance prefixspan gensim sklearn-som hdp hplda nltk pandas numpy scikit-learn matplotlib Jpype1

# 或使用阿里源
pip install -i https://mirrors.aliyun.com/pypi/simple/ editdistance distance prefixspan gensim sklearn-som

# 或使用中国科技大学源
pip install -i https://pypi.mirrors.ustc.edu.cn/simple/ editdistance distance prefixspan gensim sklearn-som
```

**所有依赖包列表：**
- numpy
- scikit-learn
- editdistance
- distance
- prefixspan
- gensim
- sklearn-som

### 3.3 验证安装

```bash
pip list
```

## 步骤 4: 修改脚本配置

在运行脚本前，需要修改 `logs/logprocessing.py` 文件中的路径设置。

打开 `logs/logprocessing.py`，找到第 21 行：

**修改前：**
```python
filepath = "/Users/Jingzhu/Documents/ExtractSignature/logs/hadoop9106/9106-normal.log"
```

**修改为（相对路径）：**
```python
filepath = "logs/hadoop9106/9106-normal.log"
```

**或使用绝对路径：**
```python
filepath = r"c:\Users\Administrator\Desktop\test\PerfSig\logs\hadoop9106\9106-normal.log"
```

## 步骤 5: 运行脚本

确保在项目根目录 `PerfSig` 下运行：

```bash
python logs\logprocessing.py
```

**预期输出：**
- 脚本会处理日志文件
- 生成 `preprocess.log` 文件
- 显示日志模式、聚类结果和频繁模式

## 步骤 6: 配置 pip 国内镜像源（可选但推荐）

### 临时使用镜像源

在安装时使用 `-i` 参数指定镜像源（如步骤 3.2 所示）。

### 永久配置镜像源

**Windows 系统：**

```bash
# 创建配置文件目录
mkdir %USERPROFILE%\pip

# 创建配置文件 pip.ini
notepad %USERPROFILE%\pip\pip.ini
```

在打开的记事本中添加以下内容：

```ini
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple
trusted-host = pypi.tuna.tsinghua.edu.cn
```

**或者使用命令行配置：**

```bash
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

### 常用国内镜像源

| 镜像源 | URL |
|--------|-----|
| 清华大学 | https://pypi.tuna.tsinghua.edu.cn/simple |
| 阿里云 | https://mirrors.aliyun.com/pypi/simple/ |
| 中国科技大学 | https://pypi.mirrors.ustc.edu.cn/simple/ |
| 豆瓣 | https://pypi.douban.com/simple/ |
| 腾讯云 | https://mirrors.cloud.tencent.com/pypi/simple |

### 验证镜像源配置

```bash
pip config list
```

### 临时恢复官方源

```bash
pip install --index-url https://pypi.org/simple package_name
```

## 步骤 7: 退出虚拟环境

完成工作后，退出环境：

```bash
conda deactivate
```

## 完整命令序列（快速参考）

```bash
# 创建并激活环境
conda create -n logprocessing python=3.8 -y
conda activate logprocessing

# 安装依赖
conda install numpy scikit-learn -y
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple editdistance distance prefixspan gensim sklearn-som

# 修改脚本路径（手动编辑 logs/logprocessing.py 第21行）

# 运行脚本
python logs\logprocessing.py

# 退出环境
conda deactivate
```

## 环境管理

### 查看所有环境

```bash
conda env list
```

### 删除环境（如需要）

```bash
conda env remove -n logprocessing
```

### 导出环境配置

```bash
conda activate logprocessing
conda env export > environment.yml
```

### 从配置文件创建环境

```bash
conda env create -f environment.yml
```

## 常见问题

### Q1: pip 安装的包在虚拟环境中吗？

**A:** 是的。激活 Conda 环境后，pip 会自动指向该环境的 pip，所有使用 pip 安装的包都只安装在当前激活的虚拟环境中，不会影响全局环境。

### Q2: 如何确认包安装在虚拟环境中？

**A:** 使用以下命令查看包的安装位置：
```bash
pip show numpy
```
输出的 `Location` 应该显示在 `envs/logprocessing` 目录下。

### Q3: 遇到 ModuleNotFoundError 怎么办？

**A:** 检查以下几点：
1. 确认已激活虚拟环境
2. 确认所有依赖包已安装：`pip list`
3. 检查是否缺少自定义模块（hdp.py, dbidf.py, hbaseprocessing.py）

### Q4: 遇到 FileNotFoundError 怎么办？

**A:** 检查日志文件路径是否正确：
1. 确认在项目根目录运行脚本
2. 检查 `logs/hadoop9106/9106-normal.log` 文件是否存在
3. 修改脚本中的 filepath 变量为正确路径

### Q5: pip 安装速度慢怎么办？

**A:** 使用国内镜像源可以显著提升安装速度：

**临时使用：**
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple package_name
```

**永久配置（推荐）：**
```bash
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

常用国内镜像源：
- 清华源：https://pypi.tuna.tsinghua.edu.cn/simple
- 阿里源：https://mirrors.aliyun.com/pypi/simple/
- 中科大源：https://pypi.mirrors.ustc.edu.cn/simple/

### Q6: 脚本运行很慢怎么办？

**A:** 这是正常现象。脚本需要处理大量日志数据，包括：
- 文本预处理
- 词嵌入计算
- 聚类分析
- 序列模式挖掘

可以尝试：
- 使用更小的日志文件测试
- 调整聚类参数
- 使用更强的硬件

## 技术说明

### 脚本功能

`logprocessing.py` 主要功能：

1. **日志预处理** (`preprocess()`): 
   - 解析日志文件
   - 提取时间戳和日志条目

2. **日志模板提取** (`getsamelog()`):
   - 识别相同的日志模式
   - 将变量替换为通配符

3. **词嵌入生成** (`getallembedding()`):
   - 使用 Word2Vec 生成词向量
   - 为每个日志条目创建嵌入表示

4. **聚类分析** (`splitonworkload()`):
   - 使用 SOM 进行聚类
   - 根据工作负载分组日志

5. **频繁模式挖掘** (`frequentPattern()`):
   - 使用 PrefixSpan 算法
   - 发现频繁的日志序列模式

### 依赖说明

- **numpy**: 数值计算
- **scikit-learn**: 机器学习算法（DBSCAN, SOM）
- **editdistance**: 编辑距离计算
- **distance**: 距离度量
- **prefixspan**: 序列模式挖掘
- **gensim**: Word2Vec 词嵌入
- **sklearn-som**: 自组织映射聚类

## 参考资源

- [Conda 官方文档](https://docs.conda.io/)
- [pip 使用指南](https://pip.pypa.io/)
- [虚拟环境最佳实践](https://docs.python.org/3/tutorial/venv.html)
