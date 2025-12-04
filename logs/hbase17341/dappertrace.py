import csv
import pickle

# 保持与getLogSequence.py一致的时间窗口设置
workloadstart = 1619203948000 # 14:52:28
workloadend = 1619204018000 # 14:53:38

# 打开并读取日志文件
f = open("logs/hbase17341/17341.out")
lines = f.readlines()
starttime = []
functionname = []
executiontime = []

# 解析日志文件，提取函数调用信息
for line in lines:
    if '"d":' in line:
        linesplit = line.split(',"')
        # 检查行是否包含足够的字段
        if len(linesplit) > 4:
            try:
                # 提取开始时间
                start = int(linesplit[2].split(':')[1])
                # 只处理时间窗口内的函数调用
                if start >= workloadstart and start <= workloadend:
                    # 提取函数名
                    func = linesplit[4].split(':')
                    funcname = eval(func[1])
                    # 提取结束时间并计算执行时间
                    end = int(linesplit[3].split(':')[1])
                    elapsed = end - start
                    if elapsed == 0:
                        elapsed = 1
                    # 保存提取的信息
                    functionname.append(funcname)
                    starttime.append(start)
                    executiontime.append(elapsed)
            except (IndexError, SyntaxError, ValueError):
                # 跳过格式不正确的行
                continue

# 构建函数时间向量
interval = 1000  # 采样间隔为1秒
timevector = {}
duration = int((workloadend - workloadstart) / interval)

for i in range(len(starttime)):
    # 获取当前函数调用的信息
    funcname = functionname[i]
    start = starttime[i]
    elapsed = executiontime[i]
    
    # 确保函数在时间向量中存在
    if funcname not in timevector:
        timevector[funcname] = [0 for _ in range(duration)]
    
    # 计算函数调用在时间向量中的位置
    current_time = start
    while current_time < start + elapsed and current_time < workloadend:
        idx = int((current_time - workloadstart) / interval)
        # 计算当前时间片内的执行时间
        slice_end = min((idx + 1) * interval + workloadstart, current_time + elapsed, workloadend)
        timevector[funcname][idx] += slice_end - current_time
        current_time = slice_end

# 打印提取到的函数信息
print(f"\n总共提取到 {len(functionname)} 个函数调用")
print(f"总共提取到 {len(timevector)} 个不同的函数")
print(f"提取到的函数列表: {list(timevector.keys())}\n")

# 打印每个函数的时间向量
for funcname in timevector:
    print(funcname)
    print(timevector[funcname])

# 保存函数时间向量到文件
with open('logs/hbase17341/functimevector-17341.pickle', 'wb') as handle:
    pickle.dump(timevector, handle, protocol=pickle.HIGHEST_PROTOCOL)

print("\n函数时间向量已保存到 logs/hbase17341/functimevector-17341.pickle")
