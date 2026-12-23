# -*- coding: utf-8 -*-
"""雾雨中古铺子 2.0：本地相机进销存、照片、二维码、退货、合伙分账和月报。"""
import csv, os, shutil, sqlite3, sys, zipfile
from pathlib import Path
from datetime import date, datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from source_radar import SourceRadarTab

APP_NAME = "雾雨中古铺子 2.2"
CUTOFF = "2026-09-11"
DB_NAME = "camera_inventory.db"

# 常用机型模板：品牌、机型、类型、默认镜头、可选镜头
CAMERA_PRESETS = [
  [
    "Canon",
    "AE-1",
    "35mm 单反",
    "FD 50mm f/1.8",
    [
      "机身单机",
      "FD 50mm f/1.8",
      "FD 50mm f/1.4",
      "FD 35mm f/2",
      "FD 28mm f/2.8"
    ]
  ],
  [
    "Canon",
    "AE-1 Program",
    "35mm 单反",
    "FD 50mm f/1.8",
    [
      "机身单机",
      "FD 50mm f/1.8",
      "FD 50mm f/1.4",
      "FD 35mm f/2"
    ]
  ],
  [
    "Canon",
    "A-1",
    "35mm 单反",
    "FD 50mm f/1.4",
    [
      "机身单机",
      "FD 50mm f/1.4",
      "FD 50mm f/1.8",
      "FD 35mm f/2"
    ]
  ],
  [
    "Canon",
    "F-1 / New F-1",
    "35mm 单反",
    "FD 50mm f/1.4",
    [
      "机身单机",
      "FD 50mm f/1.4",
      "FD 50mm f/1.8"
    ]
  ],
  [
    "Nikon",
    "FM2",
    "35mm 单反",
    "AI 50mm f/1.8",
    [
      "机身单机",
      "AI 50mm f/1.8",
      "AI 50mm f/1.4",
      "AI 35mm f/2",
      "AI 28mm f/2.8",
      "AI 105mm f/2.5"
    ]
  ],
  [
    "Nikon",
    "FE2",
    "35mm 单反",
    "AI 50mm f/1.8",
    [
      "机身单机",
      "AI 50mm f/1.8",
      "AI 50mm f/1.4",
      "AI 35mm f/2",
      "AI 28mm f/2.8",
      "AI 105mm f/2.5"
    ]
  ],
  [
    "Nikon",
    "FM",
    "35mm 单反",
    "AI 50mm f/1.8",
    [
      "机身单机",
      "AI 50mm f/1.8",
      "AI 50mm f/1.4",
      "AI 35mm f/2",
      "AI 28mm f/2.8"
    ]
  ],
  [
    "Nikon",
    "F3",
    "35mm 单反",
    "AI 50mm f/1.8",
    [
      "机身单机",
      "AI 50mm f/1.8",
      "AI 50mm f/1.4",
      "AI 35mm f/2",
      "AI 28mm f/2.8",
      "AI 105mm f/2.5"
    ]
  ],
  [
    "Nikon",
    "F2",
    "35mm 单反",
    "AI 50mm f/1.4",
    [
      "机身单机",
      "AI 50mm f/1.4",
      "AI 50mm f/1.8",
      "AI 35mm f/2",
      "AI 105mm f/2.5"
    ]
  ],
  [
    "Nikon",
    "F4",
    "35mm 自动对焦单反",
    "AF Nikkor 50mm f/1.8",
    [
      "机身单机",
      "AF 50mm f/1.8",
      "AF 50mm f/1.4",
      "AF 35mm f/2"
    ]
  ],
  [
    "Nikon",
    "F5",
    "35mm 自动对焦单反",
    "AF Nikkor 50mm f/1.8",
    [
      "机身单机",
      "AF 50mm f/1.8",
      "AF 50mm f/1.4",
      "AF 35mm f/2"
    ]
  ],
  [
    "Pentax",
    "K1000",
    "35mm 单反",
    "SMC 50mm f/1.7",
    [
      "机身单机",
      "SMC 50mm f/1.7",
      "SMC 50mm f/1.4",
      "SMC 28mm f/2.8"
    ]
  ],
  [
    "Pentax",
    "MX",
    "35mm 单反",
    "SMC 50mm f/1.7",
    [
      "机身单机",
      "SMC 50mm f/1.7",
      "SMC 50mm f/1.4",
      "SMC 28mm f/2.8"
    ]
  ],
  [
    "Pentax",
    "ME Super",
    "35mm 单反",
    "SMC 50mm f/1.7",
    [
      "机身单机",
      "SMC 50mm f/1.7",
      "SMC 50mm f/1.4",
      "SMC 28mm f/2.8"
    ]
  ],
  [
    "Pentax",
    "LX",
    "35mm 单反",
    "SMC 50mm f/1.4",
    [
      "机身单机",
      "SMC 50mm f/1.4",
      "SMC 50mm f/1.7",
      "SMC 28mm f/2.8"
    ]
  ],
  [
    "Olympus",
    "OM-1",
    "35mm 单反",
    "Zuiko 50mm f/1.8",
    [
      "机身单机",
      "Zuiko 50mm f/1.8",
      "Zuiko 50mm f/1.4",
      "Zuiko 28mm f/2.8"
    ]
  ],
  [
    "Olympus",
    "OM-2",
    "35mm 单反",
    "Zuiko 50mm f/1.8",
    [
      "机身单机",
      "Zuiko 50mm f/1.8",
      "Zuiko 50mm f/1.4",
      "Zuiko 28mm f/2.8"
    ]
  ],
  [
    "Olympus",
    "OM-4",
    "35mm 单反",
    "Zuiko 50mm f/1.8",
    [
      "机身单机",
      "Zuiko 50mm f/1.8",
      "Zuiko 50mm f/1.4",
      "Zuiko 28mm f/2.8"
    ]
  ],
  [
    "Minolta",
    "X-700",
    "35mm 单反",
    "MD 50mm f/1.7",
    [
      "机身单机",
      "MD 50mm f/1.7",
      "MD 50mm f/1.4",
      "MD 35mm f/2.8",
      "MD 28mm f/2.8"
    ]
  ],
  [
    "Minolta",
    "SRT-101",
    "35mm 单反",
    "MC 55mm f/1.7",
    [
      "机身单机",
      "MC 55mm f/1.7",
      "MC 50mm f/1.4",
      "MD 50mm f/1.7"
    ]
  ],
  [
    "Minolta",
    "XD-7 / XD-11",
    "35mm 单反",
    "MD 50mm f/1.7",
    [
      "机身单机",
      "MD 50mm f/1.7",
      "MD 50mm f/1.4",
      "MD 35mm f/2.8"
    ]
  ],
  [
    "Contax",
    "RTS",
    "35mm 单反",
    "Planar 50mm f/1.7",
    [
      "机身单机",
      "Planar 50mm f/1.7",
      "Planar 50mm f/1.4",
      "Distagon 28mm f/2.8"
    ]
  ],
  [
    "Contax",
    "139 Quartz",
    "35mm 单反",
    "Planar 50mm f/1.7",
    [
      "机身单机",
      "Planar 50mm f/1.7",
      "Planar 50mm f/1.4",
      "Distagon 28mm f/2.8"
    ]
  ],
  [
    "Leica",
    "M6",
    "35mm 旁轴",
    "Summicron-M 50mm",
    [
      "机身单机",
      "Summicron-M 50mm",
      "Summicron-M 35mm",
      "Elmarit-M 28mm",
      "Summilux-M 50mm"
    ]
  ],
  [
    "Leica",
    "R6 / R6.2",
    "35mm 单反",
    "Summicron-R 50mm",
    [
      "机身单机",
      "Summicron-R 50mm",
      "Summicron-R 35mm",
      "Elmarit-R 28mm"
    ]
  ],
  [
    "Konica",
    "Autoreflex T3",
    "35mm 单反",
    "Hexanon AR 50mm f/1.7",
    [
      "机身单机",
      "Hexanon AR 50mm f/1.7",
      "Hexanon AR 40mm f/1.8",
      "Hexanon AR 28mm f/3.5"
    ]
  ],
  [
    "Yashica",
    "Electro 35",
    "35mm 旁轴",
    "固定镜头 45mm f/1.7",
    [
      "固定镜头 45mm f/1.7"
    ]
  ],
  [
    "Pentax",
    "67",
    "中画幅单反",
    "SMC 105mm f/2.4",
    [
      "机身单机",
      "SMC 105mm f/2.4",
      "SMC 75mm f/4.5",
      "SMC 55mm f/4",
      "SMC 165mm f/2.8",
      "SMC 200mm f/4"
    ]
  ],
  [
    "Pentax",
    "67II",
    "中画幅单反",
    "SMC 105mm f/2.4",
    [
      "机身单机",
      "SMC 105mm f/2.4",
      "SMC 75mm f/2.8",
      "SMC 55mm f/4",
      "SMC 165mm f/2.8"
    ]
  ],
  [
    "Pentax",
    "645 / 645N",
    "中画幅单反",
    "A 75mm f/2.8",
    [
      "机身单机",
      "A 75mm f/2.8",
      "A 45mm f/2.8",
      "A 150mm f/3.5"
    ]
  ],
  [
    "Mamiya",
    "M645 1000S",
    "中画幅单反",
    "80mm f/2.8",
    [
      "机身单机",
      "80mm f/2.8",
      "45mm f/2.8",
      "55mm f/2.8",
      "110mm f/2.8",
      "150mm f/3.5"
    ]
  ],
  [
    "Mamiya",
    "645 Pro / Pro TL",
    "中画幅单反",
    "80mm f/2.8",
    [
      "机身单机",
      "80mm f/2.8",
      "45mm f/2.8",
      "55mm f/2.8",
      "110mm f/2.8"
    ]
  ],
  [
    "Mamiya",
    "RB67",
    "中画幅单反",
    "Sekor C 90mm f/3.8",
    [
      "机身单机",
      "Sekor C 90mm f/3.8",
      "Sekor C 127mm f/3.8",
      "Sekor C 65mm f/4.5",
      "Sekor C 180mm f/4.5"
    ]
  ],
  [
    "Mamiya",
    "RZ67",
    "中画幅单反",
    "Sekor Z 110mm f/2.8",
    [
      "机身单机",
      "Sekor Z 110mm f/2.8",
      "Sekor Z 90mm f/3.5",
      "Sekor Z 65mm f/4"
    ]
  ],
  [
    "Mamiya",
    "Mamiya 6",
    "中画幅旁轴",
    "75mm f/3.5",
    [
      "机身单机",
      "50mm f/4",
      "75mm f/3.5",
      "150mm f/4.5"
    ]
  ],
  [
    "Mamiya",
    "Mamiya 7 / 7II",
    "中画幅旁轴",
    "80mm f/4",
    [
      "机身单机",
      "43mm f/4.5",
      "50mm f/4.5",
      "65mm f/4",
      "80mm f/4",
      "150mm f/4.5"
    ]
  ],
  [
    "Hasselblad",
    "500C / 500C/M",
    "中画幅单反",
    "Planar 80mm f/2.8",
    [
      "机身单机",
      "Planar 80mm f/2.8",
      "Distagon 50mm f/4",
      "Sonnar 150mm f/4",
      "Makro-Planar 120mm f/4"
    ]
  ],
  [
    "Hasselblad",
    "503CX",
    "中画幅单反",
    "Planar 80mm f/2.8",
    [
      "机身单机",
      "Planar 80mm f/2.8",
      "Distagon 50mm f/4",
      "Sonnar 150mm f/4"
    ]
  ],
  [
    "Rolleiflex",
    "2.8F",
    "中画幅双反",
    "固定镜头 Planar 80mm f/2.8",
    [
      "固定镜头 Planar 80mm f/2.8"
    ]
  ],
  [
    "Rolleiflex",
    "3.5F",
    "中画幅双反",
    "固定镜头 Planar 75mm f/3.5",
    [
      "固定镜头 Planar 75mm f/3.5"
    ]
  ],
  [
    "Bronica",
    "SQ-A",
    "中画幅单反",
    "Zenzanon 80mm f/2.8",
    [
      "机身单机",
      "Zenzanon 80mm f/2.8",
      "Zenzanon 50mm f/3.5",
      "Zenzanon 150mm f/3.5"
    ]
  ],
  [
    "Bronica",
    "ETRSi",
    "中画幅单反",
    "Zenzanon 75mm f/2.8",
    [
      "机身单机",
      "Zenzanon 75mm f/2.8",
      "Zenzanon 50mm f/2.8",
      "Zenzanon 150mm f/3.5"
    ]
  ]
]

