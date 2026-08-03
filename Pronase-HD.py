import csv
import os


class PeptideMassCalculator:
    def __init__(self):
        # 氨基酸的准确质量（单同位素质量）
        self.amino_acid_masses = {
            'A': 71.03711,  # 丙氨酸
            'R': 156.10111,  # 精氨酸
            'N': 114.04293,  # 天冬酰胺
            'D': 115.02694,  # 天冬氨酸
            'C': 103.00919,  # 半胱氨酸
            'E': 129.04259,  # 谷氨酸
            'Q': 128.05858,  # 谷氨酰胺
            'G': 57.02146,  # 甘氨酸
            'H': 137.05891,  # 组氨酸
            'I': 113.08406,  # 异亮氨酸
            'L': 113.08406,  # 亮氨酸
            'K': 128.09496,  # 赖氨酸
            'M': 131.04049,  # 甲硫氨酸
            'F': 147.06841,  # 苯丙氨酸
            'P': 97.05276,  # 脯氨酸
            'S': 87.03203,  # 丝氨酸
            'T': 101.04768,  # 苏氨酸
            'W': 186.07931,  # 色氨酸
            'Y': 163.06333,  # 酪氨酸
            'V': 99.06841,  # 缬氨酸
        }

        # 水的质量（肽链两端）
        self.water_mass = 18.01056

        # 常见加合离子的质量
        self.adduct_masses = {
            'H+': 1.00728,  # 氢正离子
            'NH4+': 18.03383,  # 铵离子 (NH4+)
            'Na+': 22.98922,  # 钠离子
            'K+': 38.96316,  # 钾离子
            'H2O+': 18.01056,  # 水加合
            '-H2O': -18.01056,  # 脱水
            'CH3OH+': 32.02621,  # 甲醇加合
            'ACN+': 41.02655,  # 乙腈加合
        }

    def calculate_peptide_mass(self, sequence, modifications=None, charge=0, adducts=None):
        """
        计算多肽的准确质量

        参数:
        sequence: 多肽序列字符串（单字母代码）
        modifications: 修饰字典，格式为 {位置: 修饰质量} 或 {位置: [修饰质量1, 修饰质量2, ...]}
        charge: 电荷数（默认0，表示中性）
        adducts: 加合离子列表，如 ['H+', 'Na+']

        返回:
        多肽的准确质量
        """
        # 验证序列
        if not sequence:
            raise ValueError("多肽序列不能为空")

        sequence = sequence.upper()  # 转换为大写

        # 计算氨基酸总质量
        total_mass = 0
        for i, aa in enumerate(sequence, 1):
            if aa not in self.amino_acid_masses:
                raise ValueError(f"未知的氨基酸代码: {aa}")
            total_mass += self.amino_acid_masses[aa]

        # 添加肽链两端的水分子质量
        total_mass += self.water_mass

        # 添加修饰质量
        if modifications:
            for position, mod_info in modifications.items():
                if position < 1 or position > len(sequence):
                    raise ValueError(f"修饰位置 {position} 超出序列范围(1-{len(sequence)})")

                # 处理修饰信息：可以是单个质量值或质量值列表
                if isinstance(mod_info, (int, float)):
                    # 单个修饰质量
                    total_mass += float(mod_info)
                elif isinstance(mod_info, list):
                    # 多个修饰质量
                    for mod_mass in mod_info:
                        total_mass += float(mod_mass)
                else:
                    raise ValueError(f"修饰信息格式错误: {mod_info}")

        # 添加加合离子质量
        if adducts:
            for adduct in adducts:
                if adduct in self.adduct_masses:
                    total_mass += self.adduct_masses[adduct]
                else:
                    raise ValueError(f"未知的加合离子: {adduct}")

        # 考虑电荷（如果是带电状态）
        if charge != 0:
            # 对于正电荷，需要减去电子的质量
            total_mass -= charge * 0.00054858

        return total_mass

    def calculate_mh_plus_mass(self, sequence, modifications=None):
        """
        计算[M+H]+质量（质谱中最常用的形式）
        """
        # 先计算中性质量
        neutral_mass = self.calculate_peptide_mass(sequence, modifications, charge=0, adducts=None)
        # 加上一个质子得到[M+H]+
        mh_plus = neutral_mass + self.adduct_masses['H+']
        return mh_plus

    def validate_sequence(self, sequence):
        """验证多肽序列是否有效"""
        sequence = sequence.upper()
        valid_aas = set(self.amino_acid_masses.keys())

        invalid_chars = []
        for aa in sequence:
            if aa not in valid_aas:
                invalid_chars.append(aa)

        if invalid_chars:
            return False, f"序列包含无效字符: {set(invalid_chars)}"
        return True, "序列有效"

    def batch_process_sequences(self, input_file, output_file, modification_mass=104.02905):
        """
        批量处理序列文件，为每条序列添加104.02905 Da的修饰，并计算M+H分子量

        参数:
        input_file: 输入文件路径（CSV或TXT格式）
        output_file: 输出文件路径（CSV格式）
        modification_mass: 修饰的质量，默认为104.02905 Da

        返回:
        成功处理的序列数量
        """
        sequences = []

        # 读取输入文件
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                # 尝试根据文件扩展名判断格式
                if input_file.lower().endswith('.csv'):
                    # CSV格式
                    reader = csv.reader(f)
                    for row in reader:
                        if row and row[0].strip():  # 确保行不为空
                            sequences.append(row[0].strip())
                else:
                    # 假设是TXT格式，每行一个序列
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):  # 跳过空行和注释行
                            sequences.append(line)

        except FileNotFoundError:
            print(f"错误: 找不到文件 {input_file}")
            return 0
        except Exception as e:
            print(f"读取文件时出错: {e}")
            return 0

        if not sequences:
            print("错误: 输入文件中没有找到有效的序列")
            return 0

        print(f"成功读取 {len(sequences)} 条序列")

        # 处理每条序列
        results = []
        valid_count = 0
        invalid_count = 0

        for i, seq in enumerate(sequences, 1):
            try:
                # 验证序列
                is_valid, message = self.validate_sequence(seq)
                if not is_valid:
                    print(f"警告: 第{i}条序列无效: {seq} - {message}")
                    invalid_count += 1
                    continue

                # 添加修饰（不指定位置，仅添加修饰质量）
                # 这里我们添加一个修饰，但不指定在特定氨基酸上
                # 注意：在计算中，修饰必须关联到特定位置
                # 为了简化，我们在位置1（N端）添加修饰
                modifications = {1: modification_mass}

                # 计算M+H分子量
                mh_plus_mass = self.calculate_mh_plus_mass(seq, modifications)

                # 添加到结果
                results.append({
                    'sequence': seq,
                    'mh_plus_mass': mh_plus_mass
                })

                valid_count += 1

                # 显示进度
                if i % 100 == 0:
                    print(f"已处理 {i}/{len(sequences)} 条序列...")

            except Exception as e:
                print(f"处理序列 {seq} 时出错: {e}")
                invalid_count += 1

        # 写入输出文件
        try:
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # 写入表头
                writer.writerow(['sequence', 'mh_plus_mass'])
                # 写入数据
                for result in results:
                    writer.writerow([result['sequence'], f"{result['mh_plus_mass']:.6f}"])

            print(f"成功处理 {valid_count} 条序列，跳过 {invalid_count} 条无效序列")
            print(f"结果已保存到: {output_file}")

            return valid_count

        except Exception as e:
            print(f"写入输出文件时出错: {e}")
            return 0


