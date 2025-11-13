#!/usr/bin/env python3
"""
从main_summary_detailed.json生成L2ACC.csv
计算每个模型的L2准确率
"""

import json
import pandas as pd
from pathlib import Path


def generate_l2acc_from_summary(summary_file, output_file):
    """
    从main_experiment_summary.json生成l2_accuracy.csv
    
    Args:
        summary_file: main_experiment_summary.json的路径
        output_file: 输出的l2_accuracy.csv路径
    """
    print("=" * 60)
    print("从main_experiment_summary.json生成l2_accuracy.csv")
    print("=" * 60)
    print(f"输入文件: {summary_file}")
    print(f"输出文件: {output_file}")
    print()
    
    # 读取summary_detailed.json
    print("📖 读取数据...")
    with open(summary_file, 'r', encoding='utf-8') as f:
        summary_data = json.load(f)
    
    print(f"找到 {len(summary_data)} 个模型")
    print()
    
    # 计算每个模型的L2准确率
    l2_accuracies = []
    
    print("📊 计算L2准确率...")
    for model_name, model_results in summary_data.items():
        if not isinstance(model_results, dict):
            print(f"⚠️  跳过 {model_name}: 数据格式不正确")
            continue
        
        # 计算总样本数和正确样本数
        total_samples = len(model_results)
        correct_samples = sum(1 for score in model_results.values() if score == 1)
        
        # 计算准确率
        l2_accuracy = correct_samples / total_samples if total_samples > 0 else 0.0
        
        l2_accuracies.append({
            'Models': model_name,
            'Total_Samples': total_samples,
            'Correct_Samples': correct_samples,
            'L2Accuracy': l2_accuracy
        })
    
    # 创建DataFrame
    l2_df = pd.DataFrame(l2_accuracies)
    
    # 按准确率降序排序
    l2_df = l2_df.sort_values('L2Accuracy', ascending=False)
    
    # 保存为CSV
    output_file.parent.mkdir(parents=True, exist_ok=True)
    l2_df.to_csv(output_file, index=False)
    
    print()
    print("=" * 60)
    print("✅ 生成完成！")
    print("=" * 60)
    print(f"共处理 {len(l2_df)} 个模型")
    print(f"平均L2准确率: {l2_df['L2Accuracy'].mean():.6f}")
    print(f"最高L2准确率: {l2_df['L2Accuracy'].max():.6f} ({l2_df.iloc[0]['Models']})")
    print(f"最低L2准确率: {l2_df['L2Accuracy'].min():.6f} ({l2_df.iloc[-1]['Models']})")
    print()
    print(f"📁 文件已保存: {output_file}")
    
    # 显示前10个模型
    print()
    print("前10个模型:")
    print("-" * 80)
    print(f"{'模型名称':<50} {'准确率':<15} {'正确/总数':<15}")
    print("-" * 80)
    for _, row in l2_df.head(10).iterrows():
        print(f"{row['Models']:<50} {row['L2Accuracy']:<15.6f} {row['Correct_Samples']}/{row['Total_Samples']}")
    
    return l2_df


def main():
    """主函数"""
    # 获取项目根目录
    project_root = Path(__file__).parent.parent.parent
    
    # 输入和输出路径
    summary_file = project_root / "data" / "raw" / "main_experiment" / "main_experiment_summary.json"
    output_file = project_root / "data" / "processed" / "main_experiment" / "l2_accuracy.csv"
    
    # 检查输入文件是否存在
    if not summary_file.exists():
        print(f"❌ 错误: 未找到输入文件 {summary_file}")
        return
    
    # 生成L2ACC.csv
    l2_df = generate_l2acc_from_summary(summary_file, output_file)
    
    return l2_df


if __name__ == "__main__":
    main()

