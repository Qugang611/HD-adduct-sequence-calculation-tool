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

        # 常用修饰质量参考（仅用于显示参考，不强制使用）
        self.common_modifications = {
            'CAM': 57.02146,  # 碘乙酰胺烷基化
            'Iodoacetamide_derivative': 104.0258,  # 碘乙酰胺衍生物
            'Oxidation': 15.99492,  # 氧化
            'Phosphorylation': 79.96633,  # 磷酸化
            'Acetylation': 42.01056,  # 乙酰化
            'Methylation': 14.01565,  # 甲基化
            'Formylation': 27.99491,  # 甲酰化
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

    def show_adduct_options(self):
        """显示可用的加合离子选项"""
        print("\n可用的加合离子:")
        print("-" * 30)
        for i, (adduct, mass) in enumerate(self.adduct_masses.items(), 1):
            print(f"{i}. {adduct}: {mass:+.6f} Da")
        print("-" * 30)

    def show_common_modifications(self):
        """显示常用修饰质量参考"""
        print("\n常用修饰质量参考:")
        print("-" * 40)
        for i, (mod, mass) in enumerate(self.common_modifications.items(), 1):
            print(f"{i:2d}. {mod:25s}: {mass:+.6f} Da")
        print("-" * 40)


def main():
    calculator = PeptideMassCalculator()

    print("=== 多肽准确质量计算器 ===")
    print("支持的氨基酸: A, R, N, D, C, E, Q, G, H, I, L, K, M, F, P, S, T, W, Y, V")
    print("输入 'quit' 退出程序\n")

    while True:
        # 获取多肽序列
        sequence = input("请输入多肽序列（单字母代码）: ").strip()

        if sequence.lower() == 'quit':
            print("程序已退出")
            break

        # 验证序列
        is_valid, message = calculator.validate_sequence(sequence)
        if not is_valid:
            print(f"错误: {message}\n")
            continue

        # 询问修饰
        modifications = {}
        add_mods = input("是否添加修饰？(y/n): ").strip().lower()
        if add_mods == 'y':
            print("\n可以输入单个质量值或多个质量值:")
            print("单个质量: 1,104.0258")
            print("多个质量: 1,104.0258+15.99492 (或 1,[104.0258,15.99492])")
            print("显示常用修饰参考请输入 'show'")
            print("输入 'done' 结束修饰输入")

            while True:
                mod_input = input("修饰 [位置,质量]: ").strip()

                if mod_input.lower() == 'done':
                    break
                elif mod_input.lower() == 'show':
                    calculator.show_common_modifications()
                    continue

                try:
                    # 解析输入
                    if ',' not in mod_input:
                        print("格式错误，请使用: 位置,质量")
                        continue

                    position_str, mass_str = mod_input.split(',', 1)
                    position = int(position_str.strip())

                    # 验证位置
                    if position < 1 or position > len(sequence):
                        print(f"错误: 位置 {position} 超出序列范围(1-{len(sequence)})")
                        continue

                    # 处理质量值
                    mass_str = mass_str.strip()

                    # 检查是否是多个质量相加的格式
                    if '+' in mass_str:
                        # 格式: 104.0258+15.99492
                        mass_values = mass_str.split('+')
                        mod_masses = []
                        for m in mass_values:
                            mod_masses.append(float(m.strip()))
                        modifications[position] = mod_masses
                    elif mass_str.startswith('[') and mass_str.endswith(']'):
                        # 格式: [104.0258,15.99492]
                        mass_str = mass_str[1:-1]  # 去掉方括号
                        mass_values = mass_str.split(',')
                        mod_masses = []
                        for m in mass_values:
                            mod_masses.append(float(m.strip()))
                        modifications[position] = mod_masses
                    else:
                        # 单个质量值
                        modifications[position] = float(mass_str)

                    print(f"已添加修饰: 位置 {position} -> +{modifications[position]} Da")

                except ValueError as e:
                    print(f"格式错误: {e}")
                    continue

        # 询问加合离子
        adducts = []
        add_adducts = input("是否添加加合离子？(y/n): ").strip().lower()
        if add_adducts == 'y':
            calculator.show_adduct_options()
            print("请输入加合离子编号或名称 (多个用逗号分隔，如: 1,2,3 或 H+,Na+)")
            print("输入 'done' 结束加合离子输入")

            while True:
                adduct_input = input("加合离子: ").strip()
                if adduct_input.lower() == 'done':
                    break

                # 处理输入
                selections = [s.strip() for s in adduct_input.split(',')]
                for selection in selections:
                    try:
                        # 如果是数字，按编号选择
                        if selection.isdigit():
                            idx = int(selection) - 1
                            adduct_list = list(calculator.adduct_masses.keys())
                            if 0 <= idx < len(adduct_list):
                                adducts.append(adduct_list[idx])
                            else:
                                print(f"编号 {selection} 无效")
                        # 如果是名称，直接添加
                        elif selection in calculator.adduct_masses:
                            adducts.append(selection)
                        else:
                            print(f"未知的加合离子: {selection}")
                    except ValueError:
                        print(f"无效输入: {selection}")

        # 询问电荷
        try:
            charge = int(input("请输入电荷数 (默认0): ") or "0")
        except ValueError:
            charge = 0
            print("使用默认电荷数: 0")

        # 计算质量
        try:
            # 计算各种形式的质量
            neutral_mass = calculator.calculate_peptide_mass(sequence, modifications, charge=0, adducts=None)
            mh_plus_mass = calculator.calculate_mh_plus_mass(sequence, modifications)

            # 如果指定了加合离子，计算加合质量
            if adducts:
                adduct_mass = calculator.calculate_peptide_mass(sequence, modifications, charge=0, adducts=adducts)

            print(f"\n{'=' * 60}")
            print(f"多肽序列: {sequence} (长度: {len(sequence)})")

            if modifications:
                print(f"修饰: {modifications}")

                # 显示修饰详情
                print(f"修饰详情:")
                for pos, mod in modifications.items():
                    aa = sequence[pos - 1]
                    if isinstance(mod, list):
                        mod_sum = sum(mod)
                        print(f"  位置 {pos}({aa}): {mod} = +{mod_sum:.6f} Da")
                    else:
                        print(f"  位置 {pos}({aa}): +{mod:.6f} Da")

            if adducts:
                print(f"加合离子: {adducts}")

            print(f"{'-' * 60}")
            print(f"中性质量: {neutral_mass:.6f} Da")
            print(f"[M+H]+ 质量: {mh_plus_mass:.6f} Da")

            if adducts:
                adduct_str = '+'.join(adducts)
                print(f"[M+{adduct_str}] 质量: {adduct_mass:.6f} Da")

            # 显示电荷状态下的质量
            if charge != 0:
                charged_mass = calculator.calculate_peptide_mass(sequence, modifications, charge, adducts)
                print(f"[M+{charge}H]{charge}+ 质量: {charged_mass:.6f} Da")
                print(f"m/z (质荷比): {charged_mass / abs(charge):.6f}")

            print(f"{'=' * 60}\n")

        except Exception as e:
            print(f"计算错误: {e}\n")


# 示例：计算带104.0258修饰的肽段
def example_with_104_modification():
    calculator = PeptideMassCalculator()

    print("示例：计算带104.0258修饰的肽段")
    print("-" * 50)

    # 示例1：AVFAR不带修饰
    sequence = "AVFAR"
    print(f"\n1. 肽段 {sequence} 不带修饰:")
    neutral = calculator.calculate_peptide_mass(sequence)
    mh_plus = calculator.calculate_mh_plus_mass(sequence)
    print(f"   中性质量: {neutral:.6f} Da")
    print(f"   [M+H]+: {mh_plus:.6f} Da")

    # 示例2：带104.0258修饰的AVFAR（位置1）
    print(f"\n2. 肽段 {sequence} 带104.0258修饰（位置1）:")
    modifications = {1: 104.0258}
    neutral_mod = calculator.calculate_peptide_mass(sequence, modifications)
    mh_plus_mod = calculator.calculate_mh_plus_mass(sequence, modifications)
    print(f"   中性质量: {neutral_mod:.6f} Da")
    print(f"   [M+H]+: {mh_plus_mod:.6f} Da")

    # 示例3：多个位置修饰
    print(f"\n3. 肽段 {sequence} 带多个修饰:")
    modifications_multi = {
        1: 104.0258,  # 位置1修饰
        3: 15.99492,  # 位置3修饰（氧化）
    }
    neutral_multi = calculator.calculate_peptide_mass(sequence, modifications_multi)
    mh_plus_multi = calculator.calculate_mh_plus_mass(sequence, modifications_multi)
    print(f"   中性质量: {neutral_multi:.6f} Da")
    print(f"   [M+H]+: {mh_plus_multi:.6f} Da")

    # 示例4：同一位置多个修饰
    print(f"\n4. 肽段 {sequence} 位置1带多个修饰:")
    modifications_complex = {
        1: [104.0258, 15.99492],  # 位置1有两个修饰
    }
    neutral_complex = calculator.calculate_peptide_mass(sequence, modifications_complex)
    mh_plus_complex = calculator.calculate_mh_plus_mass(sequence, modifications_complex)
    print(f"   中性质量: {neutral_complex:.6f} Da")
    print(f"   [M+H]+: {mh_plus_complex:.6f} Da")

    print("-" * 50)


# 简单计算函数
def calculate_simple_peptide_mass(sequence, modifications=None):
    """简单计算多肽质量的函数"""
    calculator = PeptideMassCalculator()
    if modifications:
        return calculator.calculate_mh_plus_mass(sequence, modifications)
    else:
        return calculator.calculate_mh_plus_mass(sequence)


if __name__ == "__main__":
    # 首先运行示例
    example_with_104_modification()
    print("\n" + "=" * 60 + "\n")

    # 运行交互式程序
    main()