def app_dir():
    return Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent

ROOT = app_dir()
# 数据目录支持迁移到其他磁盘：优先读取 WUYU_DATA_DIR，未设置时沿用旧版默认路径。
_custom_data_dir = os.environ.get("WUYU_DATA_DIR", "").strip()
if _custom_data_dir:
    DATA_DIR = Path(os.path.expandvars(_custom_data_dir)).expanduser()
elif sys.platform.startswith("win"):
    DATA_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "WuyuInventory"
else:
    DATA_DIR = Path.home() / ".wuyu_inventory"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / DB_NAME
LEGACY_DB_PATH = ROOT / DB_NAME
if not DB_PATH.exists() and LEGACY_DB_PATH.exists() and LEGACY_DB_PATH.resolve() != DB_PATH.resolve():
    shutil.copy2(LEGACY_DB_PATH, DB_PATH)
PHOTO_DIR = DATA_DIR / "商品照片"
QR_DIR = DATA_DIR / "商品二维码"
INSPECTION_DIR = DATA_DIR / "检测报告"
# 仅在目标目录不存在时迁移旧版媒体目录，避免覆盖用户已有数据。
for _folder in ("商品照片", "商品二维码", "检测报告"):
    _old_dir, _new_dir = ROOT / _folder, DATA_DIR / _folder
    if _old_dir.exists() and not _new_dir.exists() and _old_dir.resolve() != _new_dir.resolve():
        shutil.copytree(_old_dir, _new_dir)

def inspection_template(category, lens):
    """按机型类别生成检测项；默认全部未检测，不把未测项目视为正常。"""
    cat = (category or "").lower()
    if "镜头" in cat:
        groups = [
          ("镜头检测", ["前组/后组霉斑", "镜片雾化", "镜片划痕/镀膜损伤",
            "镜片脱胶/气泡/边缘发白", "光圈叶片开合与回弹", "光圈叶片油污",
            "对焦环阻尼与行程", "光圈环档位与定位", "卡口/锁定机构",
            "无限远合焦（需实际检查）", "滤镜螺纹/附件接口"]),
          ("外观与附件", ["镜筒磕碰/划痕/掉漆", "铭牌/序列号", "前后盖及遮光罩",
            "镜头与机身卡口匹配情况"])
        ]
        return [{"section": section, "item": item, "status": "未检测", "note": "", "method": ""}
                for section, items in groups for item in items]
    is_medium = "中画幅" in cat or any(x in cat for x in ("rb67","rz67","645","67ii","哈苏"))
    is_rangefinder = "旁轴" in cat or "双反" in cat
    is_slr = "单反" in cat or is_medium
    groups = [
      ("外观与结构", [
        "顶盖/底板磕碰、划痕与掉漆", "蒙皮/饰皮起翘、破损", "螺丝与拆修痕迹",
        "机身接缝、变形及结构松动", "后盖/铰链/锁扣", "暗箱清洁与遮光海绵",
        "电池仓、触点及腐蚀情况", "热靴/闪光灯接口/背带环"
      ]),
      ("快门与机械", [
        "快门各档动作（逐档检查）", "快门速度准确性（是否使用测速设备）",
        "B门/长时间曝光", "过片与计数器", "回片机构/回片按钮",
        "快门帘/幕帘完整性", "自拍/延时机构"
      ]),
      ("测光与电子", [
        "测光显示/指针/LED", "测光准确性（是否与参考表对比）",
        "曝光模式/电子快门", "LCD/背光/指示灯", "电路与电池供电稳定性",
        "闪光灯触发/同步"
      ]),
      ("取景与对焦", [
        "取景器清洁度（灰尘/霉斑/雾化）", "对焦屏/裂纹/划痕/污渍",
        "屈光度调节（如有）"
      ])
    ]
    if is_slr:
        groups[1][1].extend(["反光镜动作/回位", "反光镜预升功能（如有）", "光圈联动拨杆/景深预览"])
    if is_rangefinder:
        groups[3][1].extend(["旁轴黄斑/测距窗清晰度", "近距离与无限远测距联动", "黄斑重合与实际合焦一致性", "取景框线/视差机构"])
    if is_medium:
        groups.append(("中画幅专属", [
          "片仓/后背安装与锁止", "片轴/卷片轴与过片联动", "画幅计数器/计数窗",
          "压片板/胶片导轨", "暗板/暗板插槽（如有）", "后背密封与遮光",
          "反光镜升降/回位（如适用）", "画幅切换/遮挡板（如有）"
        ]))
    if lens and lens.strip() and lens.strip() != "机身单机":
        groups.append(("镜头检测", [
          "前组/后组霉斑", "镜片雾化/ haze", "镜片划痕/镀膜损伤",
          "镜片脱胶/气泡/边缘发白", "光圈叶片开合与回弹", "光圈叶片油污",
          "对焦环阻尼与行程", "光圈环档位与定位", "卡口/锁定机构",
          "无限远合焦（需实际检查）", "滤镜螺纹/附件接口"
        ]))
    groups.append(("实拍与附件", [
      "胶卷实拍验证", "底片是否检查漏光/划痕/走片异常",
      "随机器附件与清单核对", "其他需向客户说明的事项"
    ]))
    return [{"section": section, "item": item, "status": "未检测", "note": "", "method": ""}
            for section, items in groups for item in items]


def build_inspection_pdf(item, report, checks, photos, target):
    """生成不含采购价/利润的客户版 A4 检测报告。"""
    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_LEFT, TA_CENTER
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
            TableStyle, Image as RLImage, KeepTogether)
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
    except ImportError as exc:
        raise RuntimeError("PDF组件未安装，请重新下载 2.2 版本。") from exc

    font_candidates = [
      Path("C:/Windows/Fonts/msyh.ttc"), Path("C:/Windows/Fonts/simsun.ttc"),
      Path("C:/Windows/Fonts/simhei.ttf")
    ]
    font_path = next((p for p in font_candidates if p.exists()), None)
    if not font_path:
        raise RuntimeError("未找到 Windows 中文字体（微软雅黑/宋体/黑体），无法生成中文 PDF。")
    try:
        pdfmetrics.registerFont(TTFont("WuyuCN", str(font_path), subfontIndex=0))
    except TypeError:
        pdfmetrics.registerFont(TTFont("WuyuCN", str(font_path)))

    ink = colors.HexColor("#292d25")
    green = colors.HexColor("#35483b")
    gold = colors.HexColor("#b18a4a")
    paper = colors.HexColor("#f5f1e7")
    muted = colors.HexColor("#6f7068")
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("WuyuTitle", parent=styles["Title"], fontName="WuyuCN",
        fontSize=19, leading=24, textColor=green, alignment=TA_LEFT, spaceAfter=2)
    sub_style = ParagraphStyle("WuyuSub", parent=styles["Normal"], fontName="WuyuCN",
        fontSize=7.5, leading=10, textColor=muted, spaceAfter=8)
    body = ParagraphStyle("WuyuBody", parent=styles["Normal"], fontName="WuyuCN",
        fontSize=8.5, leading=12, textColor=ink)
    small = ParagraphStyle("WuyuSmall", parent=body, fontSize=7.5, leading=10)
    section_style = ParagraphStyle("WuyuSection", parent=styles["Heading2"], fontName="WuyuCN",
        fontSize=10.5, leading=14, textColor=green, spaceBefore=8, spaceAfter=5)
    note_style = ParagraphStyle("WuyuNote", parent=body, fontSize=8, leading=11)
    def P(value, style=body):
        value = str(value or "—").replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\n","<br/>")
        return Paragraph(value, style)

    doc = SimpleDocTemplate(str(target), pagesize=A4, rightMargin=14*mm, leftMargin=14*mm,
        topMargin=13*mm, bottomMargin=15*mm, title="雾雨中古铺子相机检测报告",
        author="雾雨中古铺子")
    story = [
      P("雾雨中古铺子", title_style),
      P("VINTAGE CAMERA WORKROOM　/　中古胶片相机检测报告　 CUSTOMER INSPECTION REPORT", sub_style)
    ]
    brand_model = " ".join(x for x in [item["brand"], item["model"]] if x)
    meta = [
      [P("<b>商品编号</b>",small), P(item["code"],body), P("<b>检测日期</b>",small), P(report["inspection_date"],body)],
      [P("<b>相机型号</b>",small), P(brand_model,body), P("<b>相机类型</b>",small), P(item["category"],body)],
      [P("<b>镜头配置</b>",small), P(item["lens"],body), P("<b>机身序列号</b>",small), P(report["body_serial"],body)],
      [P("<b>镜头序列号</b>",small), P(report["lens_serial"],body), P("<b>外观成色</b>",small), P(report["grade"],body)]
    ]
    mt = Table(meta, colWidths=[22*mm, 57*mm, 23*mm, 76*mm])
    mt.setStyle(TableStyle([
      ("BACKGROUND",(0,0),(0,-1),paper),("BACKGROUND",(2,0),(2,-1),paper),
      ("GRID",(0,0),(-1,-1),0.35,colors.HexColor("#d7d0bf")),
      ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),6),
      ("RIGHTPADDING",(0,0),(-1,-1),6),("TOPPADDING",(0,0),(-1,-1),5),
      ("BOTTOMPADDING",(0,0),(-1,-1),5)
    ]))
    story += [mt, Spacer(1,7)]
    statuses = ["正常","轻微瑕疵","存在问题","未检测","不适用"]
    counts = {s:sum(1 for c in checks if c["status"]==s) for s in statuses}
    summary = "　".join(f"{s}：{counts[s]}" for s in statuses)
    story += [P("<b>检测概况：</b>"+summary, body), P("<b>实拍验证：</b>"+report["film_test"], body)]
    sections = []
    for c in checks:
        sections.append(c)
    by_section = {}
    for c in sections: by_section.setdefault(c["section"], []).append(c)
    for section, rows in by_section.items():
        story.append(P(section, section_style))
        data = [[P("<b>检测项目</b>",small),P("<b>结果</b>",small),P("<b>具体情况 / 检测方法</b>",small)]]
        for c in rows:
            detail = c["note"]
            if c["method"]: detail = (detail + "；" if detail else "") + "检测方法：" + c["method"]
            data.append([P(c["item"],small),P(c["status"],small),P(detail or "—",small)])
        t = Table(data, colWidths=[61*mm,25*mm,92*mm], repeatRows=1, hAlign="LEFT")
        t.setStyle(TableStyle([
          ("BACKGROUND",(0,0),(-1,0),green),("TEXTCOLOR",(0,0),(-1,0),colors.white),
          ("GRID",(0,0),(-1,-1),0.3,colors.HexColor("#d7d0bf")),
          ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,paper]),
          ("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),5),
          ("RIGHTPADDING",(0,0),(-1,-1),5),("TOPPADDING",(0,0),(-1,-1),4),
          ("BOTTOMPADDING",(0,0),(-1,-1),4)
        ]))
        story.append(t)
    story += [P("外观瑕疵与特别说明",section_style), P(report["conclusion"],note_style),
              P(report["general_note"],note_style)]
    valid_photos = [p for p in photos if Path(p).exists()]
    if valid_photos:
        story.append(P("瑕疵 / 实物照片",section_style))
        cells=[]
        for path in valid_photos[:6]:
            try:
                img=RLImage(path, width=78*mm, height=52*mm, kind="proportional")
                cells.append(img)
            except Exception:
                continue
        for i in range(0,len(cells),2):
            pair=cells[i:i+2]
            if len(pair)==1: pair.append("")
            story.append(Table([pair],colWidths=[84*mm,84*mm],
                style=TableStyle([("VALIGN",(0,0),(-1,-1),"MIDDLE"),("ALIGN",(0,0),(-1,-1),"CENTER"),
                                  ("BOTTOMPADDING",(0,0),(-1,-1),6)])))
    story += [Spacer(1,8), P("说明：本报告仅记录本次实际检查项目与结果。标注“未检测”或“未进行实拍验证”的项目，不代表该项目正常；不同胶片、镜头、附件及使用环境可能影响实际表现。",small),
              P("雾雨中古铺子　·　中古器材检测记录",small)]
    def footer(canvas, doc):
        canvas.saveState()
        w,h=A4
        canvas.setStrokeColor(gold);canvas.setLineWidth(0.5)
        canvas.line(14*mm,10*mm,w-14*mm,10*mm)
        canvas.setFont("WuyuCN",7);canvas.setFillColor(muted)
        canvas.drawString(14*mm,6*mm,"雾雨中古铺子　/　客户检测报告")
        canvas.drawRightString(w-14*mm,6*mm,f"第 {doc.page} 页")
        canvas.restoreState()
    doc.build(story, onFirstPage=footer, onLaterPages=footer)



