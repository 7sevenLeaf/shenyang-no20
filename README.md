# 沈阳市第二十中学 · 北五马路 41 号

[在线浏览三维校园](https://7sevenleaf.github.io/shenyang-no20/)　·　[下载 Blender 工程](./沈阳市第二十中学·北五马路41号.blend)

![红楼](docs/3.webp)

拖动旋转，滚轮或双指缩放，右键或双指平移。可切换七个机位与高清渲染图。

参考[沈阳市文保图第 22–23 页](https://wlgd.shenyang.gov.cn/IGI/DATA/upload/file/2022/07/20/20220720104300475uUl.pdf#page=22)、[Esri 卫星影像](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)、[校门照片](https://www.sohu.com/a/396275742_120653457)和[操场照片](https://ln.wenming.cn/zthd/2022wmxyfc/2022czdt/202304/t20230406_6586200.html)。以 2020 至 2024 年公开资料为主。建筑高度、遮挡处和绿化有推估，仅复原室外。网页简化了树叶、砖墙和玻璃材质。

本地运行用 Node.js 22，依次执行 `npm ci`、`npm test`、`npm run build` 和 `python -m http.server 8000 -d docs`。
