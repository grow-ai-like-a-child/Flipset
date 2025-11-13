#!/usr/bin/env python3
"""
生成Figure 3 - 自动使用所有在L1、L2、MR三个任务中都有数据的模型
基于原有代码，但自动筛选所有重合模型（24个），而非硬编码的14个
"""

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import seaborn as sns
from scipy import stats
from pathlib import Path
import re

# --- Configuration ---
# Font sizes
TITLE_FSIZE = 18
SUBTITLE_FSIZE = 20
AXIS_LABEL_FSIZE = 20
TICK_LABEL_FSIZE = 12  # 减小字体以适应更多模型
LEGEND_FSIZE = 14
TEXT_FSIZE = 14

# Paths
# 使用项目根目录的相对路径
project_root = Path(__file__).parent.parent.parent
L1_ACC_PATH = project_root / "data" / "processed" / "control_experiment" / "l1_accuracy.csv"
L2_ACC_PATH = project_root / "data" / "processed" / "main_experiment" / "l2_accuracy.csv"
MR_ACC_PATH = project_root / "data" / "processed" / "control_experiment" / "mental_rotation_accuracy.csv"
OUTPUT_DIR = project_root / "figures"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILENAME = OUTPUT_DIR / "figure3_control_experiment.pdf"

# --- Data Loading and Merging ---
def load_and_merge_data():
    """加载并合并三个任务的数据，自动筛选所有重合的模型"""
    
    # 读取L1数据
    l1_data = pd.read_csv(L1_ACC_PATH)
    l1_data = l1_data.rename(columns={'Model_Name': 'Model', 'L1Accuracy': 'L1_Accuracy'})
    
    # 读取L2数据
    l2_data = pd.read_csv(L2_ACC_PATH)
    l2_data = l2_data.rename(columns={'Models': 'Model', 'L2Accuracy': 'L2_Accuracy'})
    
    # 读取MR数据
    mr_data = pd.read_csv(MR_ACC_PATH)
    mr_data = mr_data.rename(columns={'Model_Name': 'Model', 'Rotation_Accuracy': 'MR_Accuracy'})
    
    # 创建模型名称映射
    def create_model_mapping():
        mapping = {}
        
        # L1和MR数据中的模型名称（有-69-Control后缀）
        for _, row in l1_data.iterrows():
            clean_name = row['Model'].replace('-69-Control', '').replace('-MPO', '')
            mapping[clean_name] = {
                'L1_Model': row['Model'],
                'Series': row['Series'],
                'L1_Accuracy': row['L1_Accuracy']
            }
        
        # 添加MR数据
        for _, row in mr_data.iterrows():
            clean_name = row['Model'].replace('-69-Control', '').replace('-MPO', '')
            if clean_name in mapping:
                mapping[clean_name]['MR_Model'] = row['Model']
                mapping[clean_name]['MR_Accuracy'] = row['MR_Accuracy']
        
        # 添加L2数据（无后缀）
        for _, row in l2_data.iterrows():
            if row['Model'] in mapping:
                mapping[row['Model']]['L2_Model'] = row['Model']
                mapping[row['Model']]['L2_Accuracy'] = row['L2_Accuracy']
        
        return mapping
    
    # 创建映射
    model_mapping = create_model_mapping()
    
    # 转换为DataFrame - 只保留三个任务都有数据的模型
    merged_data = []
    for clean_name, data_dict in model_mapping.items():
        if 'L1_Accuracy' in data_dict and 'L2_Accuracy' in data_dict and 'MR_Accuracy' in data_dict:
            merged_data.append({
                'Model': clean_name,
                'Series': data_dict['Series'],
                'L1_Accuracy': data_dict['L1_Accuracy'],
                'L2_Accuracy': data_dict['L2_Accuracy'],
                'MR_Accuracy': data_dict['MR_Accuracy']
            })
    
    merged_data = pd.DataFrame(merged_data)
    
    # 提取参数量
    def extract_params(model_name):
        # 匹配各种参数量格式
        patterns = [
            r'(\d+\.?\d*)[Bb]',  # 如 7B, 13B, 72B
            r'(\d+\.?\d*)[Mm]',  # 如 1M, 3M
        ]
        
        for pattern in patterns:
            match = re.search(pattern, model_name)
            if match:
                return float(match.group(1))
        
        return None
    
    merged_data['Parameters'] = merged_data['Model'].apply(extract_params)
    
    # 创建简化的模型名称用于显示
    def create_display_name(row):
        series = row['Series']
        params = row['Parameters']
        model_name = row['Model']
        
        if params:
            if series == 'LLaVA-OneVision':
                # 提取变体信息并创建简洁名称
                if 'ov-chat' in model_name:
                    return f"LLaVA-OV Chat\n{params:.1f}B"
                elif 'ov-hf' in model_name:
                    return f"LLaVA-OV\n{params:.1f}B"
                elif 'si-hf' in model_name:
                    return f"LLaVA-SI\n{params:.1f}B"
                else:
                    return f"LLaVA-OneVision\n{params:.1f}B"
            elif series == 'InternVL2.5':
                return f"InternVL2.5\n{params:.0f}B"
            elif series == 'Janus':
                # Janus系列特殊处理
                if 'Pro' in model_name:
                    if '7B' in model_name:
                        return f"Janus-Pro\n7B"
                    elif '1B' in model_name:
                        return f"Janus-Pro\n1B"
                elif 'Flow' in model_name:
                    return f"JanusFlow\n1.3B"
                else:
                    return f"Janus\n1.3B"
            elif series == 'Qwen':
                return f"Qwen2.5-VL\n{params:.0f}B"
            elif series == 'Gemma':
                return f"Gemma-3\n{params:.0f}B"
            else:
                return f"{series}\n{params:.0f}B"
        else:
            return series
    
    merged_data['Display_Name'] = merged_data.apply(create_display_name, axis=1)
    
    return merged_data