class StoreDB:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS items(
          id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE NOT NULL,
          brand TEXT, model TEXT NOT NULL, category TEXT, lens TEXT, condition TEXT,
          test_note TEXT, source TEXT, purchase_date TEXT, purchase_price REAL DEFAULT 0,
          repair_cost REAL DEFAULT 0, inbound_shipping REAL DEFAULT 0, other_cost REAL DEFAULT 0,
          funding TEXT, partner_ratio REAL DEFAULT 0, note TEXT, status TEXT DEFAULT '在库',
          sale_date TEXT, sale_price REAL DEFAULT 0, channel TEXT, platform_fee REAL DEFAULT 0,
          outbound_shipping REAL DEFAULT 0, aftersale_loss REAL DEFAULT 0,
          source_key TEXT
        );
        CREATE TABLE IF NOT EXISTS expenses(
          id INTEGER PRIMARY KEY AUTOINCREMENT, expense_date TEXT, category TEXT, amount REAL, note TEXT
        );
        CREATE TABLE IF NOT EXISTS product_photos(
          id INTEGER PRIMARY KEY AUTOINCREMENT, item_id INTEGER NOT NULL, file_path TEXT NOT NULL,
          added_at TEXT, FOREIGN KEY(item_id) REFERENCES items(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS sales_history(
          id INTEGER PRIMARY KEY AUTOINCREMENT, item_id INTEGER NOT NULL, code TEXT, sale_date TEXT,
          sale_price REAL, channel TEXT, direct_cost REAL, selling_cost REAL, profit REAL,
          partner_ratio REAL DEFAULT 0, returned INTEGER DEFAULT 0, FOREIGN KEY(item_id) REFERENCES items(id)
        );
        CREATE TABLE IF NOT EXISTS returns(
          id INTEGER PRIMARY KEY AUTOINCREMENT, item_id INTEGER NOT NULL, sale_history_id INTEGER,
          return_date TEXT, reason TEXT, refund_amount REAL, note TEXT
        );
        CREATE TABLE IF NOT EXISTS capital_ledger(
          id INTEGER PRIMARY KEY AUTOINCREMENT, entry_date TEXT, entry_type TEXT, amount REAL,
          note TEXT
        );
        CREATE TABLE IF NOT EXISTS inspection_reports(
          id INTEGER PRIMARY KEY AUTOINCREMENT, item_id INTEGER NOT NULL UNIQUE,
          inspection_date TEXT, body_serial TEXT, lens_serial TEXT, grade TEXT,
          film_test TEXT, conclusion TEXT, general_note TEXT, updated_at TEXT,
          FOREIGN KEY(item_id) REFERENCES items(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS inspection_checks(
          id INTEGER PRIMARY KEY AUTOINCREMENT, report_id INTEGER NOT NULL,
          section TEXT, item TEXT, status TEXT, note TEXT, method TEXT, order_index INTEGER,
          FOREIGN KEY(report_id) REFERENCES inspection_reports(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS inspection_photos(
          id INTEGER PRIMARY KEY AUTOINCREMENT, report_id INTEGER NOT NULL,
          file_path TEXT NOT NULL, added_at TEXT,
          FOREIGN KEY(report_id) REFERENCES inspection_reports(id) ON DELETE CASCADE
        );
        """)
        # 向旧版本平滑迁移：旧表已存在时补齐可能缺少的字段
        existing = {r["name"] for r in self.conn.execute("PRAGMA table_info(items)")}
        additions = {
          "partner_ratio":"REAL DEFAULT 0", "funding":"TEXT", "sale_date":"TEXT",
          "sale_price":"REAL DEFAULT 0", "channel":"TEXT", "platform_fee":"REAL DEFAULT 0",
          "outbound_shipping":"REAL DEFAULT 0", "aftersale_loss":"REAL DEFAULT 0",
          "source_key":"TEXT"
        }
        for name, typ in additions.items():
            if name not in existing:
                self.conn.execute(f"ALTER TABLE items ADD COLUMN {name} {typ}")
        self.conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_items_source_key ON items(source_key) WHERE source_key IS NOT NULL")
        # 按既定合伙约定补齐旧版商品的默认分成：截止日前个人，之后合伙采购按二哥40%
        self.conn.execute("UPDATE items SET partner_ratio=0 WHERE purchase_date < ?", (CUTOFF,))
        self.conn.execute("UPDATE items SET partner_ratio=40, funding=COALESCE(NULLIF(funding,''),'合伙资金') WHERE purchase_date >= ? AND COALESCE(partner_ratio,0)=0", (CUTOFF,))
        # 旧版已登记销售数据迁入销售历史，避免升级后月报丢失
        self.conn.execute("""INSERT INTO sales_history(item_id,code,sale_date,sale_price,channel,direct_cost,
          selling_cost,profit,partner_ratio,returned)
          SELECT i.id,i.code,i.sale_date,i.sale_price,i.channel,
          COALESCE(i.purchase_price,0)+COALESCE(i.repair_cost,0)+COALESCE(i.inbound_shipping,0)+COALESCE(i.other_cost,0),
          COALESCE(i.platform_fee,0)+COALESCE(i.outbound_shipping,0)+COALESCE(i.aftersale_loss,0),
          COALESCE(i.sale_price,0)-COALESCE(i.purchase_price,0)-COALESCE(i.repair_cost,0)-COALESCE(i.inbound_shipping,0)-COALESCE(i.other_cost,0)-COALESCE(i.platform_fee,0)-COALESCE(i.outbound_shipping,0)-COALESCE(i.aftersale_loss,0),
          COALESCE(i.partner_ratio,0),0
          FROM items i WHERE i.status='已售' AND i.sale_date IS NOT NULL
          AND NOT EXISTS(SELECT 1 FROM sales_history h WHERE h.item_id=i.id)""")
        # 合伙资金：首次升级时按此前约定登记二哥初始投资 20,000 元，只执行一次
        if self.conn.execute("SELECT COUNT(*) FROM capital_ledger").fetchone()[0] == 0:
            self.conn.execute("INSERT INTO capital_ledger(entry_date,entry_type,amount,note) VALUES(?,?,?,?)",
                              (CUTOFF,"二哥投资本金",20000,"初始投资本金（可在合伙账目中核对/追加记录）"))
        self.conn.commit()

    @staticmethod
    def cost(r):
        return sum(float(r[k] or 0) for k in ("purchase_price","repair_cost","inbound_shipping","other_cost"))

    @staticmethod
    def profit(r):
        return float(r["sale_price"] or 0)-StoreDB.cost(r)-sum(float(r[k] or 0) for k in ("platform_fee","outbound_shipping","aftersale_loss"))

    def next_code(self):
        prefix = "WU-" + date.today().strftime("%Y%m%d") + "-"
        row = self.conn.execute("SELECT code FROM items WHERE code LIKE ? ORDER BY code DESC LIMIT 1",(prefix+"%",)).fetchone()
        n = int(row["code"].rsplit("-",1)[-1])+1 if row else 1
        return prefix + f"{n:03d}"

    def items(self, keyword="", status="全部"):
        sql="SELECT * FROM items WHERE 1=1"; args=[]
        if keyword:
            sql+=" AND (code LIKE ? OR brand LIKE ? OR model LIKE ? OR lens LIKE ?)"
            args += [f"%{keyword}%"]*4
        if status!="全部": sql+=" AND status=?"; args.append(status)
        return self.conn.execute(sql+" ORDER BY id DESC",args).fetchall()

    def purchase(self, d, item_id=None):
        if item_id:
            keys=list(d)
            self.conn.execute("UPDATE items SET "+",".join(k+"=?" for k in keys)+" WHERE id=?",[*[d[k] for k in keys],item_id])
            sold=self.conn.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone()
            if sold["status"]=="已售":
                direct=self.cost(sold)
                selling=sum(float(sold[k] or 0) for k in ("platform_fee","outbound_shipping","aftersale_loss"))
                self.conn.execute("UPDATE sales_history SET direct_cost=?,selling_cost=?,profit=?,partner_ratio=? WHERE item_id=? AND returned=0",
                    (direct,selling,float(sold["sale_price"] or 0)-direct-selling,float(sold["partner_ratio"] or 0),item_id))
        else:
            keys=list(d)
            self.conn.execute(f"INSERT INTO items({','.join(keys)}) VALUES({','.join('?' for _ in keys)})",[d[k] for k in keys])
        self.conn.commit()

    def sell(self, item_id, d):
        r=self.conn.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone()
        if not r or r["status"]!="在库": raise ValueError("该商品当前不是在库状态")
        self.conn.execute("""UPDATE items SET status='已售',sale_date=?,sale_price=?,channel=?,
          platform_fee=?,outbound_shipping=?,aftersale_loss=? WHERE id=?""",
          (d["sale_date"],d["sale_price"],d["channel"],d["platform_fee"],d["outbound_shipping"],d["aftersale_loss"],item_id))
        updated=self.conn.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone()
        direct=self.cost(updated)
        selling=d["platform_fee"]+d["outbound_shipping"]+d["aftersale_loss"]
        p=self.profit(updated)
        self.conn.execute("""INSERT INTO sales_history(item_id,code,sale_date,sale_price,channel,direct_cost,
          selling_cost,profit,partner_ratio,returned) VALUES(?,?,?,?,?,?,?,?,?,0)""",
          (item_id,r["code"],d["sale_date"],d["sale_price"],d["channel"],direct,selling,p,float(r["partner_ratio"] or 0)))
        self.conn.commit()

    def edit_sale(self, item_id, d):
        row=self.conn.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone()
        if not row or row["status"]!="已售": raise ValueError("请选择已售商品")
        self.conn.execute("""UPDATE items SET sale_date=?,sale_price=?,channel=?,platform_fee=?,
          outbound_shipping=?,aftersale_loss=? WHERE id=?""",
          (d["sale_date"],d["sale_price"],d["channel"],d["platform_fee"],d["outbound_shipping"],d["aftersale_loss"],item_id))
        hist=self.conn.execute("SELECT * FROM sales_history WHERE item_id=? AND returned=0 ORDER BY id DESC LIMIT 1",(item_id,)).fetchone()
        if hist:
            direct=self.cost(self.conn.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone())
            selling=d["platform_fee"]+d["outbound_shipping"]+d["aftersale_loss"]
            self.conn.execute("""UPDATE sales_history SET sale_date=?,sale_price=?,channel=?,direct_cost=?,selling_cost=?,
              profit=?,partner_ratio=? WHERE id=?""",
              (d["sale_date"],d["sale_price"],d["channel"],direct,selling,d["sale_price"]-direct-selling,row["partner_ratio"] or 0,hist["id"]))
        self.conn.commit()

    def return_item(self, item_id, return_date, reason, refund, note):
        row=self.conn.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone()
        if not row or row["status"]!="已售": raise ValueError("只有已售商品可以办理退货")
        hist=self.conn.execute("SELECT * FROM sales_history WHERE item_id=? AND returned=0 ORDER BY id DESC LIMIT 1",(item_id,)).fetchone()
        self.conn.execute("INSERT INTO returns(item_id,sale_history_id,return_date,reason,refund_amount,note) VALUES(?,?,?,?,?,?)",
                          (item_id,hist["id"] if hist else None,return_date,reason,refund,note))
        if hist: self.conn.execute("UPDATE sales_history SET returned=1 WHERE id=?",(hist["id"],))
        self.conn.execute("""UPDATE items SET status='在库',sale_date=NULL,sale_price=0,channel=NULL,
          platform_fee=0,outbound_shipping=0,aftersale_loss=0 WHERE id=?""",(item_id,))
        self.conn.commit()

    def add_photo(self,item_id,path):
        PHOTO_DIR.mkdir(exist_ok=True)
        src=Path(path); dest=PHOTO_DIR/(f"{item_id}_{datetime.now():%Y%m%d%H%M%S}_{src.name}")
        shutil.copy2(src,dest)
        self.conn.execute("INSERT INTO product_photos(item_id,file_path,added_at) VALUES(?,?,?)",
                          (item_id,str(dest),datetime.now().isoformat(timespec="seconds")))
        self.conn.commit()

    def get_inspection(self, item_id):
        report = self.conn.execute("SELECT * FROM inspection_reports WHERE item_id=?", (item_id,)).fetchone()
        if not report:
            return None, inspection_template(
                self.conn.execute("SELECT category,lens FROM items WHERE id=?", (item_id,)).fetchone()["category"],
                self.conn.execute("SELECT category,lens FROM items WHERE id=?", (item_id,)).fetchone()["lens"])
        checks = [dict(r) for r in self.conn.execute(
            "SELECT section,item,status,note,method FROM inspection_checks WHERE report_id=? ORDER BY order_index,id",
            (report["id"],))]
        photos = [r["file_path"] for r in self.conn.execute(
            "SELECT file_path FROM inspection_photos WHERE report_id=? ORDER BY id", (report["id"],))]
        return dict(report), checks, photos

    def save_inspection(self, item_id, meta, checks):
        now = datetime.now().isoformat(timespec="seconds")
        cur = self.conn.execute("SELECT id FROM inspection_reports WHERE item_id=?", (item_id,)).fetchone()
        values = (meta["inspection_date"],meta["body_serial"],meta["lens_serial"],meta["grade"],
                  meta["film_test"],meta["conclusion"],meta["general_note"],now)
        if cur:
            report_id=cur["id"]
            self.conn.execute("""UPDATE inspection_reports SET inspection_date=?,body_serial=?,lens_serial=?,
              grade=?,film_test=?,conclusion=?,general_note=?,updated_at=? WHERE id=?""", values+(report_id,))
        else:
            c=self.conn.execute("""INSERT INTO inspection_reports(item_id,inspection_date,body_serial,lens_serial,
              grade,film_test,conclusion,general_note,updated_at) VALUES(?,?,?,?,?,?,?,?,?)""",(item_id,)+values)
            report_id=c.lastrowid
        self.conn.execute("DELETE FROM inspection_checks WHERE report_id=?", (report_id,))
        for i,c in enumerate(checks):
            self.conn.execute("""INSERT INTO inspection_checks(report_id,section,item,status,note,method,order_index)
              VALUES(?,?,?,?,?,?,?)""",(report_id,c["section"],c["item"],c["status"],c["note"],c["method"],i))
        self.conn.commit()
        return report_id

    def add_inspection_photo(self, report_id, path):
        INSPECTION_DIR.mkdir(exist_ok=True)
        src=Path(path)
        dest=INSPECTION_DIR/(f"inspection_{report_id}_{datetime.now():%Y%m%d%H%M%S}_{src.name}")
        shutil.copy2(src,dest)
        self.conn.execute("INSERT INTO inspection_photos(report_id,file_path,added_at) VALUES(?,?,?)",
            (report_id,str(dest),datetime.now().isoformat(timespec="seconds")))
        self.conn.commit()

    def report(self, month):
        rows=self.conn.execute("SELECT * FROM sales_history WHERE returned=0 AND sale_date LIKE ?",(month+"%",)).fetchall()
        revenue=sum(float(r["sale_price"] or 0) for r in rows)
        direct=sum(float(r["direct_cost"] or 0) for r in rows)
        selling=sum(float(r["selling_cost"] or 0) for r in rows)
        gross=revenue-direct
        expenses=float(self.conn.execute("SELECT COALESCE(SUM(amount),0) FROM expenses WHERE expense_date LIKE ?",(month+"%",)).fetchone()[0])
        net=gross-selling-expenses
        partner=sum(float(r["profit"] or 0)*float(r["partner_ratio"] or 0)/100 for r in rows)
        own=sum(float(r["profit"] or 0)-float(r["profit"] or 0)*float(r["partner_ratio"] or 0)/100 for r in rows)
        return {"销售额":revenue,"商品成本":direct,"商品毛利":gross,"毛利率":gross/revenue*100 if revenue else 0,
                "销售相关费用":selling,"经营费用":expenses,"净利润":net,"二哥应占商品利润":partner,"本人应占商品利润":own,"成交台数":len(rows)}

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME); self.geometry("1320x820"); self.minsize(1080,680)
        try:
            icon_path = Path(getattr(sys, "_MEIPASS", str(ROOT))) / "app_icon.ico"
            if icon_path.exists(): self.iconbitmap(str(icon_path))
        except Exception: pass
        self.db=StoreDB(); self.selected_id=None
        self.style = ttk.Style(self)
        try: self.style.theme_use("clam")
        except tk.TclError: pass
        self.apply_vintage_theme()
        self.configure(background="#eee9dc")
        self.protocol("WM_DELETE_WINDOW",self.close)
        self.build(); self.refresh()

    def apply_vintage_theme(self):
        # 胶片时代的暖纸色、橄榄绿与黄铜色
        c={"paper":"#eee9dc","panel":"#f8f5ec","white":"#fffdf7","ink":"#292d25",
           "muted":"#777568","green":"#35483b","green2":"#506653","gold":"#b18a4a",
           "line":"#d7d0bf"}
        self.colors=c
        self.style.configure(".",font=("Microsoft YaHei UI",9),background=c["paper"],foreground=c["ink"])
        self.style.configure("TFrame",background=c["paper"])
        self.style.configure("Panel.TFrame",background=c["panel"])
        self.style.configure("Header.TFrame",background=c["green"])
        self.style.configure("TLabel",background=c["paper"],foreground=c["ink"])
        self.style.configure("Muted.TLabel",background=c["paper"],foreground=c["muted"])
        self.style.configure("Header.TLabel",background=c["green"],foreground="#f5f0e4",font=("Microsoft YaHei UI",19,"bold"))
        self.style.configure("HeaderSub.TLabel",background=c["green"],foreground="#d8d0bd",font=("Microsoft YaHei UI",9))
        self.style.configure("BrandMark.TLabel",background=c["green"],foreground="#d2ad68",font=("Georgia",10,"bold"))
        self.style.configure("TLabelframe",background=c["panel"],bordercolor=c["line"],relief="solid")
        self.style.configure("TLabelframe.Label",background=c["panel"],foreground=c["green"],font=("Microsoft YaHei UI",9,"bold"))
        self.style.configure("TButton",background="#e3ddce",foreground=c["ink"],bordercolor=c["line"],padding=(11,7),relief="flat",font=("Microsoft YaHei UI",9,"bold"))
        self.style.map("TButton",background=[("active","#d8cfbb"),("pressed",c["gold"])])
        self.style.configure("TEntry",fieldbackground=c["white"],foreground=c["ink"],bordercolor=c["line"],insertcolor=c["green"],padding=6)
        self.style.configure("TCombobox",fieldbackground=c["white"],background=c["white"],foreground=c["ink"],bordercolor=c["line"],padding=5)
        self.style.map("TCombobox",fieldbackground=[("readonly",c["white"])])
        self.style.configure("TNotebook",background=c["paper"],borderwidth=0,tabmargins=(3,5,3,0))
        self.style.configure("TNotebook.Tab",background="#ded8c9",foreground=c["muted"],padding=(16,10),font=("Microsoft YaHei UI",9,"bold"))
        self.style.map("TNotebook.Tab",background=[("selected",c["panel"]),("active","#e8e1d2")],foreground=[("selected",c["green"]),("active",c["ink"])])
        self.style.configure("Treeview",background=c["white"],fieldbackground=c["white"],foreground=c["ink"],rowheight=30,bordercolor=c["line"],relief="flat")
        self.style.configure("Treeview.Heading",background=c["green"],foreground="#fffaf0",font=("Microsoft YaHei UI",9,"bold"),padding=(7,9),relief="flat")
        self.style.map("Treeview",background=[("selected","#dce2d4")],foreground=[("selected",c["green"])])

    def build(self):
        top=ttk.Frame(self,padding=(22,16),style="Header.TFrame"); top.pack(fill="x")
        ttk.Label(top,text="雾雨中古铺子",style="Header.TLabel").pack(side="left")
        ttk.Label(top,text="  /  VINTAGE CAMERA WORKROOM",style="BrandMark.TLabel").pack(side="left",pady=8)
        ttk.Label(top,text="\n中古相机 · 胶片器材 · 进销存管理",style="HeaderSub.TLabel").pack(side="right",pady=3)
        self.tabs=ttk.Notebook(self); self.tabs.pack(fill="both",expand=True,padx=14,pady=(12,14))
        self.home=ttk.Frame(self.tabs,padding=16,style="Panel.TFrame"); self.tabs.add(self.home,text="  ◈  经营看板  ")
        self.stock=ttk.Frame(self.tabs,padding=14,style="Panel.TFrame"); self.tabs.add(self.stock,text="  ▣  商品与照片  ")
        self.buy=ttk.Frame(self.tabs,padding=16,style="Panel.TFrame"); self.tabs.add(self.buy,text="  ＋  采购入库  ")
        self.month=ttk.Frame(self.tabs,padding=16,style="Panel.TFrame"); self.tabs.add(self.month,text="  ▤  月度报表  ")
        self.partner=ttk.Frame(self.tabs,padding=16,style="Panel.TFrame"); self.tabs.add(self.partner,text="  ◉  投资与分账  ")
        self.radar=ttk.Frame(self.tabs,padding=14,style="Panel.TFrame"); self.tabs.add(self.radar,text="  ◎  货源雷达  ")
        self.build_home(); self.build_stock(); self.build_buy(); self.build_month(); self.build_partner()
        self.source_radar=SourceRadarTab(self.radar, DB_PATH)

    def build_home(self):
        self.cards=ttk.Frame(self.home); self.cards.pack(fill="x")
        self.stat={}
        for i,k in enumerate(["商品总数","在库数量","已售数量","库存成本","累计销售额","累计商品毛利","本月销售额","本月净利润","合伙资金可用余额（估算）"]):
            f=ttk.LabelFrame(self.cards,text=k,padding=(14,12)); f.grid(row=i//3,column=i%3,sticky="nsew",padx=6,pady=6)
            v=ttk.Label(f,text="—",font=("Microsoft YaHei UI",16,"bold"),foreground=self.colors["green"]); v.pack(anchor="w"); self.stat[k]=v
        for c in range(3): self.cards.columnconfigure(c,weight=1)
        bar=ttk.Frame(self.home); bar.pack(fill="x",pady=12)
        ttk.Button(bar,text="刷新",command=self.refresh).pack(side="left",padx=4)
        ttk.Button(bar,text="备份数据库和照片",command=self.backup).pack(side="left",padx=4)
        ttk.Button(bar,text="导出商品 CSV",command=self.export_csv).pack(side="left",padx=4)
        ttk.Label(self.home,text="月度净利润 = 商品毛利 − 销售相关费用 − 已登记经营费用。未登记费用、税费及人工不会自动计入。",foreground="#666").pack(anchor="w",pady=8)
        ttk.Label(self.home,text="提示：请定期备份。照片保存在软件目录下的“商品照片”文件夹；二维码保存在“商品二维码”文件夹。",foreground="#8a5a00").pack(anchor="w")

    def generate_inspection_pdf(self, item_id=None):
        """将已保存的检测记录生成客户版PDF，固定存入本地检测报告目录。"""
        if item_id is None:
            item_id=self.get_selected()
        if item_id is None:return
        try:
            item=self.db.conn.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone()
            if not item: raise ValueError("找不到对应商品记录")
            result=self.db.get_inspection(item_id)
            report,checks,photos=result
            if report is None:
                if messagebox.askyesno("尚无检测记录","该商品还没有保存检测记录。是否现在打开检测窗口？"):
                    self.inspection_dialog()
                return
            INSPECTION_DIR.mkdir(parents=True,exist_ok=True)
            filename=f"{item['code']}_客户检测报告_{datetime.now():%Y%m%d_%H%M%S}.pdf"
            target=INSPECTION_DIR/filename
            build_inspection_pdf(item,report,checks,photos,target)
            if not target.exists() or target.stat().st_size<500:
                raise RuntimeError("PDF文件未能正确生成，请检查检测记录和中文字体。")
            if sys.platform.startswith("win"):
                try: os.startfile(str(target))
                except Exception: pass
            messagebox.showinfo("检测报告已生成",
                f"PDF已保存成功：\n{target}\n\n报告文件夹：\n{INSPECTION_DIR}\n\n可在打开的PDF阅读器中选择打印。")
        except Exception as e:
            messagebox.showerror("生成检测报告失败",str(e))

    def on_stock_right_click(self,event):
        """右键菜单保留当前多选；若右键点在未选中行，则改为只选中该行。"""
        row=self.tree.identify_row(event.y)
        if not row:return
        if row not in self.tree.selection():
            self.tree.selection_set(row)
        self.tree.focus(row)
        selected=self.tree.selection()
        self.selected_id=int(row)
        item=self.db.conn.execute("SELECT status FROM items WHERE id=?",(self.selected_id,)).fetchone()
        if not item:return
        menu=tk.Menu(self,tearoff=0)
        menu.add_command(label="修改商品 / 采购信息",command=self.edit_purchase)
        menu.add_command(label="登记售出 / 修改销售",command=self.sale_dialog)
        menu.add_separator()
        menu.add_command(label="检测 / 编辑检测报告",command=self.inspection_dialog)
        menu.add_command(label="生成并打开 / 打印检测报告 PDF",command=lambda:self.generate_inspection_pdf(self.selected_id))
        menu.add_separator()
        menu.add_command(label="查看商品照片",command=self.view_photos)
        menu.add_command(label="添加商品照片",command=self.add_photos)
        menu.add_command(label="生成商品二维码",command=self.make_qr)
        if item["status"]=="已售":
            menu.add_command(label="办理退货",command=self.return_dialog)
        menu.add_separator()
        menu.add_command(label="删除选中商品（"+str(len(selected))+"）",command=self.delete_selected_items)
        try: menu.tk_popup(event.x_root,event.y_root)
        finally: menu.grab_release()

    def update_selection_hint(self):
        """兼容旧调用；批量删除数量现在显示在右键菜单中。"""
        return

    def delete_selected_items(self):
        """批量删除选中商品，包括已售商品，并清理销售、退货及检测关联记录。"""
        selected=self.tree.selection()
        if not selected:
            messagebox.showwarning("提示","请先使用 Ctrl 或 Shift 选择需要删除的商品，再点击鼠标右键。")
            return
        ids=[int(x) for x in selected]
        rows=[]
        for iid in ids:
            row=self.db.conn.execute("SELECT id,code,brand,model,status FROM items WHERE id=?",(iid,)).fetchone()
            if row: rows.append(row)
        if not rows:
            messagebox.showwarning("提示","选中的商品记录已不存在，请刷新列表后重试。")
            return
        sold=sum(1 for r in rows if r["status"]=="已售")
        names=["{} · {} {}（{}）".format(r["code"],r["brand"] or "",r["model"],r["status"]) for r in rows[:10]]
        detail="\n".join(names)
        if len(rows)>10: detail+="\n……另有 {} 件".format(len(rows)-10)
        warning=("确定永久删除选中的 {} 件商品吗？\n".format(len(rows))
                 +"其中已售商品：{} 件，在库商品：{} 件。\n\n".format(sold,len(rows)-sold)
                 +"将同时删除这些商品关联的销售历史、退货记录、检测记录、商品照片记录及二维码文件。\n"
                 +"删除后，历史销售额、利润、退货统计及合伙分账报表可能发生变化；该操作不可撤销。\n\n"
                 +"本次删除清单：\n"+detail+"\n\n是否继续？")
        if not messagebox.askyesno("确认永久删除商品",warning,icon="warning"):
            return
        media_paths=[]
        try:
            self.db.conn.execute("BEGIN")
            for row in rows:
                iid=row["id"]
                media_paths.extend(r[0] for r in self.db.conn.execute("SELECT file_path FROM product_photos WHERE item_id=?",(iid,)).fetchall())
                reports=self.db.conn.execute("SELECT id FROM inspection_reports WHERE item_id=?",(iid,)).fetchall()
                for report in reports:
                    media_paths.extend(r[0] for r in self.db.conn.execute("SELECT file_path FROM inspection_photos WHERE report_id=?",(report["id"],)).fetchall())
                    self.db.conn.execute("DELETE FROM inspection_checks WHERE report_id=?",(report["id"],))
                    self.db.conn.execute("DELETE FROM inspection_photos WHERE report_id=?",(report["id"],))
                self.db.conn.execute("DELETE FROM inspection_reports WHERE item_id=?",(iid,))
                self.db.conn.execute("DELETE FROM returns WHERE item_id=?",(iid,))
                self.db.conn.execute("DELETE FROM sales_history WHERE item_id=?",(iid,))
                media_paths.append(str(QR_DIR/(row["code"]+".png")))
                self.db.conn.execute("DELETE FROM items WHERE id=?",(iid,))
            self.db.conn.commit()
            for p in media_paths:
                try:
                    path=Path(p)
                    if path.exists() and path.is_file(): path.unlink()
                except Exception: pass
            self.selected_id=None
            self.refresh()
            messagebox.showinfo("删除完成","已永久删除 {} 件商品及其关联记录。".format(len(rows)))
        except Exception as e:
            self.db.conn.rollback()
            messagebox.showerror("批量删除失败",str(e))
    def delete_selected_item(self):
        iid=self.get_selected()
        if iid is None:return
        row=self.db.conn.execute("SELECT code,brand,model,status FROM items WHERE id=?",(iid,)).fetchone()
        if not row:return
        history=self.db.conn.execute("SELECT COUNT(*) FROM sales_history WHERE item_id=?",(iid,)).fetchone()[0]
        if history or row["status"]=="已售":
            messagebox.showwarning("不能直接删除",
                "该商品已有销售历史或当前处于已售状态。为保留交易和分账记录，不能直接删除。\n如需处理，请使用退货或修改销售记录功能。")
            return
        if not messagebox.askyesno("确认删除",
            f"确定删除商品 {row['code']} · {row['brand'] or ''} {row['model']} 吗？\n\n删除后该商品的检测记录、照片关联和二维码关联也会一并清除，此操作不可撤销。"):
            return
        try:
            photo_paths=[r[0] for r in self.db.conn.execute("SELECT file_path FROM product_photos WHERE item_id=?",(iid,)).fetchall()]
            inspection=self.db.conn.execute("SELECT id FROM inspection_reports WHERE item_id=?",(iid,)).fetchone()
            inspection_paths=[]
            if inspection:
                inspection_paths=[r[0] for r in self.db.conn.execute("SELECT file_path FROM inspection_photos WHERE report_id=?",(inspection["id"],)).fetchall()]
            self.db.conn.execute("DELETE FROM items WHERE id=?",(iid,))
            self.db.conn.commit()
            qr_path=QR_DIR/(row["code"]+".png")
            for p in photo_paths+inspection_paths+[str(qr_path)]:
                try:
                    path=Path(p)
                    if path.exists():path.unlink()
                except Exception:pass
            self.selected_id=None
            self.refresh()
            messagebox.showinfo("删除完成","商品记录已删除。")
        except Exception as e:
            self.db.conn.rollback()
            messagebox.showerror("删除失败",str(e))

    def build_stock(self):
        bar=ttk.Frame(self.stock); bar.pack(fill="x",pady=(0,8))
        ttk.Label(bar,text="搜索").pack(side="left")
        self.search=tk.StringVar(); e=ttk.Entry(bar,textvariable=self.search,width=25); e.pack(side="left",padx=5); e.bind("<Return>",lambda _ : self.refresh_stock())
        self.filter=tk.StringVar(value="全部"); cb=ttk.Combobox(bar,textvariable=self.filter,values=["全部","在库","已售"],state="readonly",width=9); cb.pack(side="left")
        cb.bind("<<ComboboxSelected>>",lambda _ : self.refresh_stock())
        ttk.Button(bar,text="查询",command=self.refresh_stock).pack(side="left",padx=5)
        ttk.Button(bar,text="导入 Excel 进货清单",command=self.import_purchase_excel).pack(side="left",padx=8)
        ttk.Button(bar,text="修改采购",command=self.edit_purchase).pack(side="right",padx=3)
        ttk.Button(bar,text="登记/修改销售",command=self.sale_dialog).pack(side="right",padx=3)
        ttk.Button(bar,text="办理退货",command=self.return_dialog).pack(side="right",padx=3)
        ttk.Button(bar,text="添加实物照片",command=self.add_photos).pack(side="right",padx=3)
        ttk.Button(bar,text="生成商品二维码",command=self.make_qr).pack(side="right",padx=3)
        ttk.Button(bar,text="检测 / 打印报告",command=self.inspection_dialog).pack(side="right",padx=3)

        cols=("code","brand","model","category","lens","condition","purchase_date","cost","status","age","sale_price","profit")
        self.tree=ttk.Treeview(self.stock,columns=cols,show="headings",selectmode="extended",height=20)
        labels=["商品编号","品牌","机型","类型","镜头","成色","采购日期","总成本","状态","库龄","售价","利润"]
        widths=[140,75,130,85,115,70,95,90,65,60,85,85]
        for c,l,w in zip(cols,labels,widths): self.tree.heading(c,text=l); self.tree.column(c,width=w,anchor="center")
        self.tree.pack(fill="both",expand=True); self.tree.bind("<<TreeviewSelect>>",self.on_select); self.tree.bind("<<TreeviewSelect>>",lambda _ : self.update_selection_hint(),add="+"); self.tree.bind("<Double-1>",lambda _ : self.view_photos()); self.tree.bind("<Button-3>",self.on_stock_right_click)
        foot=ttk.Frame(self.stock); foot.pack(fill="x",pady=5)
        ttk.Label(foot,text="支持 Ctrl 多选、Shift 连选；选中商品后点击鼠标右键，可批量删除（包含已售商品）。",
                  foreground="#666").pack(side="left",padx=4)
        ttk.Button(foot,text="查看商品照片",command=self.view_photos).pack(side="right")

    def import_purchase_excel(self):
        path=filedialog.askopenfilename(title="选择进货 / 销售清单",filetypes=[("Excel 工作簿","*.xlsx *.xlsm")])
        if not path:return
        try:
            from openpyxl import load_workbook
        except ImportError:
            messagebox.showerror("缺少组件","Excel 导入组件未安装，请更新到包含 Excel 导入功能的版本。")
            return
        wb=None
        try:
            wb=load_workbook(path,data_only=True,read_only=True)
            ws=wb[wb.sheetnames[0]]
            headers={str(c.value).strip():c.column for c in ws[1] if c.value is not None}
            required=["进货产品名称","进货价格（元）"]
            if any(k not in headers for k in required):
                raise ValueError("未找到必需列：进货产品名称、进货价格（元）。请确认选择的是进货清单。")
            def cell(row,name):
                col=headers.get(name)
                return row[col-1] if col else None
            def money(value):
                try:return float(value) if value not in (None,"") else 0.0
                except (TypeError,ValueError):return 0.0
            def month_date(value):
                if hasattr(value,"strftime"):return value.strftime("%Y-%m-%d")
                raw=str(value or "").strip().replace("/","-").replace(".","-").strip("-")
                parts=raw.split("-")
                if len(parts)>=2 and parts[0].isdigit() and parts[1].isdigit():
                    return f"{int(parts[0]):04d}-{int(parts[1]):02d}-01"
                return date.today().isoformat()
            inserted=0;skipped=0;sold_count=0;review=[]
            self.db.conn.execute("BEGIN")
            for row_num,row in enumerate(ws.iter_rows(min_row=2,values_only=True),start=2):
                name=str(cell(row,"进货产品名称") or "").strip()
                price_value=cell(row,"进货价格（元）")
                date_source=cell(row,"日期")
                if not name or price_value in (None,"") or date_source in (None,""):continue
                source_key=f"excel_import:{Path(path).name}:{ws.title}:{row_num}"
                if self.db.conn.execute("SELECT 1 FROM items WHERE source_key=?",(source_key,)).fetchone():
                    skipped+=1;continue
                purchase_price=money(price_value)
                if purchase_price<=0:
                    review.append(f"第{row_num}行：采购价无效，已跳过");continue
                raw_j=str(cell(row,"销售状态") or "").strip()
                raw_k=str(cell(row,"上架情况") or "").strip()
                is_sold=(raw_j=="已售" or raw_k=="已售")
                sale_price=money(cell(row,"实际售出价格（元）"))
                ship=money(cell(row,"邮费（元）"))
                note=str(cell(row,"备注") or "").strip()
                date_value=month_date(cell(row,"日期"))
                if raw_j=="入库中":note=(note+"；" if note else "")+"原表状态：入库中（请核实到货）"
                if not is_sold and sale_price>0:
                    note=(note+"；" if note else "")+f"原表填写售出价¥{sale_price:.2f}，但J/K列未标记已售，暂按在库待核实"
                if is_sold and sale_price>0:
                    note=(note+"；" if note else "")+"原表未提供具体销售日期，暂以采购月份首日代填，需核实"
                d={"code":self.db.next_code(),"brand":"","model":name,"category":"待分类","lens":"",
                   "condition":"","test_note":"","source":"Excel清单导入","purchase_date":date_value,
                   "purchase_price":purchase_price,"repair_cost":0,"inbound_shipping":0,"other_cost":0,
                   "funding":"合伙资金","partner_ratio":40,"note":note,"status":"在库","source_key":source_key}
                keys=list(d)
                cur=self.db.conn.execute(f"INSERT INTO items({','.join(keys)}) VALUES({','.join('?' for _ in keys)})",[d[k] for k in keys])
                item_id=cur.lastrowid
                if is_sold:
                    self.db.conn.execute("UPDATE items SET status='已售',sale_date=?,sale_price=?,channel=?,outbound_shipping=? WHERE id=?",
                        (date_value,sale_price,"未注明",ship,item_id))
                    if sale_price>0:
                        item=self.db.conn.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone()
                        direct=self.db.cost(item);selling=ship
                        profit=sale_price-direct-selling
                        self.db.conn.execute("""INSERT INTO sales_history(item_id,code,sale_date,sale_price,channel,direct_cost,
                            selling_cost,profit,partner_ratio,returned) VALUES(?,?,?,?,?,?,?,?,?,0)""",
                            (item_id,d["code"],date_value,sale_price,"未注明",direct,selling,profit,40))
                    sold_count+=1
                inserted+=1
            self.db.conn.commit()
            self.refresh()
            messagebox.showinfo("清单导入完成",
                f"新增商品：{inserted} 条\n识别为已售：{sold_count} 条\n跳过重复：{skipped} 条"+
                (f"\n需检查：{len(review)} 条\n"+"\n".join(review[:8]) if review else "")+
                "\n\n商品编号由软件自动生成。导入商品统一设置为合伙资金、二哥利润分成 40%。")
        except Exception as e:
            try:self.db.conn.rollback()
            except Exception:pass
            messagebox.showerror("导入失败",str(e))
        finally:
            if wb:
                try:wb.close()
                except Exception:pass

    def build_buy(self):
        self.vars={}
        f=ttk.Frame(self.buy); f.pack(anchor="nw",fill="x")
        quick=ttk.LabelFrame(f,text="经典机型快速选择",padding=(12,10))
        quick.grid(row=0,column=0,columnspan=4,sticky="ew",padx=8,pady=(4,12))
        ttk.Label(quick,text="品牌").grid(row=0,column=0,padx=5,pady=5,sticky="e")
        self.preset_brand=tk.StringVar()
        brands=sorted({p[0] for p in CAMERA_PRESETS})
        self.preset_brand_box=ttk.Combobox(quick,textvariable=self.preset_brand,values=brands,width=18)
        self.preset_brand_box.grid(row=0,column=1,padx=5,pady=5,sticky="w")
        ttk.Label(quick,text="经典机型").grid(row=0,column=2,padx=5,pady=5,sticky="e")
        self.preset_model=tk.StringVar()
        self.preset_model_box=ttk.Combobox(quick,textvariable=self.preset_model,values=[p[1] for p in CAMERA_PRESETS],width=24)
        self.preset_model_box.grid(row=0,column=3,padx=5,pady=5,sticky="w")
        ttk.Button(quick,text="应用机型模板",command=self.apply_camera_preset).grid(row=0,column=4,padx=8,pady=5)
        ttk.Label(quick,text="选择机型后自动填写品牌、类型和常见镜头；未收录机型仍可手动输入。",foreground="#777568").grid(row=1,column=0,columnspan=5,sticky="w",padx=5,pady=(3,0))
        self.preset_brand_box.bind("<<ComboboxSelected>>",self.on_preset_brand)
        self.preset_model_box.bind("<<ComboboxSelected>>",self.apply_camera_preset)
        fields=[("商品编号（自动生成）","code",""),("品牌","brand",""),("机型（必填）","model",""),("类型","category","35mm 单反"),("镜头","lens",""),("成色","condition",""),("检测情况","test_note",""),("货源","source",""),("采购日期","purchase_date",date.today().isoformat()),("采购价","purchase_price","0"),("维修整理费","repair_cost","0"),("入库运费","inbound_shipping","0"),("其他成本","other_cost","0"),("资金来源","funding","合伙资金"),("二哥利润分成比例（%）","partner_ratio","40"),("备注","note","")]
        self.lens_box=None
        for i,(label,key,default) in enumerate(fields):
            r=i//2+1; c=(i%2)*2
            ttk.Label(f,text=label).grid(row=r,column=c,sticky="e",padx=8,pady=6)
            v=tk.StringVar(value=default); self.vars[key]=v
            if key=="funding": ttk.Combobox(f,textvariable=v,values=["合伙资金","本人自有资金","其他"],width=35).grid(row=r,column=c+1,sticky="w",padx=5,pady=6)
            elif key=="lens":
                self.lens_box=ttk.Combobox(f,textvariable=v,values=["机身单机"],width=35)
                self.lens_box.grid(row=r,column=c+1,sticky="w",padx=5,pady=6)
            else: ttk.Entry(f,textvariable=v,width=38).grid(row=r,column=c+1,sticky="w",padx=5,pady=6)
        ttk.Button(f,text="生成编号",command=self.fill_code).grid(row=9,column=3,sticky="w",padx=5)
        ttk.Button(f,text="确认采购入库",command=self.add_purchase).grid(row=10,column=1,sticky="w",padx=5,pady=14)
        ttk.Label(f,text=f"分账规则：采购日期早于 {CUTOFF} 的商品按个人商品记录；此后合伙资金商品默认二哥 40%、本人 60%。可按实际资金来源调整。",foreground="#777568").grid(row=11,column=0,columnspan=4,sticky="w",padx=8)

    def on_preset_brand(self,_event=None):
        brand=self.preset_brand.get().strip()
        models=[p[1] for p in CAMERA_PRESETS if p[0]==brand]
        self.preset_model_box.configure(values=models)
        if models:
            self.preset_model.set(models[0])
            self.apply_camera_preset()

    def apply_camera_preset(self,_event=None):
        model=self.preset_model.get().strip(); brand=self.preset_brand.get().strip()
        match=next((p for p in CAMERA_PRESETS if p[1]==model and (not brand or p[0]==brand)),None)
        if not match: match=next((p for p in CAMERA_PRESETS if p[1]==model),None)
        if not match: return
        brand,model,category,default_lens,lenses=match
        self.preset_brand.set(brand); self.preset_model.set(model)
        self.vars["brand"].set(brand); self.vars["model"].set(model)
        self.vars["category"].set(category); self.vars["lens"].set(default_lens)
        self.lens_box.configure(values=lenses)
    def build_month(self):
        f=ttk.Frame(self.month); f.pack(fill="x",pady=8)
        ttk.Label(f,text="月份（YYYY-MM）").pack(side="left")
        self.month_var=tk.StringVar(value=date.today().strftime("%Y-%m"))
        ttk.Entry(f,textvariable=self.month_var,width=14).pack(side="left",padx=6)
        ttk.Button(f,text="生成报表",command=self.refresh_month).pack(side="left")
        self.report_labels={}
        grid=ttk.Frame(self.month); grid.pack(fill="x",pady=12)
        keys=["销售额","商品成本","商品毛利","毛利率","销售相关费用","经营费用","净利润","二哥应占商品利润","本人应占商品利润","成交台数"]
        for i,k in enumerate(keys):
            box=ttk.LabelFrame(grid,text=k,padding=(16,13)); box.grid(row=i//2,column=i%2,sticky="nsew",padx=6,pady=6)
            v=ttk.Label(box,text="—",font=("Microsoft YaHei UI",14,"bold"),foreground=self.colors["green"]);v.pack(anchor="w");self.report_labels[k]=v
        for c in range(2):grid.columnconfigure(c,weight=1)
        ttk.Label(self.month,text="说明：毛利率 = 商品毛利 ÷ 销售额；净利润 = 商品毛利 − 销售相关费用 − 本月登记经营费用。退货订单从销售报表剔除，退货记录保留。",foreground="#666",wraplength=950).pack(anchor="w",pady=8)

    def build_partner(self):
        f=ttk.Frame(self.partner);f.pack(fill="x",pady=6)
        self.cap_date=tk.StringVar(value=date.today().isoformat());self.cap_type=tk.StringVar(value="二哥追加投资")
        self.cap_amount=tk.StringVar(value="0");self.cap_note=tk.StringVar()
        for i,(lab,var) in enumerate([("日期",self.cap_date),("类型",self.cap_type),("金额",self.cap_amount),("备注",self.cap_note)]):
            ttk.Label(f,text=lab).grid(row=0,column=i*2,sticky="e",padx=4)
            if lab=="类型": ttk.Combobox(f,textvariable=var,values=["二哥追加投资","退还投资本金","已支付二哥分红","已支付本人分红"],width=18).grid(row=0,column=i*2+1,padx=4)
            else: ttk.Entry(f,textvariable=var,width=17).grid(row=0,column=i*2+1,padx=4)
        ttk.Button(f,text="登记资金变动",command=self.add_capital).grid(row=1,column=1,pady=10)
        self.cap_summary=ttk.Label(self.partner,text="",font=("Microsoft YaHei UI",12,"bold"));self.cap_summary.pack(anchor="w",pady=6)
        self.cap_tree=ttk.Treeview(self.partner,columns=("date","type","amount","note"),show="headings",height=14)
        for c,l,w in [("date","日期",130),("type","类型",180),("amount","金额",130),("note","备注",500)]:
            self.cap_tree.heading(c,text=l);self.cap_tree.column(c,width=w)
        self.cap_tree.pack(fill="both",expand=True,pady=8)
        ttk.Label(self.partner,text="分账说明：商品销售后，按该商品采购记录中的二哥分成比例计算商品实际利润；个人采购商品比例为 0%。负利润也按相同比例承担。资金变动表只记录本金及实际分红支付，不会自动转账。",foreground="#666",wraplength=1050).pack(anchor="w",pady=6)

    def fill_code(self):
        self.vars["code"].set(self.db.next_code())

    def get_selected(self):
        sel=self.tree.selection()
        if not sel: messagebox.showwarning("提示","请先选择商品"); return None
        self.selected_id=int(sel[0]);return self.selected_id

    def on_select(self,_):
        sel=self.tree.selection()
        if sel:self.selected_id=int(sel[0])

    def add_purchase(self):
        try:
            v=self.vars; model=v["model"].get().strip()
            if not model: raise ValueError("请填写机型")
            pdate=v["purchase_date"].get().strip()
            ratio=float(v["partner_ratio"].get() or 0)
            if pdate < CUTOFF or v["funding"].get()=="本人自有资金": ratio=0
            elif v["funding"].get()=="合伙资金" and ratio==0: ratio=40
            if not 0<=ratio<=100: raise ValueError("二哥分成比例应为 0–100")
            code=v["code"].get().strip() or self.db.next_code()
            d={k:v[k].get().strip() for k in ("brand","model","category","lens","condition","test_note","source","purchase_date","funding","note")}
            d.update(code=code,partner_ratio=ratio)
            for k in ("purchase_price","repair_cost","inbound_shipping","other_cost"): d[k]=float(v[k].get() or 0)
            if min(d["purchase_price"],d["repair_cost"],d["inbound_shipping"],d["other_cost"])<0: raise ValueError("成本不能为负数")
            self.db.purchase(d);messagebox.showinfo("入库成功",f"商品编号：{code}\n二哥分成比例：{ratio:.0f}%")
            self.vars["code"].set("");self.vars["model"].set("");self.refresh()
        except sqlite3.IntegrityError:messagebox.showerror("编号重复","商品编号已存在，请重新生成。")
        except Exception as e:messagebox.showerror("入库失败",str(e))

    def edit_purchase(self):
        iid=self.get_selected()
        if iid is None:return
        r=self.db.conn.execute("SELECT * FROM items WHERE id=?",(iid,)).fetchone()
        win=tk.Toplevel(self);win.title("修改采购记录");win.resizable(False,False);win.transient(self);win.grab_set()
        fields=[("商品编号","code"),("品牌","brand"),("机型","model"),("类型","category"),("镜头","lens"),("成色","condition"),
          ("检测情况","test_note"),("货源","source"),("采购日期","purchase_date"),("采购价","purchase_price"),
          ("维修整理费","repair_cost"),("入库运费","inbound_shipping"),("其他成本","other_cost"),("资金来源","funding"),
          ("二哥分成比例%","partner_ratio"),("备注","note")]
        vv={}
        for i,(lab,key) in enumerate(fields):
            ttk.Label(win,text=lab).grid(row=i,column=0,sticky="e",padx=6,pady=4)
            vv[key]=tk.StringVar(value=str(r[key] or ""))
            ttk.Entry(win,textvariable=vv[key],width=34).grid(row=i,column=1,padx=6,pady=4)
        def save():
            try:
                d={k:vv[k].get().strip() for _,k in fields}
                for k in ("purchase_price","repair_cost","inbound_shipping","other_cost","partner_ratio"):d[k]=float(d[k] or 0)
                if d["purchase_date"]<CUTOFF or d["funding"]=="本人自有资金":d["partner_ratio"]=0
                self.db.purchase(d,iid);win.destroy();self.refresh()
            except Exception as e:messagebox.showerror("修改失败",str(e))
        ttk.Button(win,text="保存修改",command=save).grid(row=len(fields),column=1,sticky="e",pady=10)

    def sale_dialog(self):
        iid=self.get_selected()
        if iid is None:return
        r=self.db.conn.execute("SELECT * FROM items WHERE id=?",(iid,)).fetchone()
        if r["status"]=="在库": title="登记销售"; defaults={"sale_date":date.today().isoformat(),"sale_price":"0","channel":"闲鱼","platform_fee":"0","outbound_shipping":"0","aftersale_loss":"0"}
        else: title="修改销售记录"; defaults={k:str(r[k] or "") for k in ("sale_date","sale_price","channel","platform_fee","outbound_shipping","aftersale_loss")}
        win=tk.Toplevel(self);win.title(title);win.resizable(False,False);win.transient(self);win.grab_set()
        ttk.Label(win,text=f"{r['code']} · {r['brand'] or ''} {r['model']}").grid(row=0,column=0,columnspan=2,padx=10,pady=10)
        vv={}
        for i,(lab,key) in enumerate([("销售日期","sale_date"),("实际售价","sale_price"),("销售渠道","channel"),("平台费用","platform_fee"),("出库运费","outbound_shipping"),("售后损失","aftersale_loss")],1):
            ttk.Label(win,text=lab).grid(row=i,column=0,sticky="e",padx=8,pady=5)
            vv[key]=tk.StringVar(value=defaults[key]);ttk.Entry(win,textvariable=vv[key],width=28).grid(row=i,column=1,padx=8,pady=5)
        def save():
            try:
                d={"sale_date":vv["sale_date"].get().strip(),"channel":vv["channel"].get().strip()}
                for k in ("sale_price","platform_fee","outbound_shipping","aftersale_loss"):d[k]=float(vv[k].get() or 0)
                if d["sale_price"]<=0:raise ValueError("售价必须大于 0")
                if min(d["platform_fee"],d["outbound_shipping"],d["aftersale_loss"])<0:raise ValueError("费用不能为负")
                if r["status"]=="在库":self.db.sell(iid,d)
                else:self.db.edit_sale(iid,d)
                win.destroy();self.refresh()
            except Exception as e:messagebox.showerror("保存失败",str(e))
        ttk.Button(win,text="保存",command=save).grid(row=7,column=1,sticky="e",padx=8,pady=10)

    def return_dialog(self):
        iid=self.get_selected()
        if iid is None:return
        r=self.db.conn.execute("SELECT * FROM items WHERE id=?",(iid,)).fetchone()
        if r["status"]!="已售":messagebox.showwarning("提示","只有已售商品可以办理退货");return
        win=tk.Toplevel(self);win.title("办理退货");win.resizable(False,False);win.transient(self);win.grab_set()
        vals={}
        for i,(lab,key,default) in enumerate([("退货日期","date",date.today().isoformat()),("退货原因","reason","买家退货"),("退款金额","refund",str(r["sale_price"] or 0)),("备注","note","")]):
            ttk.Label(win,text=lab).grid(row=i,column=0,sticky="e",padx=8,pady=6)
            vals[key]=tk.StringVar(value=default);ttk.Entry(win,textvariable=vals[key],width=32).grid(row=i,column=1,padx=8,pady=6)
        def save():
            try:
                refund=float(vals["refund"].get() or 0)
                if refund<0:raise ValueError("退款金额不能为负")
                if not messagebox.askyesno("确认退货", "退货后商品将恢复为在库，原销售记录会保留并从销售报表剔除。继续吗？"):return
                self.db.return_item(iid,vals["date"].get().strip(),vals["reason"].get().strip(),refund,vals["note"].get().strip())
                win.destroy();self.refresh()
            except Exception as e:messagebox.showerror("退货失败",str(e))
        ttk.Button(win,text="确认退货",command=save).grid(row=4,column=1,sticky="e",pady=10)

    def inspection_dialog(self):
        iid=self.get_selected()
        if iid is None:return
        item=self.db.conn.execute("SELECT * FROM items WHERE id=?",(iid,)).fetchone()
        result=self.db.get_inspection(iid)
        if result[0] is None:
            meta={"inspection_date":date.today().isoformat(),"body_serial":"","lens_serial":"",
                  "grade":item["condition"] or "","film_test":"未进行胶卷实拍验证",
                  "conclusion":"","general_note":""}
            checks=result[1]; photos=[]; report_id=None
        else:
            report,checks,photos=result
            meta={k:report[k] or "" for k in ("inspection_date","body_serial","lens_serial","grade","film_test","conclusion","general_note")}
            report_id=report["id"]
        if not checks: checks=inspection_template(item["category"],item["lens"])
        checks=[dict(c) for c in checks]
        win=tk.Toplevel(self);win.title(f"检测报告 · {item['code']} · {item['model']}")
        # 根据当前屏幕分辨率自适应，避免高 DPI / 小屏幕下编辑区和底部按钮被窗口裁切
        win.update_idletasks()
        sw,sh=win.winfo_screenwidth(),win.winfo_screenheight()
        ww=max(760,min(1080,sw-80));wh=max(540,min(780,sh-100))
        win.geometry(f"{ww}x{wh}+{max(0,(sw-ww)//2)}+{max(0,(sh-wh)//2)}")
        win.minsize(min(760,ww),min(540,wh));win.resizable(True,True);win.transient(self)
        head=ttk.Frame(win,padding=10);head.pack(fill="x")
        ttk.Label(head,text=f"{item['code']}  |  {item['brand'] or ''} {item['model']}  |  {item['lens'] or '机身单机'}",
                  font=("Microsoft YaHei UI",11,"bold")).grid(row=0,column=0,columnspan=6,sticky="w",pady=(0,8))
        fields=[("检测日期","inspection_date"),("机身序列号","body_serial"),("镜头序列号","lens_serial"),
                ("外观成色","grade"),("胶卷实拍验证","film_test")]
        vv={}
        for i,(label,key) in enumerate(fields):
            row=1+i//3; col=(i%3)*2
            ttk.Label(head,text=label).grid(row=row,column=col,sticky="e",padx=4,pady=4)
            vv[key]=tk.StringVar(value=meta[key])
            if key=="film_test":
                widget=ttk.Combobox(head,textvariable=vv[key],values=["未进行胶卷实拍验证","已装卷试拍，未检查底片","已装卷试拍并检查底片","仅做空机功能测试"],width=27)
            else: widget=ttk.Entry(head,textvariable=vv[key],width=27)
            widget.grid(row=row,column=col+1,sticky="w",padx=4,pady=4)
        body=ttk.Frame(win,padding=(10,0,10,8));body.pack(fill="both",expand=True)
        ttk.Label(body,text="检测项目（先选中一项，再选择检测结果并填写瑕疵说明；点击下方按钮确认）",
                  foreground=self.colors["green"],font=("Microsoft YaHei UI",10,"bold")).pack(anchor="w",pady=5)
        cols=("section","item","status","note")
        tree_frame=ttk.Frame(body);tree_frame.pack(fill="both",expand=True)
        tree=ttk.Treeview(tree_frame,columns=cols,show="headings",height=8)
        for c,l,w in [("section","分类",115),("item","检测项目",310),("status","结果",100),("note","瑕疵 / 说明",390)]:
            tree.heading(c,text=l);tree.column(c,width=w,anchor="w")
        tree_scroll=ttk.Scrollbar(tree_frame,orient="vertical",command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        tree.pack(side="left",fill="both",expand=True);tree_scroll.pack(side="right",fill="y")
        def fill_tree(select=None):
            for x in tree.get_children():tree.delete(x)
            for n,c in enumerate(checks):
                tree.insert("","end",iid=str(n),values=(c["section"],c["item"],c["status"],c["note"]))
            if select is not None and str(select) in tree.get_children():
                tree.selection_set(str(select));tree.see(str(select))
        fill_tree()
        edit=ttk.LabelFrame(body,text="当前项目记录",padding=8);edit.pack(fill="x",pady=7)
        current=tk.StringVar(value="");status=tk.StringVar(value="未检测")
        note=tk.StringVar(value="");method=tk.StringVar(value="")
        ttk.Label(edit,textvariable=current,foreground=self.colors["green"]).grid(row=0,column=0,columnspan=4,sticky="w",pady=3)
        ttk.Label(edit,text="检测结果").grid(row=1,column=0,sticky="e",padx=4)
        ttk.Combobox(edit,textvariable=status,values=["正常","轻微瑕疵","存在问题","未检测","不适用"],state="readonly",width=14).grid(row=1,column=1,sticky="w",padx=4)
        ttk.Label(edit,text="瑕疵/说明").grid(row=1,column=2,sticky="e",padx=4)
        ttk.Entry(edit,textvariable=note,width=55).grid(row=1,column=3,sticky="ew",padx=4)
        ttk.Label(edit,text="检测方法/条件").grid(row=2,column=0,sticky="e",padx=4,pady=4)
        ttk.Entry(edit,textvariable=method,width=75).grid(row=2,column=1,columnspan=3,sticky="ew",padx=4,pady=4)
        edit.columnconfigure(3,weight=1)
        selected={"index":None}
        def on_check_select(_event=None):
            sel=tree.selection()
            if not sel:return
            previous=selected["index"]
            if previous is not None:
                checks[previous]["status"]=status.get()
                checks[previous]["note"]=note.get().strip()
                checks[previous]["method"]=method.get().strip()
            n=int(sel[0]);selected["index"]=n;c=checks[n]
            current.set(c["section"]+" / "+c["item"]);status.set(c["status"]);note.set(c["note"]);method.set(c["method"])
        def update_check():
            nonlocal report_id
            n=selected["index"]
            if n is None:return
            checks[n]["status"]=status.get();checks[n]["note"]=note.get().strip();checks[n]["method"]=method.get().strip()
            tree.item(str(n),values=(checks[n]["section"],checks[n]["item"],checks[n]["status"],checks[n]["note"]))
            # Confirming a test item immediately persists this product's entire inspection report.
            m={k:vv[k].get().strip() for k in vv}
            m["conclusion"]=conclusion.get().strip();m["general_note"]=general.get().strip()
            report_id=self.db.save_inspection(iid,m,checks)
        tree.bind("<<TreeviewSelect>>",on_check_select)
        rowbar=ttk.Frame(body);rowbar.pack(fill="x")
        ttk.Button(rowbar,text="确认并保存当前项目结果",command=update_check).pack(side="left",padx=3)
        ttk.Button(rowbar,text="添加瑕疵照片",command=lambda:add_photo()).pack(side="left",padx=3)
        photo_label=ttk.Label(rowbar,text=f"已添加瑕疵照片：{len(photos)} 张",foreground="#777568");photo_label.pack(side="left",padx=10)
        note_box=ttk.LabelFrame(body,text="外观瑕疵与综合说明（客户可见）",padding=6);note_box.pack(fill="x",pady=6)
        conclusion=tk.StringVar(value=meta["conclusion"]);general=tk.StringVar(value=meta["general_note"])
        ttk.Label(note_box,text="主要瑕疵").grid(row=0,column=0,sticky="e",padx=4)
        ttk.Entry(note_box,textvariable=conclusion,width=65).grid(row=0,column=1,sticky="ew",padx=4)
        ttk.Label(note_box,text="补充说明").grid(row=1,column=0,sticky="e",padx=4)
        ttk.Entry(note_box,textvariable=general,width=65).grid(row=1,column=1,sticky="ew",padx=4)
        note_box.columnconfigure(1,weight=1)
        def add_photo():
            nonlocal report_id,photos
            if report_id is None:
                m={k:vv[k].get().strip() for k in vv};m.update(conclusion=conclusion.get().strip(),general_note=general.get().strip())
                update_check()
                report_id=self.db.save_inspection(iid,m,checks)
            paths=filedialog.askopenfilenames(parent=win,title="选择瑕疵或实物照片",
                filetypes=[("图片","*.jpg *.jpeg *.png *.webp *.bmp"),("所有文件","*.*")])
            if not paths:return
            try:
                for p in paths:self.db.add_inspection_photo(report_id,p)
                result=self.db.get_inspection(iid);photos=result[2]
                photo_label.config(text=f"已添加瑕疵照片：{len(photos)} 张")
            except Exception as e:messagebox.showerror("照片添加失败",str(e),parent=win)
        def collect_meta():
            update_check()
            m={k:vv[k].get().strip() for k in vv}
            m["conclusion"]=conclusion.get().strip();m["general_note"]=general.get().strip()
            return m
        def save_only():
            try:
                nonlocal report_id
                report_id=self.db.save_inspection(iid,collect_meta(),checks)
                messagebox.showinfo("保存成功","检测记录已保存到该商品档案。",parent=win)
            except Exception as e:messagebox.showerror("保存失败",str(e),parent=win)
        def export_pdf():
            try:
                nonlocal report_id
                report_id=self.db.save_inspection(iid,collect_meta(),checks)
                result=self.db.get_inspection(iid);report,stored_checks,stored_photos=result
                target=filedialog.asksaveasfilename(parent=win,title="导出客户版检测报告 PDF",
                    defaultextension=".pdf",initialfile=f"{item['code']}_检测报告.pdf",filetypes=[("PDF 文件","*.pdf")])
                if not target:return
                build_inspection_pdf(item,report,stored_checks,stored_photos,target)
                messagebox.showinfo("PDF已生成",f"客户版检测报告已生成：\n{target}\n不包含采购价、销售价及利润。",parent=win)
                if messagebox.askyesno("打开报告","是否立即打开 PDF 预览/打印？",parent=win):
                    if sys.platform.startswith("win"):os.startfile(target)
                    else:messagebox.showinfo("报告路径",target,parent=win)
            except Exception as e:messagebox.showerror("生成失败",str(e),parent=win)
        def print_report():
            """先保存当前编辑内容，再调用商品列表通用PDF生成流程。"""
            try:
                nonlocal report_id
                report_id=self.db.save_inspection(iid,collect_meta(),checks)
                self.generate_inspection_pdf(iid)
            except Exception as e:
                messagebox.showerror("生成PDF失败",str(e),parent=win)
        def close_inspection():
            try:
                self.db.save_inspection(iid,collect_meta(),checks)
            except Exception as e:
                if not messagebox.askyesno("保存失败","关闭前自动保存失败："+str(e)+"\n仍要关闭窗口吗？",parent=win):return
            win.destroy()
        win.protocol("WM_DELETE_WINDOW",close_inspection)
        bottom=ttk.Frame(win,padding=10);bottom.pack(fill="x")
        ttk.Label(bottom,text="提示：未检测项目不会自动判定正常；测速、测光准确性和胶卷实拍请注明实际验证方式。",
                  foreground="#8a5a00").pack(side="left")
        ttk.Button(bottom,text="保存检测记录",command=save_only).pack(side="right",padx=4)
        ttk.Button(bottom,text="导出 PDF",command=export_pdf).pack(side="right",padx=4)
        ttk.Button(bottom,text="生成PDF并打开文件",command=print_report).pack(side="right",padx=4)
        if tree.get_children():
            tree.selection_set("0");tree.focus("0");on_check_select()

    def add_photos(self):
        iid=self.get_selected()
        if iid is None:return
        paths=filedialog.askopenfilenames(title="选择商品实物照片",filetypes=[("图片","*.jpg *.jpeg *.png *.webp *.bmp"),("所有文件","*.*")])
        if not paths:return
        try:
            for p in paths:self.db.add_photo(iid,p)
            messagebox.showinfo("完成",f"已添加 {len(paths)} 张照片");self.view_photos()
        except Exception as e:messagebox.showerror("照片添加失败",str(e))

    def view_photos(self):
        iid=self.get_selected()
        if iid is None:return
        rows=self.db.conn.execute("SELECT * FROM product_photos WHERE item_id=? ORDER BY id",(iid,)).fetchall()
        if not rows:messagebox.showinfo("照片","该商品尚未添加照片");return
        win=tk.Toplevel(self);win.title("商品实物照片");win.geometry("620x420")
        lb=tk.Listbox(win,width=90,height=18);lb.pack(fill="both",expand=True,padx=10,pady=10)
        for r in rows:lb.insert("end",r["file_path"])
        def open_file():
            if not lb.curselection():return
            p=lb.get(lb.curselection()[0])
            if Path(p).exists():
                if sys.platform.startswith("win"):os.startfile(p)
                else:messagebox.showinfo("照片路径",p)
            else:messagebox.showwarning("照片缺失","文件不存在，请检查照片文件夹。")
        ttk.Button(win,text="打开选中照片",command=open_file).pack(pady=8)

    def make_qr(self):
        iid=self.get_selected()
        if iid is None:return
        r=self.db.conn.execute("SELECT * FROM items WHERE id=?",(iid,)).fetchone()
        try:
            import qrcode
            QR_DIR.mkdir(exist_ok=True)
            path=QR_DIR/(r["code"]+".png")
            qrcode.make(f"雾雨中古铺子|商品编号:{r['code']}|机型:{r['brand'] or ''} {r['model']}").save(path)
            if sys.platform.startswith("win"):os.startfile(path)
            messagebox.showinfo("二维码已生成",f"商品二维码已保存：\n{path}\n扫码内容为商品编号和机型。")
        except ImportError:messagebox.showerror("缺少组件","二维码组件未安装。请重新下载 2.0 版本，或联系维护者重新编译。")
        except Exception as e:messagebox.showerror("生成失败",str(e))

    def add_capital(self):
        try:
            amount=float(self.cap_amount.get() or 0)
            if amount<=0:raise ValueError("金额必须大于 0")
            self.db.conn.execute("INSERT INTO capital_ledger(entry_date,entry_type,amount,note) VALUES(?,?,?,?)",
                (self.cap_date.get().strip(),self.cap_type.get(),amount,self.cap_note.get().strip()))
            self.db.conn.commit();self.cap_amount.set("0");self.cap_note.set("");self.refresh_partner()
        except Exception as e:messagebox.showerror("登记失败",str(e))

    def refresh_partner(self):
        for x in self.cap_tree.get_children():self.cap_tree.delete(x)
        rows=self.db.conn.execute("SELECT * FROM capital_ledger ORDER BY id DESC").fetchall()
        invested=0
        paid_profit=0
        for r in rows:
            if r["entry_type"] in ("二哥投资本金","二哥追加投资"): invested += float(r["amount"] or 0)
            elif r["entry_type"]=="退还投资本金": invested -= float(r["amount"] or 0)
            elif r["entry_type"]=="已支付二哥分红": paid_profit += float(r["amount"] or 0)
            self.cap_tree.insert("","end",values=(r["entry_date"],r["entry_type"],f"{r['amount']:.2f}",r["note"]))
        partner_items=self.db.conn.execute("SELECT * FROM items WHERE funding='合伙资金' AND COALESCE(partner_ratio,0)>0").fetchall()
        purchase_out=sum(self.db.cost(r) for r in partner_items)
        sales_in=sum(float(r["sale_price"] or 0) for r in partner_items if r["status"]=="已售")
        sales_cost=sum(float(r["platform_fee"] or 0)+float(r["outbound_shipping"] or 0)+float(r["aftersale_loss"] or 0)
                        for r in partner_items if r["status"]=="已售")
        refund_out=self.db.conn.execute("SELECT COALESCE(SUM(r.refund_amount),0) FROM returns r JOIN items i ON i.id=r.item_id WHERE i.funding='合伙资金'").fetchone()[0]
        available=invested-purchase_out+sales_in-sales_cost-refund_out-paid_profit
        self.cap_summary.config(text=f"二哥未退本金：¥{invested:,.2f}；合伙资金累计采购：¥{purchase_out:,.2f}；销售回款：¥{sales_in:,.2f}；退货退款：¥{refund_out:,.2f}；已付二哥分红：¥{paid_profit:,.2f}；合伙资金可用余额（估算）：¥{available:,.2f}")

    def refresh_month(self):
        month=self.month_var.get().strip()
        if len(month)!=7 or month[4]!="-":messagebox.showerror("月份格式","请输入 YYYY-MM，例如 2026-12");return
        try:r=self.db.report(month)
        except Exception as e:messagebox.showerror("报表失败",str(e));return
        for k,v in r.items():
            self.report_labels[k].config(text=(f"{v:.2f}%" if k=="毛利率" else f"¥{v:,.2f}" if k!="成交台数" else str(v)))
    def refresh_stock(self):
        for x in self.tree.get_children():self.tree.delete(x)
        for r in self.db.items(self.search.get().strip(),self.filter.get()):
            age=""
            if r["status"]=="在库" and r["purchase_date"]:
                try:age=max(0,(date.today()-date.fromisoformat(r["purchase_date"][:10])).days)
                except:pass
            self.tree.insert("","end",iid=str(r["id"]),values=(r["code"],r["brand"],r["model"],r["category"],r["lens"],r["condition"],r["purchase_date"],f"{self.db.cost(r):.2f}",r["status"],age,r["sale_price"] or "",f"{self.db.profit(r):.2f}" if r["status"]=="已售" else ""))
        for iid in self.tree.get_children():
            try:
                age=int(self.tree.item(iid,"values")[9])
                if age>=60:self.tree.item(iid,tags=("old60",))
                elif age>=45:self.tree.item(iid,tags=("old45",))
            except:pass
        self.tree.tag_configure("old60",foreground="#c0392b");self.tree.tag_configure("old45",foreground="#b9770e")

    def refresh(self):
        rows=self.db.conn.execute("SELECT * FROM items").fetchall()
        stock=[r for r in rows if r["status"]=="在库"];sold=[r for r in rows if r["status"]=="已售"]
        today=date.today().strftime("%Y-%m")
        rep=self.db.report(today)
        capital=self.db.conn.execute("SELECT COALESCE(SUM(CASE WHEN entry_type IN ('二哥投资本金','二哥追加投资') THEN amount WHEN entry_type='退还投资本金' THEN -amount ELSE 0 END),0) FROM capital_ledger").fetchone()[0]
        partner_items=[r for r in rows if r["funding"]=="合伙资金" and float(r["partner_ratio"] or 0)>0]
        partner_purchase=sum(self.db.cost(r) for r in partner_items)
        partner_sales=sum(float(r["sale_price"] or 0) for r in partner_items if r["status"]=="已售")
        partner_selling=sum(sum(float(r[k] or 0) for k in ("platform_fee","outbound_shipping","aftersale_loss"))
                            for r in partner_items if r["status"]=="已售")
        partner_refunds=self.db.conn.execute("SELECT COALESCE(SUM(r.refund_amount),0) FROM returns r JOIN items i ON i.id=r.item_id WHERE i.funding='合伙资金'").fetchone()[0]
        paid_partner=self.db.conn.execute("SELECT COALESCE(SUM(amount),0) FROM capital_ledger WHERE entry_type='已支付二哥分红'").fetchone()[0]
        available=capital-partner_purchase+partner_sales-partner_selling-partner_refunds-paid_partner
        vals={"商品总数":len(rows),"在库数量":len(stock),"已售数量":len(sold),"库存成本":sum(self.db.cost(r) for r in stock),
          "累计销售额":sum(float(r["sale_price"] or 0) for r in sold),"累计商品毛利":sum(self.db.profit(r) for r in sold),
          "本月销售额":rep["销售额"],"本月净利润":rep["净利润"],"合伙资金可用余额（估算）":available}
        for k,v in vals.items():self.stat[k].config(text=f"¥{v:,.2f}" if k in ("库存成本","累计销售额","累计商品毛利","本月销售额","本月净利润","合伙资金可用余额（估算）") else str(v))
        self.refresh_stock();self.refresh_month();self.refresh_partner()

    def backup(self):
        target=filedialog.asksaveasfilename(title="备份数据库和商品照片",defaultextension=".zip",initialfile=f"雾雨进销存备份_{date.today():%Y%m%d}.zip",filetypes=[("ZIP 备份","*.zip")])
        if not target:return
        try:
            self.db.conn.commit()
            with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as z:
                z.write(DB_PATH,DB_NAME)
                for folder in (PHOTO_DIR,QR_DIR,INSPECTION_DIR):
                    if folder.exists():
                        for p in folder.rglob("*"):
                            if p.is_file():z.write(p,p.relative_to(DATA_DIR))
            messagebox.showinfo("备份完成",f"数据库、照片及二维码已备份：\n{target}")
        except Exception as e:messagebox.showerror("备份失败",str(e))

    def export_csv(self):
        target=filedialog.asksaveasfilename(title="导出商品记录",defaultextension=".csv",initialfile="雾雨商品记录.csv",filetypes=[("CSV","*.csv")])
        if not target:return
        rows=self.db.items()
        with open(target,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f)
            if rows:
                w.writerow(rows[0].keys())
                for r in rows:w.writerow([r[k] for k in r.keys()])
        messagebox.showinfo("导出完成",f"已导出 {len(rows)} 条商品记录。")

    def close(self):
        try: self.source_radar.close()
        except Exception: pass
        self.db.conn.close();self.destroy()

if __name__=="__main__":
    App().mainloop()
