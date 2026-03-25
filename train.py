import warnings
warnings.filterwarnings('ignore')
from ultralytics import YOLO

model = YOLO(r'yolo11-BiFPN.yaml') # 续训 yaml 文件的地方改为 lats.pt 的地址，需要注意的是如果你设置训练 200 轮次模型训练了 200 轮次是没有办法进行续训的.
    # 如何切换模型版本，上面的 ymal 文件可以改为 yolov11s.yaml 就是使用的 v11s,
    # 类似某个改进的 yaml 文件名称为 yolov11-XXX.yaml 那么如果想使用其它版本就把上面的名称改为 yolov11l-XXX.yaml 即可（改的是上面 YOLO 中间的名字不是配置文件的）！
# model.load('yolov11n.pt')
# 是否加载预训练权重，科研不建议大家加载否则很难提升精度

# ========== 钢材表面缺陷检测 优化配置 ==========
# 针对 NEU-DET 数据集特点：
# 1. 缺陷目标较小 → 提高 cls 损失增益
# 2. 缺陷方向有物理意义 → 关闭旋转和上下翻转
# 3. 六类缺陷 → 多分类检测
# ========== 超参数说明 ==========
# - batch: 原为 4，增大到 16 稳定 BN 层，提升精度
# - close_mosaic: 原为 0，改为 10 最后 10 轮关闭 mosaic 稳定收敛
# - cache: 原为 False，开启缓存加速训练
# - workers: 原为 0，改为 4 利用多核加载数据
# - lr0/lrf: SGD 推荐初始学习率 0.01，最终学习率=lr0*lrf
# - cls: 原默认 0.5，提高到 1.0 增强分类能力（缺陷分类重要）
# - degrees/flipud: 设为 0 不旋转不上下翻转（缺陷方向有物理意义）

model.train(data=r"/root/autodl-tmp/NEU-DET",
            # ========== 基础设置 ==========
            task='detect',
            imgsz=640,
            epochs=200,
            patience=50,         # 早停轮次
            batch=16,            # 原为 4，增大到 16 稳定 BN 层
            single_cls=False,
            # ========== 数据加载 ==========
            cache=True,          # 原为 False，开启缓存加速训练
            workers=4,           # 原为 0，数据加载线程数
            device='0',
            # ========== 优化器 ==========
            optimizer='SGD',
            lr0=0.01,            # 初始学习率 (SGD 推荐 0.01)
            lrf=0.01,            # 最终学习率 (lr0 * lrf)
            cos_lr=False,        # 余弦学习率调度
            warmup_epochs=3.0,   # 热身轮次
            warmup_momentum=0.8, # 热身动量
            momentum=0.937,      # SGD 动量
            weight_decay=0.0005, # 权重衰减
            # ========== 损失函数增益 ==========
            box=7.5,             # 框损失增益
            cls=1.0,             # 原默认 0.5，提高分类损失（缺陷分类重要）
            dfl=1.5,             # DFL 损失增益
            label_smoothing=0.0, # 标签平滑
            # ========== 数据增强 ==========
            degrees=0.0,         # 不旋转（缺陷方向有物理意义）
            translate=0.1,       # 平移
            scale=0.5,           # 缩放
            shear=0.0,           # 剪切
            flipud=0.0,          # 不上下翻转
            fliplr=0.5,          # 左右翻转
            mosaic=1.0,          # Mosaic 增强
            close_mosaic=10,     # 原为 0，最后 10 轮关闭 mosaic
            # ========== 其他 ==========
            amp=True,            # 混合精度训练
            # resume=,           # 续训的话这里填写 True
            # amp=False,         # 如果出现训练损失为 Nan 可以关闭 amp
            project='runs/train',
            name='exp',
)