def create_figure3():
    """创建Figure 3 - 自动使用所有重合的模型"""
    
    # 加载数据（已经自动筛选了所有三个任务都有数据的模型）
    data = load_and_merge_data()
    
    # 直接使用所有数据，不再硬编码筛选
    target_data = data.copy()
    
    # 按参数量和系列排序
    target_data = target_data.sort_values(['Series', 'Parameters'])
    
    print(f"自动找到 {len(target_data)} 个在L1、L2、MR三个任务中都有数据的模型")
    print("模型列表:")
    for i, (_, row) in enumerate(target_data.iterrows(), 1):
        print(f"  {i:2d}. {row['Display_Name']:30s} L1={row['L1_Accuracy']:.3f}, L2={row['L2_Accuracy']:.3f}, MR={row['MR_Accuracy']:.3f}")
    
    # 设置字体大小
    plt.rcParams.update({
        'font.size': TICK_LABEL_FSIZE,
        'axes.titlesize': SUBTITLE_FSIZE,
        'axes.labelsize': AXIS_LABEL_FSIZE,
        'xtick.labelsize': TICK_LABEL_FSIZE,
        'ytick.labelsize': TICK_LABEL_FSIZE,
        'legend.fontsize': LEGEND_FSIZE
    })
    
    # 创建图形 - 增加宽度以适应24个模型
    fig = plt.figure(figsize=(30, 12))  # 从24增加到30
    gs = fig.add_gridspec(2, 3, height_ratios=[1.2, 1], width_ratios=[1, 1, 1], hspace=0.4, wspace=0.2)
    
    # --- Subplot (a): 垂直条形图 ---
    ax0 = fig.add_subplot(gs[0, :])  # 占据第一行的所有列
    
    # 准备数据 - 创建垂直条形图
    x_pos = np.arange(len(target_data))
    bar_width = 0.12  # 减小条形宽度以适应更多模型
    
    # 定义颜色 - 完全按照用户图片的颜色
    colors = {'L1_Accuracy': '#2ca02c', 'L2_Accuracy': '#1f77b4', 'MR_Accuracy': '#ff7f0e'}
    
    # 绘制垂直条形图
    ax0.bar(x_pos - bar_width, target_data['L1_Accuracy'], bar_width, 
            label='L1', color=colors['L1_Accuracy'], alpha=0.8)
    ax0.bar(x_pos, target_data['L2_Accuracy'], bar_width, 
            label='L2', color=colors['L2_Accuracy'], alpha=0.8)
    ax0.bar(x_pos + bar_width, target_data['MR_Accuracy'], bar_width, 
            label='MR', color=colors['MR_Accuracy'], alpha=0.8)
    
    # 设置标签和标题
    # ax0.set_xlabel('Model', fontsize=AXIS_LABEL_FSIZE, labelpad=-15)  # 移除Model标签
    ax0.set_ylabel('Accuracy', fontsize=AXIS_LABEL_FSIZE)
    ax0.set_xticks(x_pos)
    # 标签横着显示
    ax0.set_xticklabels(target_data['Display_Name'], rotation=0, ha='center', fontsize=12, fontweight='bold')
    ax0.legend(fontsize=LEGEND_FSIZE)
    ax0.grid(axis='y', linestyle='--', alpha=0.7)
    ax0.set_ylim(0, 1)
    
    # --- Subplot (b): 三个相关性子图并排 ---
    # 计算相关性
    corr_l1_l2, p_val_l1_l2 = stats.pearsonr(target_data['L1_Accuracy'], target_data['L2_Accuracy'])
    corr_l1_mr, p_val_l1_mr = stats.pearsonr(target_data['L1_Accuracy'], target_data['MR_Accuracy'])
    corr_l2_mr, p_val_l2_mr = stats.pearsonr(target_data['L2_Accuracy'], target_data['MR_Accuracy'])
    
    # L1 vs L2 (左图)
    ax1_1 = fig.add_subplot(gs[1, 0])
    ax1_1.scatter(target_data['L1_Accuracy'], target_data['L2_Accuracy'], 
                  color='blue', alpha=0.7, s=100)
    
    # 添加拟合线
    z = np.polyfit(target_data['L1_Accuracy'], target_data['L2_Accuracy'], 1)
    p = np.poly1d(z)
    ax1_1.plot(target_data['L1_Accuracy'], p(target_data['L1_Accuracy']),
               "r--", alpha=0.8, linewidth=2, label=f'Fit line (r={corr_l1_l2:.3f})')
    
    ax1_1.set_xlabel('L1 VPT Accuracy', fontsize=AXIS_LABEL_FSIZE)
    ax1_1.set_ylabel('L2 VPT Accuracy', fontsize=AXIS_LABEL_FSIZE)
    ax1_1.set_title(f'L1 vs L2 (r={corr_l1_l2:.3f}, p={p_val_l1_l2:.3f})', fontsize=SUBTITLE_FSIZE)
    ax1_1.legend(fontsize=LEGEND_FSIZE+4)
    ax1_1.grid(True, alpha=0.7)
    ax1_1.set_xlim(0, 1)
    ax1_1.set_ylim(0, 0.35)
    # 设置刻度标签
    ax1_1.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax1_1.set_xticklabels(['', '0.2', '0.4', '0.6', '0.8', '1.0'])
    ax1_1.set_yticks([0, 0.1, 0.2, 0.3])
    ax1_1.set_yticklabels(['0', '0.1', '0.2', '0.3'])
    
    # MR vs L1 (中图)
    ax1_2 = fig.add_subplot(gs[1, 1])
    ax1_2.scatter(target_data['MR_Accuracy'], target_data['L1_Accuracy'], 
                  color='green', alpha=0.7, s=100)
    
    # 添加拟合线
    z = np.polyfit(target_data['MR_Accuracy'], target_data['L1_Accuracy'], 1)
    p = np.poly1d(z)
    ax1_2.plot(target_data['MR_Accuracy'], p(target_data['MR_Accuracy']),
               "r--", alpha=0.8, linewidth=2, label=f'Fit line (r={corr_l1_mr:.3f})')
    
    ax1_2.set_xlabel('MR Accuracy', fontsize=AXIS_LABEL_FSIZE)
    ax1_2.set_ylabel('L1 VPT Accuracy', fontsize=AXIS_LABEL_FSIZE)
    ax1_2.set_title(f'MR vs L1 (r={corr_l1_mr:.3f}, p={p_val_l1_mr:.3f})', fontsize=SUBTITLE_FSIZE)
    ax1_2.legend(fontsize=LEGEND_FSIZE+4)
    ax1_2.grid(True, alpha=0.7)
    ax1_2.set_xlim(0, 0.6)
    ax1_2.set_ylim(0, 1)
    # 设置刻度标签
    ax1_2.set_xticks([0, 0.2, 0.4, 0.6])
    ax1_2.set_xticklabels(['', '0.2', '0.4', '0.6'])
    ax1_2.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax1_2.set_yticklabels(['0', '0.2', '0.4', '0.6', '0.8', '1.0'])
    
    # MR vs L2 (右图)
    ax1_3 = fig.add_subplot(gs[1, 2])
    ax1_3.scatter(target_data['MR_Accuracy'], target_data['L2_Accuracy'], 
                  color='orange', alpha=0.7, s=100)
    
    # 添加拟合线
    z = np.polyfit(target_data['MR_Accuracy'], target_data['L2_Accuracy'], 1)
    p = np.poly1d(z)
    ax1_3.plot(target_data['MR_Accuracy'], p(target_data['MR_Accuracy']), 
               "r--", alpha=0.8, linewidth=2, label=f'Fit line (r={corr_l2_mr:.3f})')
    
    ax1_3.set_xlabel('MR Accuracy', fontsize=AXIS_LABEL_FSIZE)
    ax1_3.set_ylabel('L2 VPT Accuracy', fontsize=AXIS_LABEL_FSIZE)
    ax1_3.set_title(f'MR vs L2 (r={corr_l2_mr:.3f}, p={p_val_l2_mr:.3f})', fontsize=SUBTITLE_FSIZE)
    ax1_3.legend(fontsize=LEGEND_FSIZE+4)
    ax1_3.grid(True, alpha=0.7)
    ax1_3.set_xlim(0, 0.6)
    ax1_3.set_ylim(0, 0.35)
    # 设置刻度标签
    ax1_3.set_xticks([0, 0.2, 0.4, 0.6])
    ax1_3.set_xticklabels(['', '0.2', '0.4', '0.6'])
    ax1_3.set_yticks([0, 0.1, 0.2, 0.3])
    ax1_3.set_yticklabels(['0', '0.1', '0.2', '0.3'])
    
    # 添加(a)和(b)标签
    fig.text(0.08, 0.92, '(a)', fontsize=24, fontweight='bold', 
             verticalalignment='top', horizontalalignment='left')
    fig.text(0.08, 0.45, '(b)', fontsize=24, fontweight='bold', 
             verticalalignment='top', horizontalalignment='left')
    
    # 保存图形
    plt.tight_layout()
    plt.savefig(OUTPUT_FILENAME, dpi=300, bbox_inches='tight')
    print(f"\n✅ 图形已保存: {OUTPUT_FILENAME}")
    plt.show()
    
    print("\n📊 相关性分析结果:")
    print("-" * 60)
    print(f"L1 vs L2: r = {corr_l1_l2:.3f}, p = {p_val_l1_l2:.3f}")
    print(f"L1 vs MR: r = {corr_l1_mr:.3f}, p = {p_val_l1_mr:.3f}")
    print(f"L2 vs MR: r = {corr_l2_mr:.3f}, p = {p_val_l2_mr:.3f}")

if __name__ == "__main__":
    create_figure3()

