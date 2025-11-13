#!/usr/bin/env python3
"""
生成 Egocentric vs Confusable 散点图（Parrot Plot）
显示模型在Egocentric错误率和Confusable错误率之间的权衡关系
"""

import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import pearsonr
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

def load_data(data_path=None):
    """加载数据"""
    if data_path is None:
        # 默认使用models_L2_error_type_summary.csv
        data_path = project_root / "data" / "processed" / "main_experiment" / "models_L2_error_type_summary.csv"
    
    data = pd.read_csv(data_path)
    
    # 确保数据列为数值类型
    cols = ['overall_accuracy', 'Egocentric_rate', 'Confusable_rate', 'Random_rate', 'Fail_rate']
    # 如果列名不同，尝试映射
    if 'Correct' in data.columns:
        data['overall_accuracy'] = data['Correct'] / (data['Correct'] + data[['Mirror', 'Confusable', 'Random', 'Fail']].sum(axis=1))
        data['Egocentric_rate'] = data['Mirror'] / (data['Correct'] + data[['Mirror', 'Confusable', 'Random', 'Fail']].sum(axis=1))
        data['Confusable_rate'] = data['Confusable'] / (data['Correct'] + data[['Mirror', 'Confusable', 'Random', 'Fail']].sum(axis=1))
    
    return data

def create_parrot_plot(data_path=None, output_path=None):
    """创建Parrot散点图"""
    data = load_data(data_path)
    
    # 计算错误总数（如果还没有计算）
    if 'total_errors' not in data.columns:
        error_cols = ['Egocentric_rate', 'Confusable_rate', 'Random_rate', 'Fail_rate']
        if all(col in data.columns for col in error_cols):
            # 从rate计算总数（假设有total列）
            pass
        else:
            # 尝试从原始计数计算
            if 'Mirror' in data.columns:
                data['Egocentric_rate'] = data['Mirror'] / (data['Correct'] + data[['Mirror', 'Confusable', 'Random', 'Fail']].sum(axis=1))
                data['Confusable_rate'] = data['Confusable'] / (data['Correct'] + data[['Mirror', 'Confusable', 'Random', 'Fail']].sum(axis=1))
    
    # 确保模型参数规模为数值类型
    data['parameter_size'] = pd.to_numeric(data['parameter_size'], errors='coerce')
    
    # 点大小分类函数
    def size_category(param):
        if pd.isna(param):
            return 100
        if param <= 2:
            return 50   # ~1B Params
        elif param <= 20:
            return 150  # ~10B Params
        else:
            return 300  # ~100B Params
    
    data['point_size'] = data['parameter_size'].apply(size_category)
    
    # 计算相关系数
    corr, p_val = pearsonr(data['Egocentric_rate'], data['Confusable_rate'])
    
    # 找出confusable_rate最高的13个模型（正文中提到的13个表现不同的模型）
    data_sorted = data.sort_values('Confusable_rate', ascending=False)
    top13_models = data_sorted.head(13)['Model'].tolist()
    data['is_top13'] = data['Model'].isin(top13_models)
    
    # 绘图
    plt.figure(figsize=(10, 8))
    
    # 绘制所有模型（统一使用黑色边框）
    scatter = plt.scatter(
        data['Egocentric_rate'],
        data['Confusable_rate'],
        s=data['point_size'],
        c=data['overall_accuracy'],
        cmap='RdYlGn',
        alpha=0.8,
        edgecolors='k'
    )
    
    # 获取top13模型的数据（用于后续绘制红框）
    data_top13 = data[data['is_top13']]
    
    # 添加颜色条表示准确率
    cbar = plt.colorbar(scatter)
    cbar.set_label('Overall Accuracy', fontsize=17)
    
    # 坐标轴标签
    plt.xlabel('Egocentric Error Rate', fontsize=24)
    plt.ylabel('Confusable Error Rate', fontsize=24)
    
    # 坐标轴范围固定为 (0-1)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    
    # 背景网格
    plt.grid(True, linestyle='--', alpha=0.5)
    
    # 添加ρ值文本
    plt.text(0.05, 0.95, f'ρ = {corr:.2f}', ha='left', va='top', fontsize=16, color='black', weight='bold')
    
    # 为top13模型添加一个大的红色矩形框
    from matplotlib.patches import Rectangle
    ax = plt.gca()
    
    # 计算这13个模型的边界框
    x_min = data_top13['Egocentric_rate'].min()
    x_max = data_top13['Egocentric_rate'].max()
    y_min = data_top13['Confusable_rate'].min()
    y_max = data_top13['Confusable_rate'].max()
    
    # 添加一些边距，使框更明显
    margin = 0.02
    rect = Rectangle(
        (x_min - margin, y_min - margin),
        (x_max - x_min) + 2 * margin,
        (y_max - y_min) + 2 * margin,
        linewidth=2.5,
        edgecolor='red',
        facecolor='none',
        alpha=1.0,
        zorder=10,  # 确保框在最上层
        linestyle='--'  # 使用虚线使其更明显
    )
    ax.add_patch(rect)
    
    # 保存为PDF
    plt.tight_layout()
    
    if output_path is None:
        output_path = project_root / "figures" / "figure4_egocentric_vs_confusable.pdf"
    
    plt.savefig(output_path, format='pdf', dpi=300, bbox_inches='tight')
    print(f"✅ Parrot plot saved to: {output_path}")
    
    return data, corr, p_val

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='Generate Egocentric vs Confusable Parrot Plot')
    parser.add_argument('--data', type=str, help='Path to input CSV file')
    parser.add_argument('--output', type=str, help='Path to output PDF file')
    args = parser.parse_args()
    
    create_parrot_plot(args.data, args.output)