def main():
    calculator = PeptideMassCalculator()

    print("=== 多肽准确质量计算器 ===")
    print("支持的氨基酸: A, R, N, D, C, E, Q, G, H, I, L, K, M, F, P, S, T, W, Y, V")
    print("\n请选择操作模式:")
    print("1. 交互式计算单个序列")
    print("2. 批量处理文件中的序列")
    print("3. 退出程序")
    print()

    while True:
        try:
            choice = input("请选择操作 (1-3): ").strip()

            if choice == '1':
                interactive_mode(calculator)
            elif choice == '2':
                batch_mode(calculator)
            elif choice == '3':
                print("程序已退出")
                break
            else:
                print("无效选择，请重新输入")
        except KeyboardInterrupt:
            print("\n程序被用户中断")
            break
        except Exception as e:
            print(f"发生错误: {e}")


def interactive_mode(calculator):
    """交互式计算单个序列模式"""
    print("\n=== 交互式计算模式 ===")
    print("支持的氨基酸: A, R, N, D, C, E, Q, G, H, I, L, K, M, F, P, S, T, W, Y, V")
    print("输入 'back' 返回主菜单\n")

    while True:
        # 获取多肽序列
        sequence = input("请输入多肽序列（单字母代码）: ").strip()

        if sequence.lower() == 'back':
            print("返回主菜单\n")
            return
        elif sequence.lower() == 'quit':
            print("程序已退出")
            exit()

        # 验证序列
        is_valid, message = calculator.validate_sequence(sequence)
        if not is_valid:
            print(f"错误: {message}\n")
            continue

        # 询问是否添加修饰
        modifications = {}
        add_mods = input("是否添加104.02905修饰？(y/n): ").strip().lower()
        if add_mods == 'y':
            # 默认在位置1（N端）添加修饰
            modifications = {1: 104.02905}
            print("已在N端添加104.02905 Da修饰")

        # 计算质量
        try:
            neutral_mass = calculator.calculate_peptide_mass(sequence, modifications)
            mh_plus_mass = calculator.calculate_mh_plus_mass(sequence, modifications)

            print(f"\n{'=' * 60}")
            print(f"多肽序列: {sequence} (长度: {len(sequence)})")

            if modifications:
                print(f"修饰: 位置1添加104.02905 Da修饰")

            print(f"{'-' * 60}")
            print(f"中性质量: {neutral_mass:.6f} Da")
            print(f"[M+H]+ 质量: {mh_plus_mass:.6f} Da")
            print(f"{'=' * 60}\n")

        except Exception as e:
            print(f"计算错误: {e}\n")


