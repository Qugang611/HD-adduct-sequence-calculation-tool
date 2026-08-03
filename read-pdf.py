import os
import sys
import csv
import re
import warnings
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import argparse

# 尝试导入所需的库
try:
    import pdfplumber

    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False
    print("警告: pdfplumber 库未安装，表格提取功能将不可用")

try:
    import PyPDF2

    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False
    print("警告: PyPDF2 库未安装，基本文本提取功能将不可用")

try:
    import pytesseract
    from PIL import Image

    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    print("警告: pytesseract 或 PIL 库未安装，OCR功能将不可用")

try:
    import pdf2image

    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False
    print("警告: pdf2image 库未安装，OCR功能将不可用")

try:
    import camelot

    CAMELOT_AVAILABLE = True
except ImportError:
    CAMELOT_AVAILABLE = False
    print("警告: camelot 库未安装，高级表格提取功能将不可用")


class PDFType(Enum):
    """PDF类型枚举"""
    TEXT = "text"  # 文本型PDF
    SCANNED = "scanned"  # 扫描型PDF
    TABLE = "table"  # 表格型PDF
    UNKNOWN = "unknown"  # 未知类型


@dataclass
class PDFPageInfo:
    """PDF页面信息"""
    page_num: int
    text: str
    has_table: bool
    has_image: bool
    width: float
    height: float


