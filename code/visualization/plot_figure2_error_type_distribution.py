#!/usr/bin/env python3
"""
生成103个模型的饼图
显示总体错误类型分布
从 models_L2_error_type_summary.csv 读取数据并计算平均值
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path

# 读取数据
project_root = Path(__file__).parent.parent.parent
models_summary_path = project_root / "data" / "processed" / "main_experiment" / "models_L2_error_type_summary.csv"

# 从 models_L2_error_type_summary.csv 读取数据
df = pd.read_csv(models_summary_path)

# 计算所有模型的平均错误类型分布（百分比）
correct = df['overall_accuracy'].mean() * 100
egocentric = df['Egocentric_rate'].mean() * 100
confusable = df['Confusable_rate'].mean() * 100
random = df['Random_rate'].mean() * 100
fail = df['Fail_rate'].mean() * 100

# 颜色设置
colors = {
    'Correct': '#4CAF50',
    'Egocentric': '#E53935', 
    'Confusable': '#FFD54F',
    'Random': '#4FC3F7',
    'Fail': '#757575'
}

# 数据
labels = ['Correct', 'Egocentric', 'Confusable', 'Random', 'Fail']
sizes = [correct, egocentric, confusable, random, fail]
colors_list = [colors[label] for label in labels]

# 创建图形
plt.figure(figsize=(12, 8))

# 创建完整的圆形饼图（显示百分比）
wedges, texts, autotexts = plt.pie(sizes, labels=labels, colors=colors_list, autopct='%1.1f%%',
                                   startangle=90, 
                                   textprops={'fontsize': 20, 'fontweight': 'bold'},
                                   shadow=False, pctdistance=0.85)

# 不添加描边，保持简洁

# 调整标签位置，避免重叠
for i, (text, size) in enumerate(zip(texts, sizes)):
    # 获取文字标签的位置
    x, y = text.get_position()
    
    # 调整标签位置，避免重叠
    if labels[i] == 'Correct':
        text.set_position((x * 1.15 + 0.1, y * 1.15 - 0.1))  # 向下和右移动
    elif labels[i] == 'Egocentric':
        text.set_position((x * 1.15 + 0.1, y * 1.15 + 0.1))  # 向右上移动
    elif labels[i] == 'Confusable':
        text.set_position((x * 1.15 - 0.1, y * 1.15 - 0.1))  # 下左移动
    elif labels[i] == 'Random':
        text.set_position((x * 1.15 - 0.1, y * 1.15 - 0.1))  # 下左移动
    elif labels[i] == 'Fail':
        text.set_position((x * 1.1 - 0.1, y * 1.1))  # 向左移动

# 设置百分比标签字体大小和位置
for i, autotext in enumerate(autotexts):
    autotext.set_fontsize(20)
    
    # 除了Fail(1.6%)之外的所有数字向中心移动
    if labels[i] != 'Fail':
        # 获取当前位置
        x, y = autotext.get_position()
        # 向中心移动（减小距离）
        autotext.set_position((x * 0.7, y * 0.7))

# 不添加连线，保持简洁

# 不设置标题，保持简洁

# 移除总数信息和关键发现文本框
# 移除图例

# 确保饼图是圆形
plt.axis('equal')

# 保存图形
output_dir = project_root / "figures"
output_dir.mkdir(exist_ok=True)

plt.tight_layout()
output_pdf = output_dir / "figure2_error_type_distribution.pdf"
plt.savefig(output_pdf, format='pdf', bbox_inches='tight', dpi=300)
# plt.show()  # 注释掉，避免在服务器上显示

print("饼图已生成:")
print("- figure2_error_type_distribution.pdf")
print()
print("数据验证:")
for label, size in zip(labels, sizes):
    print(f"{label}: {size:.2f}%")
print(f"总计: {sum(sizes):.2f}%")
