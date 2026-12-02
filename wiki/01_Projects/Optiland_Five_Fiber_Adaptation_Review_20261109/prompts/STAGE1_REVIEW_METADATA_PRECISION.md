# 元数据修正补充：精确波长与中央通道映射
已实际向执行线程发送：不要更改正在运行的工具或覆盖已生成v2。中央原npz wavelength标签为float32，简单转float64不恢复精度；以冻结order_intervals_v3.csv的float64 FSR端点linspace9重建实际波长，原float32仅作标签对照。直接关键光线原波长本来为float64，保持不变。
中央独立单纤若使用局部fiber_id=1，需另存全阵列array_fiber_id=3（du=0），避免与五路Fiber1(du=-800um)混淆。已生成v2保留，生成v3并明确当前有效版本。只改元数据，不重追迹或改科学端点。
