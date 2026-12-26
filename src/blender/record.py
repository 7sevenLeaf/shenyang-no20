doc=bpy.data.texts.new('建模依据与视角')
doc.write("""沈阳市第二十中学   北五马路41号
按 2020 至 2024 年间公开照片中的校园风貌搭建，不对应某一天的现状。按左右方向键切换位置，时间轴第 1 至 33 帧各对应一个机位。按小键盘 0 回到相机，按 F12 出图。以下编号与帧号相同。
主楼轮廓依据沈阳市文保图第22–23页，用图上标注距离和影像像素比例交叉估算。取主楼临街面为前，局部 +X 通向柳州街，局部 +Y 指向北五马路。红楼轴线与真北约相差29度。教学楼层高、屋面背侧、围墙、侧楼、球场划线、绿化、雕塑、装饰文字及材料均有推估，房间分布、两处图书角的接入位置、教学楼和场馆之间的路线均为推定。仅还原有参考依据的典型空间、主要公共楼层及部分辅助用房。街景用于补足窗外视野，未复刻周边每幢楼。美术教室、录播教室、演播厅根据校园介绍设置，位置、布置与设备均为示意。陀螺园内的雕塑造型和方位为推估。纸面展板、阅读短文和线描由项目自行排印，用于示意。不可用于工程放样或实际通行指引。
相机、日照、曝光和街景会随帧号自动调整。工程中的窗扇、书架和课桌共用网格。按 Shift + 反引号进入 Blender 行走模式，或访问网页版直接漫游。
https://7sevenleaf.github.io/shenyang-no20/
课堂、图书馆与体育馆
https://www.sohu.com/a/509548762_120653457
https://www.sohu.com/a/346341833_692160
走廊、中厅与礼堂
https://mt.sohu.com/20161204/n474890246.shtml
https://www.ciid.com.cn/news/news_info?article_id=1132
https://www.sohu.com/a/428344131_692160
北侧历史立面与两处图书角
https://rmda.kulib.kyoto-u.ac.jp/item/rb00030558
https://bkso.baidu.com/item/沈阳市第二十中学/8838611
材质、天空与枝叶使用 Poly Haven 的 CC0 素材。公开照片仅用于对照，未嵌入工程。
树木枝梢使用 Jacaranda Tree 和 Fir Tree 01 的颜色和遮罩贴图\nhttps://polyhaven.com/a/jacaranda_tree\nhttps://polyhaven.com/a/fir_tree_01\n沈阳市文化旅游和广播电视局
https://wlgd.shenyang.gov.cn/IGI/DATA/upload/file/2022/07/20/20220720104300475uUl.pdf#page=22
平面辅助参考  Esri World Imagery（仅观察轮廓，未用作贴图）
https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9
北五马路校门照片
https://www.sohu.com/a/396275742_120653457
辽宁文明网、央广网操场和南楼照片
https://ln.wenming.cn/zthd/2022wmxyfc/2022czdt/202304/t20230406_6586200.html
https://m.cnr.cn/ln/xw/tp/20220206/t20220206_525734567.html
校园介绍
https://finance.sina.cn/2024-05-31/detail-inawzxzq4306447.d.html""")
doc.write('\n\n视角与帧号\n'+'\n'.join(cam.name for cam in cams)+'\n')
