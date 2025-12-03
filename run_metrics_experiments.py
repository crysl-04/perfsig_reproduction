import os
import subprocess
import time
import glob
import pickle

# 定义根目录
root_dir = 'c:\\Users\\Administrator\\Desktop\\test\\PerfSig\\metrics'

# 获取所有实验目录
experiment_dirs = [d for d in os.listdir(root_dir) if os.path.isdir(os.path.join(root_dir, d))]

experiment_dirs.sort()

# 创建结果存储目录
results_dir = os.path.join(root_dir, 'experiment_results')
if not os.path.exists(results_dir):
    os.makedirs(results_dir)

# 记录所有实验结果的汇总信息
total_results = []

# 遍历每个实验目录
for exp_dir in experiment_dirs:
    exp_path = os.path.join(root_dir, exp_dir)
    print(f"\n=== 开始运行实验: {exp_dir} ===")
    
    # 记录单个实验结果
    exp_result = {
        'experiment_name': exp_dir,
        'start_time': time.strftime('%Y-%m-%d %H:%M:%S'),
        'steps': [],
        'end_time': '',
        'status': 'success'
    }
    
    # 步骤1: 修改mi.py，移除未使用的jpype导入并修改绘图代码
    print(f"\n1. 检查并修复 mi.py...")
    try:
        mi_path = os.path.join(exp_path, 'mi.py')
        if os.path.exists(mi_path):
            with open(mi_path, 'r') as f:
                content = f.read()
            
            # 移除未使用的jpype导入
            if 'from jpype import *' in content:
                content = content.replace('from jpype import *\n', '')
                
            # 修改绘图代码，将plt.show()替换为plt.savefig()
            if 'plt.show()' in content:
                content = content.replace('plt.show()', f"plt.savefig('{exp_dir}-cpu_analysis.png')\nplt.close()")
                
            with open(mi_path, 'w') as f:
                f.write(content)
            print("已修改mi.py中的绘图代码")
        else:
            print("mi.py 文件不存在，跳过此步骤")
    except Exception as e:
        print(f"修改 mi.py 时出错: {str(e)}")
        exp_result['steps'].append({'step': 'fix_mi.py', 'status': 'error', 'output': '', 'error': str(e)})
        exp_result['status'] = 'failed'
        continue
    
    # 步骤2: 修改drawseries.py，将plt.show()替换为plt.savefig()
    print(f"\n2. 修改 drawseries.py...")
    try:
        drawseries_path = os.path.join(exp_path, 'drawseries.py')
        if os.path.exists(drawseries_path):
            with open(drawseries_path, 'r') as f:
                content = f.read()
            
            # 修改绘图代码，将plt.show()替换为plt.savefig()
            if 'plt.show()' in content:
                content = content.replace('plt.show()', f"plt.savefig('{exp_dir}-cpu_series.png')\nplt.close()")
                with open(drawseries_path, 'w') as f:
                    f.write(content)
                print("已修改drawseries.py中的绘图代码")
        else:
            print("drawseries.py 文件不存在，跳过此步骤")
    except Exception as e:
        print(f"修改 drawseries.py 时出错: {str(e)}")
        exp_result['steps'].append({'step': 'fix_drawseries.py', 'status': 'error', 'output': '', 'error': str(e)})
        exp_result['status'] = 'failed'
        continue
    
    # 步骤3: 运行drawseries.py
    print(f"\n3. 运行 drawseries.py...")
    try:
        drawseries_path = os.path.join(exp_path, 'drawseries.py')
        if os.path.exists(drawseries_path):
            result = subprocess.run(['python', 'drawseries.py'], cwd=exp_path, capture_output=True, text=True)
            step_result = {
                'step': 'drawseries.py',
                'status': 'success' if result.returncode == 0 else 'failed',
                'output': result.stdout,
                'error': result.stderr
            }
            exp_result['steps'].append(step_result)
            
            if result.returncode != 0:
                print(f"drawseries.py 运行失败: {result.stderr}")
                exp_result['status'] = 'failed'
                continue
            else:
                print("drawseries.py 运行成功")
        else:
            print("drawseries.py 文件不存在，跳过此步骤")
            exp_result['steps'].append({'step': 'drawseries.py', 'status': 'skipped', 'output': '', 'error': ''})
    except Exception as e:
        print(f"运行 drawseries.py 时出错: {str(e)}")
        exp_result['steps'].append({'step': 'drawseries.py', 'status': 'error', 'output': '', 'error': str(e)})
        exp_result['status'] = 'failed'
        continue
    
    # 步骤4: 运行dappertrace.py
    print(f"\n4. 运行 dappertrace.py...")
    try:
        dappertrace_path = os.path.join(exp_path, 'dappertrace.py')
        if os.path.exists(dappertrace_path):
            result = subprocess.run(['python', 'dappertrace.py'], cwd=exp_path, capture_output=True, text=True)
            step_result = {
                'step': 'dappertrace.py',
                'status': 'success' if result.returncode == 0 else 'failed',
                'output': result.stdout,
                'error': result.stderr
            }
            exp_result['steps'].append(step_result)
            
            if result.returncode != 0:
                print(f"dappertrace.py 运行失败: {result.stderr}")
                exp_result['status'] = 'failed'
                continue
            else:
                print("dappertrace.py 运行成功")
        else:
            print("dappertrace.py 文件不存在，跳过此步骤")
            exp_result['steps'].append({'step': 'dappertrace.py', 'status': 'skipped', 'output': '', 'error': ''})
    except Exception as e:
        print(f"运行 dappertrace.py 时出错: {str(e)}")
        exp_result['steps'].append({'step': 'dappertrace.py', 'status': 'error', 'output': '', 'error': str(e)})
        exp_result['status'] = 'failed'
        continue
    
    # 步骤5: 运行 mi.py
    print(f"\n5. 运行 mi.py...")
    try:
        mi_path = os.path.join(exp_path, 'mi.py')
        if os.path.exists(mi_path):
            result = subprocess.run(['python', 'mi.py'], cwd=exp_path, capture_output=True, text=True)
            step_result = {
                'step': 'mi.py',
                'status': 'success' if result.returncode == 0 else 'failed',
                'output': result.stdout,
                'error': result.stderr
            }
            exp_result['steps'].append(step_result)
            
            if result.returncode != 0:
                print(f"mi.py 运行失败: {result.stderr}")
                exp_result['status'] = 'failed'
            else:
                print("mi.py 运行成功")
                
                # 提取关键结果信息
                output_lines = result.stdout.split('\n')
                for line in output_lines:
                    if 'number of invoked functions' in line:
                        exp_result['num_functions'] = line.split(':')[-1].strip()
                    elif 'index of root cause functions' in line:
                        exp_result['root_cause_index'] = line.split(':')[-1].strip()
                    elif 'the rank of root cause function' in line and 'Mutual information' not in exp_result:
                        exp_result['Mutual information'] = line.split(':')[-1].strip()
                    elif 'the rank of root cause function' in line and 'person coefficient' not in exp_result:
                        exp_result['person coefficient'] = line.split(':')[-1].strip()
                    elif 'the rank of root cause function' in line and 'Spearmans correlation' not in exp_result:
                        exp_result['Spearmans correlation'] = line.split(':')[-1].strip()
                    elif 'causal analysis time' in line:
                        exp_result['analysis_time'] = line.split(':')[-1].strip()
        else:
            print("mi.py 文件不存在，跳过此步骤")
            exp_result['steps'].append({'step': 'mi.py', 'status': 'skipped', 'output': '', 'error': ''})
    except Exception as e:
        print(f"运行 mi.py 时出错: {str(e)}")
        exp_result['steps'].append({'step': 'mi.py', 'status': 'error', 'output': '', 'error': str(e)})
        exp_result['status'] = 'failed'
    
    # 保存实验结果到文件
    exp_result['end_time'] = time.strftime('%Y-%m-%d %H:%M:%S')
    result_file = os.path.join(results_dir, f'{exp_dir}_result.txt')
    with open(result_file, 'w') as f:
        f.write(f"实验名称: {exp_result['experiment_name']}\n")
        f.write(f"开始时间: {exp_result['start_time']}\n")
        f.write(f"结束时间: {exp_result['end_time']}\n")
        f.write(f"状态: {exp_result['status']}\n\n")
        
        for step in exp_result['steps']:
            f.write(f"步骤: {step['step']}\n")
            f.write(f"状态: {step['status']}\n")
            if step['output']:
                f.write(f"输出:\n{step['output']}\n")
            if step['error']:
                f.write(f"错误:\n{step['error']}\n")
            f.write("\n" + "="*50 + "\n\n")
        
        # 写入关键结果
        for key in ['num_functions', 'root_cause_index', 'Mutual information', 'person coefficient', 'Spearmans correlation', 'analysis_time']:
            if key in exp_result:
                f.write(f"{key}: {exp_result[key]}\n")
    
    print(f"\n实验结果已保存到: {result_file}")
    
    # 将结果添加到总结果列表
    total_results.append(exp_result)
    
    print(f"\n=== 实验 {exp_dir} 运行完成 ===")

