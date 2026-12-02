# 设计筛查说明（不是验收结果）

固定46°近Littrow、均匀200µm圆芯的近轴估算，在入口仍接受全NA功率40%时，NA_acc约0.13914。若主光栅沿色散长度最多150mm，理想圆束尺寸/投影约束给f_col约370.8mm；此时600nm圆芯投影ILS的几何FWHM量级约0.135nm，仍高于0.04nm。

不切分的简单近Littrow方案达到该线宽量级需要f_col约1254mm、光束约353mm、光栅投影长度约507mm；或在150mm级光栅预算下，需要有效狭缝宽度压缩约3.4倍。这不是严格全设计下界，真实倾斜源、非Littrow、自由曲面及像切分均需原生与波动复核。

因此A/B也需检查主色散方向的全芯线宽，不能只把级次分开就声称A4通过。允许混合切分/重排设计；不能通过丢弃全芯/NA光线制造窄线。详细公式、假设和数值在review/paraxial_resolution_screen_v1.json。

参考：[MKS/Newport仪器成像](https://www.newport.com/n/instrument-imaging)、[分辨本领](https://www.newport.com/n/resolving-power)。具体数值为本任务近轴计算，不是文献给定整机结论。
