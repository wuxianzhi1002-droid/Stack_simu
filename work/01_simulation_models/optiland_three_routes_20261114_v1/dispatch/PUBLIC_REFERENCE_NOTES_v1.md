# 已核实的公开来源提示（2026-11-15）

本文件是协调审查的初始资料提示，不是任何路线已完成效率验证，不是采购推荐。子线程仍须对所选实际型号/材料、AOI、偏振、有效口径和全带响应进行建模和检查。

## UV分束镜的证据边界

原厂IDEX/Semrock《High Performance Optical Filter Catalog》，2026年7月Issue1.0，第47页（PDF零起页46）的FF310-Di01-25x36：标称边缘310nm；平均反射>98%的规格区间255–295nm；平均透射>90%的区间315–600nm；尺寸25.2×35.6mm、厚1.05mm。该表没有保证200–255nm的反射，也不能用其保证295–315nm过渡段的最小总效率或无缝拼接。

同目录第55页（PDF零起页54）UV/IR激光分束镜注明45°使用；R266、R325条目从230nm等区间起列。不能将这些条目的激光/平均反射带外推成200nm全带效率。

原厂URL：https://www.idex-hs.com/docs/default-source/catalogs/semrock-high-performance-optical-filter-catalog.pdf 。已实际展开并定位条目，不采用旧代理目录替代当前表。需要200–300nm分路仍需更适合的原厂数据、透明镀膜计算或注明定制/未验证风险。

另查Dichroptics自己的300nm长通页面：https://dichroptics.com/products/DX-DI-300-25x36.html 。页面有典型透射图/CSV和25.2×35.6×1mm、45°信息，但无200–300nm反射最低值、吸收或偏振/角度曲线的明确全带保证。典型T曲线不能自动当R=1−T（可能有吸收和散射）；不将此页面作为UV效率通过证据。

## 工具与公式来源

Newport光栅物理/分辨本领资料：https://www.newport.com/t/grating-physics/f/plane-holographic-reflection-gratings/ 与 https://www.newport.com/n/resolving-power 。公式数值筛查以本任务实际Python等式为准，不把产品光栅理论R=mN当作包含全芯/像差/PSF后的仪器分辨率。

常规web工具本轮数次连接失败；工具发现列表中的search_service_web_run连接器可正常检索及展开原厂PDF。子线程可按工具描述使用system2_search_query/open/find，不要因为一个工具连接失败就编造效率曲线。
