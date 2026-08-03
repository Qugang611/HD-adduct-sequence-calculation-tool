seq = "MSPQTETKASVGFKAGVKDYKLTYYTPEYETLDTDILAAFRVSPQPGVPPEEAGAAVAAESSTGTWTTVWTDGLTNLDRYKGRCYHIEPVAGEENQYICYVAYPLDLFEEGSVTNMFTSIVGNVFGFKALRALRLEDLRIPVAYVKTFQGPPHGIQVERDKLNKYGRPLLGCTIKPKLGLSAKNYGRAVYECLRGGLDFTKDDENVNSQPFMRWRDRFLFCAEALYKAQAETGEIKGHYLNATAGTCEDMMKRAVFARELGVPIVMHDYLTGGFTANTTLSHYCRDNGLLLHIHRAMHAVIDRQKNHGMHFRVLAKALRLSGGDHIHSGTVVGKLEGERDITLGFVDLLRDDYTEKDRSRGIYFTQSWVSTPGVLPVASGGIHVWHMPALTEIFGDDSVLQFGGGTLGHPWGNAPGAVANRVALEACVQARNEGRDLAREGNTIIREATKWSPELAAACEVWKEIKFEFPAMDTV"
len_seq = len(seq)

# 正确构造 positions 列表，每个元组为 (序号, 氨基酸单字母, 位置)
positions = [
    (1, 'N', 287),
    (2, 'K', 14),
    (3, 'K', 18),
    (4, 'Y', 29),
    (5, 'S', 43),
    (6, 'E', 51),
    (7, 'S', 61),
    (8, 'T', 67),
    (9, 'W', 70),
    (10, 'T', 114),
    (11, 'D', 137),
    (12, 'R', 139),
    (13, 'Y', 144),
    (14, 'H', 153),
    (15, 'E', 158),
    (16, 'K', 161),
    (17, 'C', 172),
    (18, 'C', 191),
    (19, 'T', 200),
    (20, 'K', 201),
    (21, 'D', 216),
    (22, 'C', 221),
    (23, 'Y', 226),
    (24, 'K', 236),
    (25, 'Y', 239),
    (26, 'C', 247),
    (27, 'K', 252),
    (28, 'R', 253),
    (29, 'R', 258),
    (30, 'H', 267),
    (31, 'S', 281),
    (32, 'H', 292),
    (33, 'H', 298),
    (34, 'D', 302),
    (35, 'R', 303),
    (36, 'H', 307),
    (37, 'H', 310),
    (38, 'S', 328),
    (39, 'T', 330),
    (40, 'E', 336),
    (41, 'E', 338),
    (42, 'D', 340),
    (43, 'Y', 353),
    (44, 'W', 368),
    (45, 'H', 383),
    (46, 'T', 391),
    (47, 'S', 398),
    (48, 'E', 425),
    (49, 'E', 440),
    (50, 'R', 446),
    (51, 'C', 459),
    (52, 'D', 473),
    (53, 'T', 474)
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