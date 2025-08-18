import re
import matplotlib.pyplot as plt


# 1. 文件处理函数（保持不变）
def read_rut_offset(file_path):
    """读取RUT文件的偏移量"""
    x_offset, y_offset = 0.0, 0.0
    with open(file_path, "r") as file:
        for line in file:
            if "(OFFSET-X:" in line:
                x_offset = float(re.search(r"[-+]?\d*\.\d+|\d+", line).group())
            elif "(OFFSET-Y:" in line:
                y_offset = float(re.search(r"[-+]?\d*\.\d+|\d+", line).group())
                break
    return x_offset, y_offset


def extract_rut_coords(file_path):
    """提取RUT文件的G代码坐标"""
    coords = []
    with open(file_path, "r") as file:
        for line in file:
            if line.startswith(("G00", "G01")):
                if match := re.search(r"X(-?\d+\.\d+)Y(-?\d+\.\d+)", line):
                    coords.append(tuple(map(float, match.groups())))
    return coords


# 2. 坐标处理类（关键修复）
class CoordinateProcessor:
    def __init__(self):
        self.coords = []
        self.raw_coords = []  # 新增：保存原始坐标

    def flip_y_axis(self):
        """Y轴镜像翻转（上下翻转）"""
        self.coords = [(x, -y) for x, y in self.raw_coords]  # 修复：Y取负

    def apply_offset(self, x_offset, y_offset):
        """应用坐标偏移（修复顺序）"""
        # 先应用偏移，后镜像
        self.raw_coords = [(x - x_offset, y - y_offset) for x, y in self.coords]

    def process_intersection(self):
        """处理交点（新增方法）"""
        # 文档流程：去掉首两个点和尾一个点 → 插入交点 → 闭合
        if len(self.coords) > 3:
            # 去掉首两个点和尾一个点
            self.coords = self.coords[2:-1]

            # 计算交点（简化示例，实际需实现calculate_intersection_point）
            last_point = self.coords[-1]
            first_point = self.coords[0]
            intersection = ((last_point[0] + first_point[0]) / 2,
                            (last_point[1] + first_point[1]) / 2)

            # 插入交点
            self.coords.append(intersection)

    def close_loop(self):
        """闭合坐标环（修复位置）"""
        if self.coords:
            self.coords.append(self.coords[0])


# 3. 主处理流程（关键修复）
def process_jig_files(rut_files, is_up_jig=False):
    """处理治具文件组"""
    processors = []
    for file in rut_files:
        # 读取数据和偏移量
        x_offset, y_offset = read_rut_offset(file)
        coords = extract_rut_coords(file)

        # 创建处理器
        processor = CoordinateProcessor()
        processor.coords = coords

        # 核心修复：正确的处理顺序

        processor.apply_offset(x_offset, y_offset)  # 1. 先加偏移
        processor.flip_y_axis()  # 2. 后镜像（所有治具都需要）
        processor.process_intersection()  # 3. 处理交点
        processor.close_loop()  # 4. 最后闭合

        processors.append(processor)
    return processors


# 4. 绘图函数（颜色修复）
def plot_jig(processors, pin_points=None, title="Jig Plot"):
    """绘制治具坐标图"""
    plt.figure(figsize=(12, 12))

    # 修复颜色对应关系
    colors = ['red', 'blue', 'green']  # 正确顺序：Upper=红, Middle=蓝, Bottom=绿
    labels = ['Upper Side', 'Middle Side', 'Bottom Side']

    # 绘制各层坐标
    for i, processor in enumerate(processors):
        if processor.coords:
            x, y = zip(*processor.coords)
            plt.plot(x, y, color=colors[i], label=labels[i], linewidth=2.5)

    # 绘制Pin点
    if pin_points:
        x = [p.x for p in pin_points]
        y = [p.y for p in pin_points]
        plt.scatter(x, y, color='black', s=8, label='Pin Points')

    # 图表装饰
    plt.title(title, fontsize=14)
    plt.xlabel("X Coordinate", fontsize=12)
    plt.ylabel("Y Coordinate", fontsize=12)
    plt.legend(loc='upper right')
    plt.grid(True, alpha=0.3)
    plt.axis('equal')
    plt.tight_layout()
    plt.show()


# 5. 主执行程序（保持不变）
if __name__ == "__main__":
    # 文件配置
    UP_JIG_FILES = ["doc/G8360-TEST-TOP-JIGUNIT1.rut", "doc/G8360-TEST-TOP-JIGUNIT2.rut"]
    DOWN_JIG_FILES = ["doc/G8360-TEST-BOT-JIGUNIT1.rut", "doc/G8360-TEST-BOT-JIGUNIT2.rut",
                      "doc/G8360-TEST-BOT-JIGUNIT3.rut"]
    ADR_FILE = "doc/G8360-TEST.ADR"

    # 处理治具
    up_processors = process_jig_files(UP_JIG_FILES)
    down_processors = process_jig_files(DOWN_JIG_FILES)


    # 读取Pin点（示例）
    class PinPoint:
        def __init__(self, x, y):
            self.x = x
            self.y = y


    # 实际应用时应替换为真实ADR解析
    dummy_pins = [PinPoint(0, 0), PinPoint(100, 100)]

    # 生成图像
    plot_jig(up_processors, title="Up Jig Coordinates")
    plot_jig(down_processors, pin_points=dummy_pins, title="Down Jig Coordinates")