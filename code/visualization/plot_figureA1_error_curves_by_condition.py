#!/usr/bin/env python3
"""
从 main_experiment_items.csv 生成 error_type_curves_by_condition 图
计算每个condition的错误率曲线（不区分pipeline，合并所有pipeline数据）
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np


def generate_error_curves_from_item_level(item_level_file, output_file):
    """
    从item_level数据生成错误率曲线图
    
    Args:
        item_level_file: main_experiment_items.csv路径
        output_file: 输出图片路径
    """
    project_root = Path(__file__).parent.parent.parent
    
    # 读取数据
    print(f"📖 读取数据: {item_level_file}")
    df = pd.read_csv(project_root / item_level_file)
    
    print(f"   原始数据: {len(df)} 行, {df['model'].nunique()} 个模型")
    print()
    
    # 映射pipeline名称（统一格式）
    pipeline_mapping = {
        'Image Only': 'Image Only',
        'Single': 'Single',
        'Total': 'Total'
    }
    df['pipeline_mapped'] = df['pipeline'].map(pipeline_mapping).fillna(df['pipeline'])
    
    # 确保condition是整数
    df['condition'] = df['condition'].astype(int)
    
    # 映射error_type（将'1'映射为'Correct'，其他保持不变）
    # 注意：这里我们需要计算错误率，所以'1'表示正确，不计入错误类型
    error_type_mapping = {
        '1': 'Correct',
        'Egocentric': 'Egocentric',
        'Confusable': 'Confusable',
        'Random': 'Random',
        'Fail': 'Fail'
    }
    df['error_type_mapped'] = df['error_type'].map(error_type_mapping).fillna(df['error_type'])
    
    # 计算每个condition的错误率（不区分pipeline）
    print("📊 计算错误率（合并所有pipeline）...")
    
    # 只按condition分组
    results = []
    
    for condition, group in df.groupby('condition'):
        total = len(group)
        
        if total == 0:
            continue
        
        # 计算各种错误类型的数量
        error_counts = group['error_type_mapped'].value_counts()
        
        egocentric_count = int(error_counts.get('Egocentric', 0))
        confusable_count = int(error_counts.get('Confusable', 0))
        random_count = int(error_counts.get('Random', 0))
        fail_count = int(error_counts.get('Fail', 0))
        
        # 计算错误率（百分比，0-1范围）
        egocentric_rate = egocentric_count / total
        confusable_rate = confusable_count / total
        random_rate = random_count / total
        fail_rate = fail_count / total
        
        results.append({
            'Condition': condition,
            'Egocentric %': egocentric_rate,
            'Confusable %': confusable_rate,
            'Random %': random_rate,
            'Fail %': fail_rate
        })
    
    agg_df = pd.DataFrame(results)
    agg_df = agg_df.sort_values('Condition')
    
    print(f"   聚合数据: {len(agg_df)} 行")
    print()
    
    # 确保所有condition 1-12都存在
    all_conditions = pd.DataFrame({'Condition': range(1, 13)})
    agg_df = all_conditions.merge(agg_df, on='Condition', how='left').fillna(0)
    
    # 转成每个错误类型的Series（不区分pipeline）
    error_types = ["Egocentric %", "Confusable %", "Random %", "Fail %"]
    error_dict = {}
    
    for et in error_types:
        error_dict[et] = agg_df.set_index('Condition')[et]
    
    # ========= 绘图 ========= #
    print("🎨 生成图表...")
    plt.figure(figsize=(12, 12))
    
    # 使用单一颜色（蓝色）
    line_color = "#1f77b4"
    
    for i, et in enumerate(error_types, 1):
        plt.subplot(4, 1, i)
        error_series = error_dict[et]
        
        plt.plot(
            error_series.index,
            error_series.values * 100,  # 转换为百分比
            color=line_color,
            marker="o",
            linewidth=2,
            markersize=5
        )
        
        # Y轴标签（去掉%符号，因为已经在标题中）
        ylabel = et.replace(" %", "")
        plt.ylabel(f"{ylabel} (%)", fontsize=18)
        plt.xticks(range(1, 13))
        plt.ylim(0, 100)
        plt.grid(axis="y", linestyle=":", linewidth=0.7)
        
        if i == 1:
            plt.title(
                "Error-Type Percentages over 12 Counter-Balanced Conditions",
                fontsize=24, pad=12
            )
        if i == 4:
            plt.xlabel("Condition (Layout 1–12)", fontsize=18)
    
    plt.tight_layout()
    
    # 保存图片
    output_path = project_root / output_file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 只保存PDF
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    
    print(f"✅ 已保存: {output_path}")
    print()
    
    # 显示统计信息
    print("📊 统计信息:")
    for et in error_types:
        error_series = error_dict[et]
        mean_rate = error_series.mean() * 100
        std_rate = error_series.std() * 100
        print(f"  {et:20s}: 平均 {mean_rate:>6.2f}% (标准差 {std_rate:>5.2f}%)")
    
    return agg_df


def main():
    project_root = Path(__file__).parent.parent.parent
    
    item_level_file = "data/raw/main_experiment/main_experiment_items.csv"
    output_file = "figures/figureA1_error_curves_by_condition.pdf"
    
    # 检查输入文件是否存在
    if not (project_root / item_level_file).exists():
        print(f"❌ 错误: 输入文件不存在: {item_level_file}")
        return
    
    generate_error_curves_from_item_level(item_level_file, output_file)


if __name__ == "__main__":
    main()

