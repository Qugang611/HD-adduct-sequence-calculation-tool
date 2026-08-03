# 给定的氨基酸序列
amino_acid_sequence = "MSPQTETKASVGFKAGVKDYKLTYYTPEYETLDTDILAAFRVSPQPGVPPEEAGAAVAAESSTGTWTTVWTDGLTNLDRYKGRCYHIEPVAGEENQYICYVAYPLDLFEEGSVTNMFTSIVGNVFGFKALRALRLEDLRIPVAYVKTFQGPPHGIQVERDKLNKYGRPLLGCTIKPKLGLSAKNYGRAVYECLRGGLDFTKDDENVNSQPFMRWRDRFLFCAEALYKAQAETGEIKGHYLNATAGTCEDMMKRAVFARELGVPIVMHDYLTGGFTANTTLSHYCRDNGLLLHIHRAMHAVIDRQKNHGMHFRVLAKALRLSGGDHIHSGTVVGKLEGERDITLGFVDLLRDDYTEKDRSRGIYFTQSWVSTPGVLPVASGGIHVWHMPALTEIFGDDSVLQFGGGTLGHPWGNAPGAVANRVALEACVQARNEGRDLAREGNTIIREATKWSPELAAACEVWKEIKFEFPAMDTV"

# 定义氨基酸位置列表
positions = [
    10, 14, 18, 19, 30, 43, 45, 51, 52, 67, 115, 144, 147, 149,
    150, 153, 154, 156, 158, 172, 173, 175, 178, 182, 183, 191,
    192, 205, 206, 221, 229, 231, 232, 234, 235, 236, 247, 258,
    259, 267, 268, 280, 281, 283, 284, 285, 286, 287, 292, 294,
    295, 298, 302, 303, 306, 307, 310, 312, 316, 321, 324, 325,
    326, 327, 328, 330, 334, 336, 340, 342, 347, 350, 351, 352,
    353, 354, 355, 356, 357, 358, 360, 363, 379, 383, 385, 386,
    387, 391, 409, 425, 427, 429, 431, 432, 433, 440, 443, 446,
    459, 463, 468, 469, 473, 474
]


# 定义生成邻近序列的函数
def generate_neighboring_sequences(seq, pos):
    neighbors = []
    length = len(seq)

    # 提取氨基酸周围的氨基酸，并生成邻近序列
    for offset in range(-3, 1):  # 生成3, 2, 1 左右邻近序列
        index = pos + offset
        if index >= 0 and index < length:
            left = max(0, index - 3)  # 当前氨基酸左边的极限
            right = min(length, index + 4)  # 当前氨基酸右边的极限
            neighbors.append(seq[left:right])

    return neighbors


# 处理并输出结果
results = []

for position in positions:
    index = position - 1  # 将位置转换为零索引
    current_neigh_seq = generate_neighboring_sequences(amino_acid_sequence, index)
    results.extend(current_neigh_seq)

# 打印最终的结果
for result in results:
    print(result)