# 保存所有实验结果到pickle文件
results_pickle_file = os.path.join(results_dir, 'all_experiments_results.pickle')
with open(results_pickle_file, 'wb') as f:
    pickle.dump(total_results, f)

print(f"\n所有实验结果已保存到: {results_pickle_file}")

# 生成Markdown报告
def generate_markdown_report(results, output_file):
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Metrics实验结果汇总报告\n\n")
        f.write(f"**生成时间**: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"**总实验数**: {len(results)}\n")
        f.write(f"**成功实验数**: {sum(1 for r in results if r['status'] == 'success')}\n")
        f.write(f"**失败实验数**: {sum(1 for r in results if r['status'] != 'success')}\n\n")
        
        # 实验结果表格
        f.write("## 实验结果概览\n\n")
        f.write("| 实验名称 | 状态 | 开始时间 | 结束时间 | 函数数量 | 根因函数索引 | 互信息排名 | 皮尔逊系数排名 | 斯皮尔曼相关系数排名 | 分析时间 |\n")
        f.write("|---------|------|---------|---------|---------|------------|-----------|-------------|------------------|---------|\n")
        
        for result in results:
            f.write(f"| {result['experiment_name']} | {result['status']} | {result['start_time']} | {result['end_time']} | ")
            f.write(f"{result.get('num_functions', '-')} | {result.get('root_cause_index', '-')} | ")
            f.write(f"{result.get('Mutual information', '-')} | {result.get('person coefficient', '-')} | ")
            f.write(f"{result.get('Spearmans correlation', '-')} | {result.get('analysis_time', '-')} |\n")
        
        f.write("\n## 详细实验结果\n\n")
        
        # 每个实验的详细结果
        for result in results:
            f.write(f"### {result['experiment_name']}\n\n")
            f.write(f"- **状态**: {result['status']}\n")
            f.write(f"- **开始时间**: {result['start_time']}\n")
            f.write(f"- **结束时间**: {result['end_time']}\n\n")
            
            # 关键结果
            if 'num_functions' in result:
                f.write(f"- **函数数量**: {result['num_functions']}\n")
            if 'root_cause_index' in result:
                f.write(f"- **根因函数索引**: {result['root_cause_index']}\n")
            if 'Mutual information' in result:
                f.write(f"- **互信息排名**: {result['Mutual information']}\n")
            if 'person coefficient' in result:
                f.write(f"- **皮尔逊系数排名**: {result['person coefficient']}\n")
            if 'Spearmans correlation' in result:
                f.write(f"- **斯皮尔曼相关系数排名**: {result['Spearmans correlation']}\n")
            if 'analysis_time' in result:
                f.write(f"- **分析时间**: {result['analysis_time']} 秒\n")
            
            f.write("\n**执行步骤**:\n\n")
            for step in result['steps']:
                f.write(f"1. **{step['step']}**: {step['status']}\n")
                if step['output']:
                    f.write(f"   ```\n{step['output'][:1000]}...\n```\n")
                if step['error']:
                    f.write(f"   **错误**:\n   ```\n{step['error'][:1000]}...\n```\n")
            
            f.write("\n" + "---"*30 + "\n\n")

# 生成Markdown报告
markdown_report_file = os.path.join(root_dir, 'metrics_experiments_summary.md')
generate_markdown_report(total_results, markdown_report_file)

print(f"\nMarkdown报告已生成: {markdown_report_file}")
print(f"\n=== 所有实验运行完成 ===")