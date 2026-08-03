seq = "MASSVLSSAAVATVSRTPAQASMVAPFTGLKSTVGFPATKKNDDDDITSLASNGGRVQCMKVWPTQNMKRYETLSYLPPLTTDQLARQVDYLLNNKWVPCLEFETDHGFVYREHHNSPGYYDGRYWTMWKLPMFGCTDPAQVLNELEECKKEYPNAFIRIIGFDSNRQVQCVSFIAYKPAGY"
len_seq = len(seq)

# 正确构造 positions 列表，每个元组为 (序号, 氨基酸单字母, 位置)
positions = [
    (1, 'S', 15),
    (2, 'T', 17),
    (3, 'S', 21),
    (4, 'T', 28),
    (5, 'S', 32),
    (6, 'K', 40),
    (7, 'N', 53),
    (8, 'K', 61),
    (9, 'S', 75),
    (10, 'T', 81),
    (11, 'Y', 91),
    (12, 'N', 94),
    (13, 'K', 96),
    (14, 'C', 100),
    (15, 'D', 106),
    (16, 'H', 114),
    (17, 'H', 115),
    (18, 'Y', 125),
    (19, 'K', 130),
    (20, 'C', 149),
    (21, 'D', 164),
    (22, 'S', 165),
    (23, 'R', 167),
    (24, 'Y', 177),
    (25, 'Y', 182)
]

def get_context(pos, left, right):
    """
    获取以 pos 为中心的上下文序列（位置从1开始）。
    返回的序列包括从左边 left 个到右边 right 个（包含自身）。
    若超出边界则自动截断。
    """
    start = pos - left - 1  # 转换为0-based索引，并左移left个（包含自身）
    end = pos + right
    if start < 0:
        start = 0
    if end > len_seq:
        end = len_seq
    return seq[start:end]

results = []
for idx, aa, pos in positions:
    if pos > len_seq:
        contexts = [''] * 10
    else:
        contexts = [
            get_context(pos, 3, 0),  # 左边3个 + 自身
            get_context(pos, 2, 1),  # 左边2个 + 自身 + 右边1个
            get_context(pos, 1, 2),  # 左边1个 + 自身 + 右边2个
            get_context(pos, 0, 3),  # 自身 + 右边3个
            get_context(pos, 2, 0),  # 左边2个 + 自身
            get_context(pos, 1, 1),  # 左边1个 + 自身 + 右边1个
            get_context(pos, 0, 2),  # 自身 + 右边2个
            get_context(pos, 1, 0),  # 左边1个 + 自身
            get_context(pos, 0, 1),  # 自身 + 右边1个
            get_context(pos, 0, 0),  # 仅自身
        ]
    results.append((idx, aa, pos, contexts))

# 输出表头（各列含义见上方注释）
print("Idx\tAA\tPos\tleft3\tleft2_right1\tleft1_right2\tright3\tleft2\tleft1_right1\tright2\tleft1\tright1\tself")
for idx, aa, pos, contexts in results:
    print(f"{idx}\t{aa}\t{pos}\t{contexts[0]}\t{contexts[1]}\t{contexts[2]}\t{contexts[3]}\t{contexts[4]}\t{contexts[5]}\t{contexts[6]}\t{contexts[7]}\t{contexts[8]}\t{contexts[9]}")