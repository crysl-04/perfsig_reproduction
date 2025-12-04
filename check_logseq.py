import pickle
import numpy as np

# 读取日志序列文件
with open('logs/hbase17341/logseq-17341.pickle', 'rb') as f:
    logseq = pickle.load(f)

print('日志序列长度:', len(logseq))
print('日志序列内容:', logseq)
print('日志序列时间范围:', [np.min(logseq), np.max(logseq)])

# 读取函数时间向量文件
with open('logs/hbase17341/functimevector-17341.pickle', 'rb') as f:
    functimevec = pickle.load(f)

print('\n函数时间向量包含的函数数量:', len(functimevec))
print('包含的函数名称:', list(functimevec.keys()))

# 检查每个函数的时间序列长度
for funcname in functimevec:
    print(f'{funcname} 时间序列长度:', len(functimevec[funcname]))