def batch_mode(calculator):
    """批量处理文件模式"""
    print("\n=== 批量处理模式 ===")
    print("功能: 读取文件中的氨基酸序列，为每条序列添加104.02905 Da修饰")
    print("      并计算[M+H]+分子量，输出包含两列的CSV文件")
    print()

    # 获取输入文件路径
    while True:
        input_file = input("请输入输入文件路径 (CSV或TXT格式): ").strip()

        if input_file.lower() == 'back':
            print("返回主菜单\n")
            return

        if not os.path.exists(input_file):
            print(f"错误: 文件 {input_file} 不存在，请重新输入")
            continue

        break

    # 获取输出文件路径
    default_output = input_file.rsplit('.', 1)[0] + '_modified.csv'
    output_file = input(f"请输入输出文件路径 [默认: {default_output}]: ").strip()
    if not output_file:
        output_file = default_output

    # 确认是否使用默认修饰质量
    mod_mass_input = input(f"请输入修饰质量 (Da) [默认 104.02905]: ").strip()
    if mod_mass_input:
        try:
            modification_mass = float(mod_mass_input)
        except ValueError:
            print(f"无效的质量值，使用默认值 104.02905")
            modification_mass = 104.02905
    else:
        modification_mass = 104.02905

    print(f"\n处理设置:")
    print(f"  输入文件: {input_file}")
    print(f"  输出文件: {output_file}")
    print(f"  修饰质量: {modification_mass} Da")
    print(f"  修饰位置: N端")

    confirm = input("\n是否开始处理？(y/n): ").strip().lower()
    if confirm != 'y':
        print("取消处理")
        return

    # 处理文件
    print("\n开始处理...")
    processed_count = calculator.batch_process_sequences(
        input_file,
        output_file,
        modification_mass=modification_mass
    )

    if processed_count > 0:
        print("处理完成!")

        # 询问是否显示部分结果
        show_results = input("\n是否显示前5条结果？(y/n): ").strip().lower()
        if show_results == 'y':
            try:
                with open(output_file, 'r', newline='', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    rows = list(reader)

                    print(f"\n{'=' * 60}")
                    print(f"{'前5条结果:'}")
                    print('-' * 60)

                    # 显示标题行
                    if rows:
                        print(f"{'序列':<30} {'M+H分子量':<20}")
                        print('-' * 60)

                    # 显示前5条数据行
                    for i, row in enumerate(rows[1:6], 1):
                        if len(row) >= 2:
                            print(f"{row[0]:<30} {row[1]:<20}")

                    print(f"{'=' * 60}\n")
            except Exception as e:
                print(f"显示结果时出错: {e}")

    print("返回主菜单\n")


def simple_batch_process(input_file, output_file):
    """
    简单的批量处理函数，用于命令行调用

    参数:
    input_file: 输入文件路径
    output_file: 输出文件路径
    """
    calculator = PeptideMassCalculator()

    print("批量处理序列文件...")
    print(f"输入文件: {input_file}")
    print(f"输出文件: {output_file}")
    print(f"修饰质量: 104.02905 Da")

    if not os.path.exists(input_file):
        print(f"错误: 输入文件 {input_file} 不存在")
        return False

    processed_count = calculator.batch_process_sequences(input_file, output_file)

    if processed_count > 0:
        print(f"成功处理 {processed_count} 条序列")
        return True
    else:
        print("处理失败")
        return False


# 示例：测试批量处理
def test_batch_processing():
    """测试批量处理功能"""
    calculator = PeptideMassCalculator()

    print("测试批量处理功能")
    print("-" * 50)

    # 创建测试数据
    test_sequences = [
        "AVFAR",
        "QIKDLLV",
        "YGGFL",
        "ACE",
        "PEPTIDE"
    ]

    # 将测试数据写入临时文件
    test_input = "test_sequences.csv"
    with open(test_input, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        for seq in test_sequences:
            writer.writerow([seq])

    print(f"创建测试文件: {test_input}")
    print(f"测试序列: {test_sequences}")

    # 处理测试文件
    test_output = "test_results.csv"
    processed_count = calculator.batch_process_sequences(test_input, test_output)

    if processed_count > 0:
        print(f"\n处理结果:")
        with open(test_output, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)

            for i, row in enumerate(rows[1:], 1):
                print(f"  {row[0]}: {row[1]} Da")

    # 清理临时文件
    if os.path.exists(test_input):
        os.remove(test_input)
    if os.path.exists(test_output):
        os.remove(test_output)

    print("-" * 50)


if __name__ == "__main__":
    # 检查命令行参数
    import sys

    if len(sys.argv) == 3:
        # 命令行模式: python script.py input.csv output.csv
        input_file = sys.argv[1]
        output_file = sys.argv[2]
        success = simple_batch_process(input_file, output_file)
        if success:
            sys.exit(0)
        else:
            sys.exit(1)
    elif len(sys.argv) == 2 and sys.argv[1] == "--test":
        # 测试模式
        test_batch_processing()
    else:
        # 交互式模式
        main()