class PDFToCSVConverter:
    """PDF转CSV转换器"""

    def __init__(self, pdf_path: str, output_path: Optional[str] = None):
        """
        初始化转换器

        参数:
            pdf_path: PDF文件路径
            output_path: 输出CSV文件路径（可选）
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")

        self.pdf_path = pdf_path
        self.pdf_name = os.path.basename(pdf_path)

        if output_path:
            self.output_path = output_path
        else:
            # 默认输出路径：同目录下同名CSV文件
            base_name = os.path.splitext(self.pdf_name)[0]
            self.output_path = os.path.join(os.path.dirname(pdf_path), f"{base_name}.csv")

        # 检测PDF类型
        self.pdf_type = self._detect_pdf_type()

        # 页面信息
        self.pages_info: List[PDFPageInfo] = []

    def _detect_pdf_type(self) -> PDFType:
        """
        检测PDF文件类型

        返回:
            PDF类型
        """
        try:
            if not PYPDF2_AVAILABLE:
                return PDFType.UNKNOWN

            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                if len(pdf_reader.pages) == 0:
                    return PDFType.UNKNOWN

                # 检查第一页
                first_page = pdf_reader.pages[0]
                text = first_page.extract_text()

                # 如果没有文本或文本很少，可能是扫描件
                if not text or len(text.strip()) < 50:
                    return PDFType.SCANNED

                # 检查是否有表格特征
                if self._has_table_features(text):
                    return PDFType.TABLE

                return PDFType.TEXT

        except Exception as e:
            print(f"检测PDF类型时出错: {e}")
            return PDFType.UNKNOWN

    def _has_table_features(self, text: str) -> bool:
        """
        检查文本中是否有表格特征

        参数:
            text: 提取的文本

        返回:
            是否有表格特征
        """
        # 表格特征：有多个空格分隔的列，有制表符，有对齐的文本
        lines = text.split('\n')
        tab_count = 0
        space_column_count = 0

        for line in lines:
            # 统计制表符
            tab_count += line.count('\t')

            # 检查是否有多个连续空格（可能是列分隔）
            if re.search(r'\s{3,}', line):
                space_column_count += 1

        # 如果有制表符或有多行有多个空格，可能是表格
        return tab_count > 0 or space_column_count > len(lines) * 0.3

    def extract_with_pypdf2(self) -> List[str]:
        """
        使用PyPDF2提取文本

        返回:
            每页文本的列表
        """
        if not PYPDF2_AVAILABLE:
            print("错误: PyPDF2 不可用")
            return []

        pages_text = []

        try:
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                num_pages = len(pdf_reader.pages)

                print(f"使用PyPDF2提取文本，共 {num_pages} 页...")

                for page_num in range(num_pages):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    pages_text.append(text)

                    # 更新页面信息
                    page_info = PDFPageInfo(
                        page_num=page_num + 1,
                        text=text,
                        has_table=False,  # PyPDF2无法检测表格
                        has_image=False,  # PyPDF2无法检测图像
                        width=0,
                        height=0
                    )
                    self.pages_info.append(page_info)

                    # 显示进度
                    if (page_num + 1) % 10 == 0 or (page_num + 1) == num_pages:
                        print(f"  已处理 {page_num + 1}/{num_pages} 页")

                return pages_text

        except Exception as e:
            print(f"使用PyPDF2提取文本时出错: {e}")
            return []

    def extract_with_pdfplumber(self) -> List[str]:
        """
        使用pdfplumber提取文本和表格

        返回:
            每页文本的列表
        """
        if not PDFPLUMBER_AVAILABLE:
            print("错误: pdfplumber 不可用")
            return []

        pages_text = []

        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                num_pages = len(pdf.pages)

                print(f"使用pdfplumber提取内容，共 {num_pages} 页...")

                for page_num, page in enumerate(pdf.pages):
                    # 提取文本
                    text = page.extract_text() or ""

                    # 尝试提取表格
                    tables = page.extract_tables()
                    has_table = len(tables) > 0

                    # 如果有表格，将表格数据添加到文本中
                    if has_table:
                        for table_num, table in enumerate(tables):
                            text += f"\n\n表格 {table_num + 1}:\n"
                            for row in table:
                                # 过滤None值并用逗号连接
                                row_text = [str(cell) if cell is not None else "" for cell in row]
                                text += ",".join(row_text) + "\n"

                    pages_text.append(text)

                    # 更新页面信息
                    page_info = PDFPageInfo(
                        page_num=page_num + 1,
                        text=text,
                        has_table=has_table,
                        has_image=len(page.images) > 0,
                        width=page.width,
                        height=page.height
                    )
                    self.pages_info.append(page_info)

                    # 显示进度
                    if (page_num + 1) % 10 == 0 or (page_num + 1) == num_pages:
                        print(f"  已处理 {page_num + 1}/{num_pages} 页")

                return pages_text

        except Exception as e:
            print(f"使用pdfplumber提取内容时出错: {e}")
            return []

    def extract_with_ocr(self) -> List[str]:
        """
        使用OCR提取扫描件中的文本

        返回:
            每页文本的列表
        """
        if not TESSERACT_AVAILABLE or not PDF2IMAGE_AVAILABLE:
            print("错误: OCR所需库不可用")
            return []

        pages_text = []

        try:
            # 将PDF转换为图像
            print("将PDF转换为图像...")
            images = pdf2image.convert_from_path(self.pdf_path)
            num_pages = len(images)

            print(f"使用OCR提取文本，共 {num_pages} 页...")

            for page_num, image in enumerate(images):
                # 使用OCR提取文本
                text = pytesseract.image_to_string(image)
                pages_text.append(text)

                # 更新页面信息
                page_info = PDFPageInfo(
                    page_num=page_num + 1,
                    text=text,
                    has_table=False,
                    has_image=True,
                    width=image.width,
                    height=image.height
                )
                self.pages_info.append(page_info)

                # 显示进度
                if (page_num + 1) % 5 == 0 or (page_num + 1) == num_pages:
                    print(f"  已处理 {page_num + 1}/{num_pages} 页")

            return pages_text

        except Exception as e:
            print(f"使用OCR提取文本时出错: {e}")
            return []

    def extract_tables_with_camelot(self) -> List[List[List[str]]]:
        """
        使用camelot提取表格

        返回:
            表格数据的列表
        """
        if not CAMELOT_AVAILABLE:
            print("错误: camelot 不可用")
            return []

        try:
            print("使用camelot提取表格...")

            # 尝试使用stream方法（基于空白分隔）
            tables = camelot.read_pdf(self.pdf_path, pages='all', flavor='stream')

            if len(tables) == 0:
                # 尝试使用lattice方法（基于线分隔）
                print("stream方法未找到表格，尝试lattice方法...")
                tables = camelot.read_pdf(self.pdf_path, pages='all', flavor='lattice')

            print(f"找到 {len(tables)} 个表格")

            # 提取表格数据
            table_data = []
            for i, table in enumerate(tables):
                print(f"  表格 {i + 1}: {table.shape[0]} 行, {table.shape[1]} 列")
                table_data.append(table.df.values.tolist())

            return table_data

        except Exception as e:
            print(f"使用camelot提取表格时出错: {e}")
            return []

    def clean_text(self, text: str) -> str:
        """
        清理文本

        参数:
            text: 原始文本

        返回:
            清理后的文本
        """
        # 移除多余的空格和换行
        text = re.sub(r'\s+', ' ', text)

        # 移除特殊字符，但保留常用的标点符号
        text = re.sub(r'[^\w\s.,;:!?()\-&@#$%/*+=\[\]{}|<>]', '', text)

        # 标准化换行符
        text = text.replace('\r\n', '\n').replace('\r', '\n')

        return text.strip()

    def parse_text_to_rows(self, text: str) -> List[List[str]]:
        """
        将文本解析为CSV行

        参数:
            text: 文本内容

        返回:
            CSV行列表
        """
        lines = text.split('\n')
        rows = []

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 尝试按逗号分割（如果看起来是CSV格式）
            if ',' in line and line.count(',') > 1:
                # 处理可能包含逗号的字段
                row = []
                in_quotes = False
                field = ''

                for char in line:
                    if char == '"':
                        in_quotes = not in_quotes
                    elif char == ',' and not in_quotes:
                        row.append(field.strip())
                        field = ''
                    else:
                        field += char

                # 添加最后一个字段
                row.append(field.strip())
                rows.append(row)

            # 尝试按制表符分割
            elif '\t' in line:
                rows.append([cell.strip() for cell in line.split('\t')])

            # 尝试按多个空格分割（表格特征）
            elif re.search(r'\s{3,}', line):
                parts = re.split(r'\s{3,}', line)
                rows.append([part.strip() for part in parts])

            # 否则，将整行作为一个字段
            else:
                rows.append([line])

        return rows

    def save_to_csv(self, data: List[List[str]], mode: str = 'w'):
        """
        将数据保存到CSV文件

        参数:
            data: 数据行列表
            mode: 写入模式 ('w' 覆盖, 'a' 追加)
        """
        if not data:
            print("警告: 没有数据可保存")
            return

        try:
            with open(self.output_path, mode, newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerows(data)

            print(f"数据已保存到: {self.output_path}")

        except Exception as e:
            print(f"保存CSV文件时出错: {e}")

    def convert(self, method: str = 'auto', ocr_if_scanned: bool = True):
        """
        转换PDF为CSV

        参数:
            method: 提取方法 ('auto', 'pypdf2', 'pdfplumber', 'ocr', 'camelot')
            ocr_if_scanned: 如果是扫描件，是否使用OCR
        """
        print(f"开始转换: {self.pdf_name}")
        print(f"PDF类型: {self.pdf_type.value}")
        print(f"输出文件: {self.output_path}")
        print("-" * 50)

        all_rows = []

        # 根据方法选择提取方式
        if method == 'auto':
            if self.pdf_type == PDFType.SCANNED and ocr_if_scanned:
                if TESSERACT_AVAILABLE and PDF2IMAGE_AVAILABLE:
                    print("检测到扫描件，使用OCR提取...")
                    pages_text = self.extract_with_ocr()
                else:
                    print("警告: OCR库不可用，尝试使用PyPDF2...")
                    pages_text = self.extract_with_pypdf2()

            elif self.pdf_type == PDFType.TABLE:
                if PDFPLUMBER_AVAILABLE:
                    print("检测到表格型PDF，使用pdfplumber提取...")
                    pages_text = self.extract_with_pdfplumber()
                else:
                    print("警告: pdfplumber不可用，使用PyPDF2...")
                    pages_text = self.extract_with_pypdf2()

            else:  # TEXT 或 UNKNOWN
                if PDFPLUMBER_AVAILABLE:
                    print("使用pdfplumber提取...")
                    pages_text = self.extract_with_pdfplumber()
                elif PYPDF2_AVAILABLE:
                    print("使用PyPDF2提取...")
                    pages_text = self.extract_with_pypdf2()
                else:
                    print("错误: 没有可用的PDF提取库")
                    return

        elif method == 'pypdf2':
            if not PYPDF2_AVAILABLE:
                print("错误: PyPDF2 不可用")
                return
            pages_text = self.extract_with_pypdf2()

        elif method == 'pdfplumber':
            if not PDFPLUMBER_AVAILABLE:
                print("错误: pdfplumber 不可用")
                return
            pages_text = self.extract_with_pdfplumber()

        elif method == 'ocr':
            if not TESSERACT_AVAILABLE or not PDF2IMAGE_AVAILABLE:
                print("错误: OCR所需库不可用")
                return
            pages_text = self.extract_with_ocr()

        elif method == 'camelot':
            if not CAMELOT_AVAILABLE:
                print("错误: camelot 不可用")
                return

            # camelot专门提取表格
            table_data = self.extract_tables_with_camelot()

            if table_data:
                # 将表格数据写入CSV
                for table in table_data:
                    all_rows.extend(table)

                self.save_to_csv(all_rows)
                return
            else:
                print("camelot未找到表格，尝试其他方法...")
                return self.convert(method='auto', ocr_if_scanned=ocr_if_scanned)

        else:
            print(f"错误: 未知的方法: {method}")
            return

        # 处理提取的文本
        if not pages_text:
            print("错误: 未能提取任何内容")
            return

        # 解析文本为CSV行
        print("\n解析文本为CSV格式...")
        for page_num, page_text in enumerate(pages_text):
            # 清理文本
            cleaned_text = self.clean_text(page_text)

            # 跳过空页面
            if not cleaned_text:
                continue

            # 解析为行
            rows = self.parse_text_to_rows(cleaned_text)

            # 添加页面分隔标记（可选）
            if len(pages_text) > 1 and rows:
                all_rows.append([f"--- 第 {page_num + 1} 页 ---"])
                all_rows.extend(rows)
                if page_num < len(pages_text) - 1:
                    all_rows.append([])  # 添加空行分隔
            else:
                all_rows.extend(rows)

        # 保存到CSV
        if all_rows:
            self.save_to_csv(all_rows)

            # 显示摘要信息
            print(f"\n转换完成!")
            print(f"  总页数: {len(self.pages_info)}")
            print(f"  总行数: {len(all_rows)}")
            print(f"  有表格的页面: {sum(1 for p in self.pages_info if p.has_table)}")
            print(f"  有图像的页面: {sum(1 for p in self.pages_info if p.has_image)}")
        else:
            print("错误: 没有生成任何数据")

    def preview(self, num_pages: int = 3):
        """
        预览PDF内容

        参数:
            num_pages: 预览的页数
        """
        print(f"PDF文件预览: {self.pdf_name}")
        print(f"文件大小: {os.path.getsize(self.pdf_path) / 1024:.2f} KB")
        print(f"检测类型: {self.pdf_type.value}")
        print("-" * 50)

        if not PYPDF2_AVAILABLE:
            print("错误: PyPDF2 不可用，无法预览")
            return

        try:
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)

                print(f"总页数: {total_pages}")
                print(f"预览前 {min(num_pages, total_pages)} 页:")
                print("-" * 50)

                for page_num in range(min(num_pages, total_pages)):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()

                    # 显示前500个字符
                    preview_text = text[:500].replace('\n', ' ')
                    if len(text) > 500:
                        preview_text += "..."

                    print(f"第 {page_num + 1} 页:")
                    print(preview_text)
                    print("-" * 30)

                # 检查是否有加密
                if pdf_reader.is_encrypted:
                    print("警告: PDF文件已加密，可能无法正确提取内容")

        except Exception as e:
            print(f"预览PDF时出错: {e}")


def install_dependencies():
    """安装所需依赖"""
    print("安装PDF转CSV所需的Python库...")
    print("=" * 50)

    dependencies = [
        ("PyPDF2", "pypdf2", "基本PDF文本提取"),
        ("pdfplumber", "pdfplumber", "高级PDF文本和表格提取"),
        ("pytesseract", "pytesseract", "OCR文本识别"),
        ("Pillow", "pillow", "图像处理"),
        ("pdf2image", "pdf2image", "PDF转图像"),
        ("camelot-py[cv]", "camelot", "高级表格提取"),
    ]

    import subprocess
    import sys

    for display_name, package_name, description in dependencies:
        print(f"\n安装 {display_name} ({description})...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
            print(f"  ✓ {display_name} 安装成功")
        except subprocess.CalledProcessError:
            print(f"  ✗ {display_name} 安装失败")

    print("\n" + "=" * 50)
    print("安装完成！")

    # 额外提示
    print("\n注意: 对于camelot，您可能需要安装Ghostscript:")
    print("  Windows: 下载并安装 Ghostscript (https://ghostscript.com/releases/gsdnld.html)")
    print("  macOS: brew install ghostscript")
    print("  Linux: sudo apt-get install ghostscript")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='将PDF文件转换为CSV格式')
    parser.add_argument('pdf_file', nargs='?', help='PDF文件路径')
    parser.add_argument('-o', '--output', help='输出CSV文件路径')
    parser.add_argument('-m', '--method', choices=['auto', 'pypdf2', 'pdfplumber', 'ocr', 'camelot'],
                        default='auto', help='提取方法 (默认: auto)')
    parser.add_argument('--no-ocr', action='store_true', help='禁用OCR，即使对于扫描件')
    parser.add_argument('-p', '--preview', action='store_true', help='预览PDF内容而不转换')
    parser.add_argument('--install', action='store_true', help='安装所需依赖')
    parser.add_argument('--pages', type=int, default=3, help='预览页数 (默认: 3)')

    args = parser.parse_args()

    # 安装依赖
    if args.install:
        install_dependencies()
        return

    # 检查PDF文件
    if not args.pdf_file:
        print("错误: 请指定PDF文件路径")
        print("\n用法示例:")
        print("  python pdf_to_csv.py document.pdf")
        print("  python pdf_to_csv.py document.pdf -o output.csv")
        print("  python pdf_to_csv.py document.pdf --preview")
        print("  python pdf_to_csv.py --install  # 安装依赖")
        return

    # 检查文件是否存在
    if not os.path.exists(args.pdf_file):
        print(f"错误: 文件不存在: {args.pdf_file}")
        return

    # 创建转换器
    try:
        converter = PDFToCSVConverter(args.pdf_file, args.output)

        # 预览模式
        if args.preview:
            converter.preview(args.pages)
            return

        # 转换模式
        print("=" * 50)
        converter.convert(method=args.method, ocr_if_scanned=not args.no_ocr)
        print("=" * 50)

    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # 忽略警告
    warnings.filterwarnings("ignore")

    # 运行主函数
    main()