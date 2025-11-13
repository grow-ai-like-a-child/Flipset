#!/usr/bin/env python3
"""
从control_experiment_summary.json生成l1_accuracy和mental_rotation_accuracy的CSV文件
生成新的CSV文件，直接覆盖现有的l1_accuracy.csv和mental_rotation_accuracy.csv
"""

import json
import pandas as pd
from pathlib import Path
import re


def get_model_series(model_name):
    """从模型名称提取系列"""
    if 'InternVL2-' in model_name and 'InternVL2_' not in model_name:
        return 'InternVL2'
    elif 'InternVL2_' in model_name:
        return 'InternVL2.5'
    elif 'InternVL3-' in model_name or 'InternVL3_5-' in model_name:
        return 'InternVL3'
    elif 'Mantis-' in model_name:
        return 'Mantis'
    elif 'gemma-' in model_name:
        return 'Gemma'
    elif 'llava-onevision-' in model_name:
        return 'LLaVA-OneVision'
    elif 'llava-' in model_name.lower():
        return 'LLaVA'
    elif 'qwen' in model_name.lower():
        return 'Qwen'
    elif 'janus' in model_name.lower():
        return 'Janus'
    elif 'moondream' in model_name.lower():
        return 'Moondream'
    elif 'vlaa' in model_name.lower():
        return 'VLAA'
    elif 'mini-internvl' in model_name.lower():
        return 'Mini-InternVL'
    elif 'xgen' in model_name.lower():
        return 'XGen'
    else:
        return 'Other'


def generate_csv_from_control_summary(summary_file, output_dir):
    """
    从control_experiment_summary.json生成l1_accuracy和mental_rotation_accuracy的CSV文件
    
    Args:
        summary_file: control_experiment_summary.json的路径
        output_dir: 输出目录
    """
    print("=" * 60)
    print("从control_experiment_summary.json生成CSV文件")
    print("=" * 60)
    print(f"输入文件: {summary_file}")
    print(f"输出目录: {output_dir}")
    print()
    
    # 读取control_experiment_summary.json
    print("📖 读取数据...")
    with open(summary_file, 'r', encoding='utf-8') as f:
        summary_data = json.load(f)
    
    print(f"找到 {len(summary_data)} 个模型")
    print()
    
    # 计算每个模型的L1和MR准确率
    l1_accuracies = []
    mr_accuracies = []
    
    print("📊 计算准确率...")
    for model_name, model_data in summary_data.items():
        if not isinstance(model_data, dict):
            print(f"⚠️  跳过 {model_name}: 数据格式不正确")
            continue
        
        # 获取L1和MR数据
        l1_results = model_data.get('L1', {})
        mr_results = model_data.get('MR', {})
        
        # 计算L1准确率
        l1_total = len(l1_results)
        l1_correct = sum(1 for score in l1_results.values() if score == 1)
        l1_accuracy = l1_correct / l1_total if l1_total > 0 else 0.0
        
        # 计算MR准确率
        mr_total = len(mr_results)
        mr_correct = sum(1 for score in mr_results.values() if score == 1)
        mr_accuracy = mr_correct / mr_total if mr_total > 0 else 0.0
        
        # 获取模型系列
        series = get_model_series(model_name)
        
        # 添加到列表
        l1_accuracies.append({
            'Model_Name': model_name,
            'Series': series,
            'L1Accuracy': round(l1_accuracy, 6)
        })
        
        mr_accuracies.append({
            'Model_Name': model_name,
            'Rotation_Accuracy': round(mr_accuracy, 6)
        })
        
        print(f"  {model_name}: L1={l1_correct}/{l1_total}={l1_accuracy:.4f}, MR={mr_correct}/{mr_total}={mr_accuracy:.4f}")
    
    # 创建DataFrame
    l1_df = pd.DataFrame(l1_accuracies)
    mr_df = pd.DataFrame(mr_accuracies)
    
    # 排序
    l1_df = l1_df.sort_values(['Series', 'L1Accuracy'], ascending=[True, False])
    mr_df = mr_df.sort_values('Rotation_Accuracy', ascending=False)
    
    # 保存为CSV（直接覆盖原有的L1ACC.csv和MRACC.csv）
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    l1_output = output_dir / "l1_accuracy.csv"
    mr_output = output_dir / "mental_rotation_accuracy.csv"
    
    l1_df.to_csv(l1_output, index=False)
    mr_df.to_csv(mr_output, index=False)
    
    print()
    print("=" * 60)
    print("✅ 生成完成！")
    print("=" * 60)
    print(f"共处理 {len(l1_df)} 个模型")
    print()
    print(f"📁 L1准确率文件: {l1_output}")
    print(f"   平均L1准确率: {l1_df['L1Accuracy'].mean():.6f}")
    print(f"   最高L1准确率: {l1_df['L1Accuracy'].max():.6f} ({l1_df.iloc[0]['Model_Name']})")
    print(f"   最低L1准确率: {l1_df['L1Accuracy'].min():.6f} ({l1_df.iloc[-1]['Model_Name']})")
    print()
    print(f"📁 MR准确率文件: {mr_output}")
    print(f"   平均MR准确率: {mr_df['Rotation_Accuracy'].mean():.6f}")
    print(f"   最高MR准确率: {mr_df['Rotation_Accuracy'].max():.6f} ({mr_df.iloc[0]['Model_Name']})")
    print(f"   最低MR准确率: {mr_df['Rotation_Accuracy'].min():.6f} ({mr_df.iloc[-1]['Model_Name']})")
    print()
    
    # 显示前10个模型
    print("前10个模型（L1准确率）:")
    print("-" * 80)
    print(f"{'模型名称':<50} {'系列':<20} {'L1准确率':<15}")
    print("-" * 80)
    for _, row in l1_df.head(10).iterrows():
        print(f"{row['Model_Name']:<50} {row['Series']:<20} {row['L1Accuracy']:<15.6f}")
    
    print()
    print("前10个模型（MR准确率）:")
    print("-" * 80)
    print(f"{'模型名称':<50} {'MR准确率':<15}")
    print("-" * 80)
    for _, row in mr_df.head(10).iterrows():
        print(f"{row['Model_Name']:<50} {row['Rotation_Accuracy']:<15.6f}")
    
    return l1_df, mr_df


def main():
    """主函数"""
    # 获取项目根目录
    project_root = Path(__file__).parent.parent.parent
    
    # 输入和输出路径
    summary_file = project_root / "data" / "raw" / "control_experiment" / "control_experiment_summary.json"
    output_dir = project_root / "data" / "processed" / "control_experiment"
    
    # 检查输入文件是否存在
    if not summary_file.exists():
        print(f"❌ 错误: 未找到输入文件 {summary_file}")
        return
    
    # 生成CSV文件
    l1_df, mr_df = generate_csv_from_control_summary(summary_file, output_dir)
    
    return l1_df, mr_df


if __name__ == "__main__":
    main()

