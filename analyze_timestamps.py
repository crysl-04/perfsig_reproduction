import re

# 打开日志文件
with open('logs/hbase17341/17341.out', 'r') as f:
    lines = f.readlines()

# 提取所有时间戳
start_timestamps = []
end_timestamps = []

for line in lines:
    if '"b":' in line and '"e":' in line:
        # 提取开始时间戳 (b字段)
        start_match = re.search(r'"b":(\d+)', line)
        if start_match:
            start_timestamps.append(int(start_match.group(1)))
        
        # 提取结束时间戳 (e字段)
        end_match = re.search(r'"e":(\d+)', line)
        if end_match:
            end_timestamps.append(int(end_match.group(1)))

# 计算时间戳范围
if start_timestamps:
    print(f'最早开始时间戳: {min(start_timestamps)}')
    print(f'最晚开始时间戳: {max(start_timestamps)}')

if end_timestamps:
    print(f'最早结束时间戳: {min(end_timestamps)}')
    print(f'最晚结束时间戳: {max(end_timestamps)}')

# 计算总时间范围
if start_timestamps and end_timestamps:
    overall_start = min(min(start_timestamps), min(end_timestamps))
    overall_end = max(max(start_timestamps), max(end_timestamps))
    print(f'\n总体时间范围: {overall_start} 到 {overall_end}')
    print(f'时间范围长度: {overall_end - overall_start} 毫秒')
