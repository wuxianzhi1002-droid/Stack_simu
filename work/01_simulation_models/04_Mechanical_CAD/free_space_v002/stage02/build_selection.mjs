import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Workbook } from '@oai/artifact-tool';

// Research records, not a procurement release or a manufacturer's CAD model.
const dir=path.dirname(fileURLToPath(import.meta.url));
const eq='https://www.energetiq.com/hubfs/Product%20Data%20Sheets/LDLS/EQ-99X_Data_Sheet.pdf';
const oap='https://api.p1.mks.com/medias/sys_master/images/images/hed/h30/8921601900574/Replicated-Mirror-config.pdf';
const upa='https://api.p1.mks.com/medias/sys_master/images/images/hb0/h99/8933959729182/UPA2-OPA.pdf';
const pin='https://www.thorlabs.de/newgrouppage9.cfm?objectgroup_id=14350&pn=P900K1';
const shut='https://www.thorlabs.de/newgrouppage9.cfm?objectgroup_id=17253';
const spec='https://www.ltb-berlin.de/en/products/aryelle-400/';
const specpdf='https://www.ltb-berlin.de/en/wp-content/uploads/2025/01/aryelle400-datenblatt.pdf';
const andor='https://andor.oxinst.cn/assets/uploads/documents/andor-mechelle-5000-specifications.pdf';
const pd='https://www.newport.com/medias/sys_master/npresources/h3a/h1f/9954535014430/DS-041503%20918D%20Photodiode%20Sensors/DS-041503-918D-Photodiode-Sensors.pdf';
const rows=[];
function add(id,category,manufacturer,model,fn,url,dim,iface,status,notes,extra={}) {
  rows.push({component_id:id,category,manufacturer,model,function:fn,source_url:url,
    datasheet_url:'',cad_url:'',critical_dimensions:dim,interface_type:iface,
    confidence:'B:官方规格可核对;关键接口仍不完整',notes,selection_status:status,
    evidence_type:'manufacturer_product_page',travel:'N/A:非位移执行器',
    load:'N/A:非承载执行器;质量及支架承重另行核对',optical_aperture:'N/A',
    procurement_risk:'未询价;中国交期及在售状态以正式报价为准',
    cad_status:'未取得官方三维文件',checked_on:'2026-09-22',...extra});
}
add('SRC-A','light_source','Energetiq / Hamamatsu','EQ-99X-QZ-S','宽带光源首选',eq,'灯头 H83 W83 D92 mm;控制器 H108 W112 D301 mm;灯头0.7 kg;控制器1.4 kg','原厂电源/控制;灯头安装孔待STEP','preferred_conditional','170–2500 nm;100×180 μm FWHM plasma;NA0.47。选Quartz版本。图纸不包含接线和气管退让。',{datasheet_url:eq,evidence_type:'official_datasheet_2026_05_rev2_visual_checked',cad_status:'规格书声明STEP可提供;未取得',optical_aperture:'源输出NA0.47;窗口有效口径未核实',procurement_risk:'高:整机询价;灯泡耗材及本地服务需确认'});
add('SRC-B','light_source','Energetiq / Hamamatsu','EQ-99X-MGF-S','光源备选',eq,'同系列灯头83×83×92 mm;完整接口待确认','原厂接口','alternative','170–2500 nm;本任务未证明相对Quartz有足够收益。',{datasheet_url:eq});
add('SRC-C','light_source','Energetiq / Hamamatsu','EQ-99X-BK7-S','排除的光源窗口版本',eq,'同系列灯头83×83×92 mm','原厂接口','rejected','350–2500 nm窗口不满足200–600 nm。',{datasheet_url:eq});
add('SRC-MNT','source_mount','Energetiq / Hamamatsu','EQ-99X-OTM','灯头原厂支架',eq,'UNKNOWN:外形/孔距/出光轴到安装面','灯头专用;外部基板待确认','preferred_conditional','不从照片猜尺寸;先占位。',{datasheet_url:eq,cad_status:'随灯头向厂商索取'});
for (const [id,model,f,h,fn] of [['M1-A','50332AL',203.2,40.26,'照明OAP'],['M2-A','50332AL',203.2,40.26,'接收准直OAP'],['M3-A','50329AL',50.8,'UNKNOWN','接收聚焦OAP']]) {
 add(id,'OAP','Newport',model,fn,`https://www.newport.com.cn/p/${model}`,`D38.1 mm;EFL${f} mm;parent f=${f/2} mm;height ${h} mm;3×4-40 UNC-2B深≥6.35 mm;PCD22.225 mm`,'OAP背部英制4-40;通过UPA2-OAP转M4支承','preferred_conditional','保护铝190–2000 nm;90°反射。EFL不是母抛物面焦距。外形高度非镜面顶点厚度;焦点位置与安装面需三维核对。接收采用较长焦距，保留M=0.25并增加聚焦端净空。',{datasheet_url:oap,optical_aperture:'CA≥90%×38.1=34.29 mm',evidence_type:'official_product_page_and_mount_drawing_visual_checked',cad_status:'只有官方接口图;未取得精确光学面STEP'});
}
for (const [id,model,f] of [['M1-B','MPD189-F01',203.2],['M2-B','MPD149-F01',101.6],['M3-B','MPD119-F01',25.4]]) {
 add(id,'OAP','Thorlabs',model,'UV增强铝OAP备选','https://www.thorlabs.de/newgrouppage9.cfm?objectgroup_id=7002&pn=MPD249-F01',`D25.4 mm;RFL${f} mm;parent f=${f/2} mm;3×4-40安装孔`,'英制4-40;孔距需对应型号图','alternative_conditional','F01保证反射率波段250–450 nm;不等于覆盖200–600性能已保证。不得借用其他型号STEP。',{optical_aperture:'公称D25.4;有效CA待对应图纸',procurement_risk:'中:需索取200–600 nm实测/保证曲线'});
}
add('M2-B2','OAP','Newport','50338AL','紧凑接收准直备选','https://www.newport.com.cn/p/50338AL','D38.1 mm;EFL101.6 mm;parent f50.8 mm;height41.15 mm','3×4-40;UPA2-OAP','alternative','与50328AL组合M=0.2。比首选短，但需重新核对光阑和NA。',{datasheet_url:oap,optical_aperture:'CA≥34.29 mm'});
add('M3-B2','OAP','Newport','50328AL','紧凑接收聚焦备选','https://www.newport.com.cn/p/50328AL','D38.1 mm;EFL20.32 mm;parent f10.16 mm;height40.64 mm','3×4-40;UPA2-OAP','alternative','配101.6 mm为M=0.2和P40K1得到200 μm ROI。20.32 mm短焦与光阑壳净空尚未验证，故不作首选。',{datasheet_url:oap,optical_aperture:'CA≥34.29 mm'});
add('OAP-MNT','OAP_adapter','Newport','UPA2-OAP','OAP安装转接首选','https://www.newport.com.cn/p/UPA2-OAP','厚12.7 mm;2×M4深7.6 mm;2×8-32深7.6 mm;3×4-40 captive screws在PCD22.225 mm;外周适配50.8 mm镜座','M4与8-32是不同孔;镜侧4-40','preferred','直接M4支承即可;理想固定系统不必增加2英寸可调镜架。图纸外形不是简单完整圆盘。',{datasheet_url:upa,confidence:'A:官方接口图已目视核对;非整机适配认证',evidence_type:'official_dimension_drawing_visual_checked',travel:'0:固定转接',load:'UNKNOWN:额定承重未发布;仅限对应OAP应用',cad_status:'官方2D尺寸图已保存;三维未取得'});
add('RF-A','reference_surface','Newport','10Q20-NL','参考平板RF首选','https://www.newport.com.cn/p/10Q20-NL','D25.4 mm;厚6.1 mm;楔角30±15 arcmin;平面度λ/10@632.8 nm','裸片;自制上方/侧面支承','preferred_conditional','UV熔石英双面未镀膜;下表面作高度零面。厂商只写Thickness，厚度测量基准待图纸。6.1 mm替代阶段一暂定5 mm。不得把λ/10当作nm绝对高度保证。',{optical_aperture:'>20.32 mm',cad_status:'官方页面CAD入口未取得文件;不得声称已有STEP'});
add('RF-B','reference_surface','Thorlabs','WW41050','RF尺寸更紧凑备选','https://www.thorlabs.co.jp/newgrouppage9.cfm?objectgroup_id=5546','D25.4 mm;厚5 mm;楔角30 arcmin公称','裸片;专用侧/上支承','alternative','未镀膜UV熔石英;官方完整公差/厚度基准/CAD待获取。不采用第三方照片尺寸。',{optical_aperture:'UNKNOWN:待正式图纸',confidence:'B:官方型号/主要规格;详图尚未取得'});
add('BS-A','beam_separator','Newport','10Q20-NL','45°裸Fresnel分光首选','https://www.newport.com.cn/p/10Q20-NL','D25.4 mm;厚6.1 mm;楔角0.5°公称','裸片装入LMR1/M;支架标称45°','preferred_conditional','与RF是两件独立实体。不是50/50分光镜;须建模s/p透反射和背面ghost。入射取反射端、返回走透射接收端。',{optical_aperture:'>20.32 mm;4 mm光束在45°投影约5.66 mm'});
add('BS-B','beam_separator','Newport','10Q20NC.2','排除的近红外AR采样片','https://www.newport.com/p/10Q20NC.2','D25.4 mm;厚6.1 mm','裸片镜座','rejected','背面AR660–1000 nm不是200–600 nm用的镀膜。',{optical_aperture:'>20.32 mm'});
add('BS-MNT','fixed_optic_mount','Thorlabs','LMR1/M','BS及SM1视场光阑固定接口','https://punchout.thorlabs.com/newgrouppage9.cfm?objectgroup_id=4110','接纳D25.4 mm;最大镜厚7.1 mm;中心至安装底22.1 mm;通孔22.9 mm','内部SM1(1.035in-40);M4底孔','preferred_conditional','6.1 mm RF/BS厚度可容纳，但不得将本镜座直接放到RF下方100 μm间隙。K1针孔外壳D30.5不按D25.4夹持，应使用SM1螺纹。',{optical_aperture:'22.9 mm',travel:'0:固定座',load:'UNKNOWN:未发布额定承载'});
add('ALIGN-X','alignment_stage','Newport','9071-M','不纳入BOM的四轴平台','https://www.newport.com/p/9071-M','XY行程3 mm;角范围8°;质量0.285 kg','M4/M6','excluded_scope','只作为行程/负载对比证据。用户已明确固定单点，不选该平台、XY扫描或电动Z。',{travel:'XY3 mm;角度8°范围',load:'13 N',optical_aperture:'N/A'});
add('AP-A','illumination_aperture','Thorlabs','P4000K1','固定4 mm照明孔径',pin,'孔4.00±0.05 mm;壳D30.5 mm;不锈钢箔0.05 mm','SM1外螺纹','preferred','比可调iris更适合固定理想模型。光孔到安装肩位置未知。',{optical_aperture:'4.00 mm'});
add('AP-B','illumination_aperture','Thorlabs','SM1D12','可调孔径备选','https://www.thorlabs.us/NewGroupPage9.cfm?ObjectGroup_ID=4173','孔径0.8–12 mm;完整外形待图','SM1','alternative','适合初次通光，不把iris刻度作为精密孔径证据。',{optical_aperture:'0.8–12 mm',travel:'孔径调节;不移动测量点'});
add('RX-AP','receive_aperture','Thorlabs','SM1D12','接收瞳孔限制','https://www.thorlabs.us/NewGroupPage9.cfm?ObjectGroup_ID=4173','孔径0.8–12 mm;名义设定5.08 mm;完整外形待图','SM1','preferred_conditional','独立于照明孔径，限制接收物方NA约0.0125。设定孔径是设计值而非厂家精密刻度保证。',{optical_aperture:'0.8–12 mm;设计用5.08 mm',travel:'孔径调节;不移动测量点'});
add('FS-A','field_stop','Thorlabs','P50K1','接收共轭视场光阑首选',pin,'孔0.050±0.003 mm;壳D30.5 mm;箔0.05 mm','SM1外螺纹','preferred','M=50.8/203.2=0.25时几何ROI直径0.200 mm。位于腔外;实际权重受PSF影响。',{optical_aperture:'0.050 mm'});
add('FS-B','field_stop','Thorlabs','P40K1','紧凑接收视场光阑备选',pin,'孔0.040±0.003 mm;壳D30.5 mm;箔0.05 mm','SM1外螺纹','alternative','M=0.2时ROI为0.200 mm;若用于首选M=0.25则ROI=0.160 mm。',{optical_aperture:'0.040 mm'});
add('FS-X','field_stop','Thorlabs','P50S','不再采用的旧型号','https://www.thorlabs.com/catalogpages/Obsolete/2017/P50S.pdf','孔0.050 mm;其余不用于设计','旧制安装','rejected','官方停产页2017-11-10;不采购旧库存作为首选。',{evidence_type:'official_obsolete_notice',procurement_risk:'高:停产'});
add('SH-A','shutter','Thorlabs','SHBH025','照明端带反馈快门首选',shut,'口径6.4 mm;壳D25.4 mm;厚7.3 mm;2×D1.6 mm通孔','配SC22控制器;SHCP025/M安装座','preferred_conditional','选新版Hall反馈型号，不沿用SHB旧系列控制器。抛光叶片关闭时需吸收反射杂光。位于腔外。',{optical_aperture:'6.4 mm',travel:'开/关;典型3 ms;最小典型曝光10 ms',load:'N/A',procurement_risk:'中:须完整订购快门+SC22+适配座;UV承光/热负荷待确认'});
add('SH-CTRL','shutter_controller','Thorlabs','SC22','SHBH025控制',shut,'UNKNOWN:控制器当前外形','原厂连接器;触发端按说明书','preferred_conditional','仅用于SHBH025(T);不借用旧SHB控制器外形尺寸。');
add('SH-MNT','shutter_mount','Thorlabs','SHCP025/M','快门安装转接',shut,'UNKNOWN:安装孔坐标与外形','M4立柱;30 mm cage接口','preferred_conditional','未拿到对应机械图前只建占位。');
add('SH-B','shutter','Energetiq / Hamamatsu','EQ-99-SHU','原厂快门备选',eq,'UNKNOWN:口径/外形/固定孔','需要EQ-99-MGR','alternative_conditional','减少跨厂家控制接口但尺寸证据不足;不能把控制器内快门选项当已包含。',{datasheet_url:eq});
add('SP-A','spectrometer','LTB Lasertechnik Berlin','ARYELLE 400 / Setup 3 / CCD','光谱仪有条件首选',spec,'不含探测器438×200×232 mm;12 kg;f400 mm;f/10;狭缝宽50 μm','网页标准SMA输入;自由空间入口/孔位/CCD型号待正式配置单','preferred_conditional','网页Setup3为192–930 nm与R15000;旧PDF配置表不同。必须逐项确认同一台整机。不能用Setup4的R45000冒充全带配置。',{datasheet_url:specpdf,optical_aperture:'f/10;狭缝50 μm;高度/入口机械图UNKNOWN',procurement_risk:'高:定制配置和入口;网页/PDF冲突;未获得报价',cad_status:'UNKNOWN:整机含CCD STEP需厂商提供',confidence:'B:网页配置清晰;PDF版本冲突且接口未闭合'});
add('SP-B','spectrometer','Andor / Oxford Instruments','ME-5000 + ME-SLT-50x50','光谱仪备选','https://andor.oxinst.com/products/mechelle-spectrograph/mechelle-5000','f195 mm;f/7;50×50 μm狭缝;本体10 kg;完整外形待当前探测器版图','SMA为标准选件;自由空间耦合需确认;CCD非已选定','alternative_conditional','200–975 nm;该狭缝配置R约5000。标称波长精度±0.05 nm不能替代本项目标定。旧规格书的软件/相机代际需核实。',{datasheet_url:andor,optical_aperture:'f/7;50×50 μm',procurement_risk:'高:相机/狭缝/快门单列;询价及现行版本确认'});
add('SP-C','spectrometer','LTB Lasertechnik Berlin','ARYELLE 200','紧凑光谱仪备选','https://www.ltb-berlin.de/en/products/aryelle-200/','不含探测器260×160×185 mm;7.3 kg;f200 mm;f/10;狭缝40 μm','SMA入口;自由空间待确认','alternative_conditional','体积质量更小;R7000–15000依配置，不能直接与全家族190–1100覆盖组合。需200–600单次覆盖配置确认。',{datasheet_url:'https://www.ltb-berlin.de/en/wp-content/uploads/2025/01/aryelle200-datenblatt.pdf',optical_aperture:'f/10;狭缝40 μm',procurement_risk:'高:需明确带宽与R的同一配置'});
add('SP-X','spectrometer','LTB Lasertechnik Berlin','ARYELLE 400 / Setup 4 / CCD','排除的高R全带替代',spec,'本体同系列;R45000;250–900 nm','SMA','rejected','缺200–250 nm。不以最高分辨率作为符合全带要求的证据。');
add('CAL-B','wavelength_reference','Andor / Oxford Instruments','ACC-LK-HGAR-OCE','独立HgAr谱线标定备选',andor,'UNKNOWN:灯头/入口外形','SMA光输出;同链路切换转接待定义','alternative_conditional','SP-A优先使用其原厂内标灯;外部灯需共用接收谱仪链路。离散线不能自行保证高阶波长残差达标。',{datasheet_url:andor});
add('VP-A','vacuum_viewport','Kurt J. Lesker','VPZL-275DU','真空窗有条件首选','https://www.lesker.com/viewports/viewports-cf-flanged-quartz-fused-silica/part/vpzl-275du','DN35CF-DN40CF法兰OD69.85 mm;视区35.6 mm;玻璃厚3.2 mm;TWF λ/4@632 nm','CF法兰;配对法兰/密封垫单列','preferred_conditional','HPFS7980;平行度<10 arcsec;>99.8%@248 nm是内部透过率而非200 nm整窗保证。平行窗额外etalon必须验证，倾斜不等于自动消除。',{optical_aperture:'35.6 mm',cad_url:'https://www.lesker.com/viewports/viewports-cf-flanged-quartz-fused-silica/part/vpzl-275du',cad_status:'官方登录后有DXF/STP;未下载未认证',procurement_risk:'中高:200 nm透过率与ghost验收;若不通过需定制楔形真空窗'});
add('VP-B','vacuum_viewport','Kurt J. Lesker','VPZL-133Q','小法兰真空窗备选','https://www.lesker.com/viewports/viewports-cf-flanged-quartz-fused-silica/part/vpzl-133q','DN16CF OD33.78 mm;视区16 mm;厚2.2 mm;TWF10 waves@632 nm','CF','alternative_conditional','足够4 mm通光但波前指标更差;不能仅凭石英名称作为与DU等价的精密窗口。',{optical_aperture:'16 mm',cad_url:'https://www.lesker.com/viewports/viewports-cf-flanged-quartz-fused-silica/part/vpzl-133q',cad_status:'官方DXF/STP需登录;未取得'});
add('PUMP-A','vacuum_pump','Edwards','nXDS6i / A73501983','油干式涡旋抽气首选','https://us.my.edwardsvacuum.com/en_US/USD/Catalog/Pumps/Dry-Scroll-Pumps/nXDSi-Scroll-Pumps/nXDS6i/p/A73501983','L432 W282 H302 mm;26.2 kg;抽速约6.2 m³/h;极限约2 Pa','进/排口均DN25 ISO-KF;100–127/200–240 VAC','preferred_conditional','覆盖10–100 Pa目标有余量;不能据极限压强承诺腔体抽空时间。泵独立落地;排气处理/隔离阀/波纹管未闭合。',{load:'非执行器;26.2 kg自重不加载光学支架',procurement_risk:'中高:维护耗材/线缆另订;本站库存不代表中国交期'});
add('PUMP-B','vacuum_pump','VACUUBRAND','MD 1','排除的轻量隔膜泵','https://shop.vacuubrand.com/uk/en/diaphragm-pump-md-1-vp-195.html?___store=vacuubrand_gb_en','抽速1.2 m³/h;极限1.5 mbar=150 Pa;外形不用于设计','软管接口版本需确认','rejected','即使泵口理想也达不到100 Pa上限，不能覆盖目标10–100 Pa。');
add('GAUGE-A','vacuum_gauge','INFICON','PSG500 / 350-160','压力监测首选','https://www.inficon.com/en/products/vacuum-gauge-and-controller/psg50x-psg51x','范围5e-4–1000 mbar;外形/电口坐标UNKNOWN','DN16 ISO-KF;模拟输出及供电需配套','preferred_conditional','Pirani与气种有关;在目标区间厂家给氮气约±15%读数，不是高精度折射率计。350-160是KF版本。',{datasheet_url:'https://www.inficon.com/media/5678/download/PSG5xx-Pirani-Standard-Gauge.pdf?inline=true&language=en&v=2'});
add('CAM-A','alignment_camera','Basler','acA1920-40um','腔外可见定位相机','https://docs.baslerweb.com/aca1920-40um','含接口约48.2×29×29 mm;主体29.3×29×29 mm;像元5.86 μm;1920×1200;质量<80 g','C-mount;USB3','preferred_conditional','用于可见光位置/形状辅助，不当作200 nm定量相机。诊断切换镜与成像倍率未定。',{optical_aperture:'传感器约11.25×7.03 mm;不是镜头孔径',cad_url:'https://docs.baslerweb.com/aca1920-40um',cad_status:'官方文档有CAD/技术图入口;未取得文件'});
add('MON-A','intensity_monitor','Newport','918D-UV-OD3R','强度监视探头首选',pd,'壳D44.5 mm;总深约33.5 mm;探测光孔10.3 mm;图纸后续核对','DB15;探头8-32固定孔;需兼容读出表','preferred_conditional','200–1100 nm;用于相对总强度监视，不恢复逐波长source/QE。读出表建议兼容1830-R但本阶段未冻结其机械接口。',{datasheet_url:pd,optical_aperture:'10.3 mm',confidence:'B:官方规格/文字图;外形未目视核验'});
add('MON-B','intensity_monitor','Hamamatsu','S1227-1010BQ','裸UV光电二极管备选','https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/s1227_series_kspd1036e.pdf','感光面10×10 mm;外壳/引脚待核图','裸器件引脚;自制TIA和屏蔽盒','alternative','190–1000 nm;器件小但增加电子学与封装工作，不如成品探头适合首代。',{optical_aperture:'感光面10×10 mm;窗口口径待图'});
add('RF-HOLDER','custom_mechanics','In-house','CUSTOM-RF-HOLDER-v002','RF上方/侧面固定支架','','UNKNOWN:外形和孔位;约束为wafer上方支架不得低于RF下表面','RF裸片;静态基架','custom_pending','不是现成商品;薄缝下不得有压环/螺钉。先包络和禁入区，后实体参数化。',{confidence:'D:设计约束;非厂商尺寸',evidence_type:'user_scope_and_derived_interface',travel:'0',load:'UNKNOWN:RF及自制支架载荷待尺寸闭合',procurement_risk:'自制;未形成加工图'});
add('VAC-CHAMBER','custom_mechanics','In-house','CUSTOM-CHAMBER-v002','独立真空腔包络','','UNKNOWN:腔内包络/壁厚/开口;需容纳D300 mm wafer','CF光窗;KF抽气/压力接口','custom_pending','RF非承压窗;不设计wafer装夹装卸。腔体强度和真空安全不可由理想装配假设免除。',{confidence:'D:未定结构',evidence_type:'user_scope',travel:'0',load:'UNKNOWN:大气压差载荷需结构设计',procurement_risk:'定制;仅包络不放行加工'});

const headers=['component_id','category','manufacturer','model','function','source_url','datasheet_url','cad_url','critical_dimensions','interface_type','confidence','notes','selection_status','evidence_type','travel','load','optical_aperture','procurement_risk','cad_status','checked_on'];
const unresolved=[
 ['U01','SRC-A;SRC-MNT','光源焦点/窗口/安装孔的共基准STEP','UNKNOWN','厂商当前版STEP和接口图','阻止灯头精确支架；可作已知外形包络'],
 ['U02','M1-A;M2-A;M3-A','OAP镜面到背部孔系的三维关系','UNKNOWN','对应型号光学CAD与安装图','需验证真实90°折转、遮挡与镜座方位'],
 ['U03','M3-A;M3-B2','OAP与光阑壳的净空','UNKNOWN','参数化装配碰撞检查','首选50.8/203.2 relay；20.32 mm紧凑备选风险更高；均未认证'],
 ['U04','RF-A','6.1 mm厚度的中心/边缘定义及楔形厚边方向','UNKNOWN','RF正式尺寸图','暂定中心厚度仅用于占位；禁止当作正式实物定义'],
 ['U05','RF-HOLDER','上侧支承方式/孔位/最小下方净空','UNKNOWN','自制接口设计','RF下面100 μm空间禁止侵入；不沿用通用镜座'],
 ['U06','VP-A','200–600 nm整窗透过率及寄生腔响应','UNKNOWN','整窗曲线；有窗forward验证','当前平行窗有条件候选；必要时定制楔形真空窗'],
 ['U07','VP-A','CF法兰整体厚度/螺栓孔坐标/窗口到法兰面','UNKNOWN','登录取得原厂STP/DXF及当前图','仅公称直径和通光孔已知；不能生成未核实法兰细节'],
 ['U08','SP-A','Setup3完整订货配置与当前PDF冲突消解','UNKNOWN','厂商配置单含CCD型号/光栅/棱镜','确认192–930和R15000在同一设备；不得凭系列最大指标'],
 ['U09','SP-A;SP-B','自由空间入口法兰/狭缝面位置/允许NA','UNKNOWN','原厂入口机械图与自由空间配置','当前SMA是已知标准；不把40 μm孔直接认定已接上狭缝'],
 ['U10','SP-A','含CCD整机外形/总质量/脚孔/接线净空','UNKNOWN','整机STEP及二维图','438×200×232和12 kg仅不含探测器；不可用于整机最终碰撞'],
 ['U11','SP-A;CAL-B','波长标定灯/样品入口的同链路切换','UNKNOWN','配置单和校准光路接口图','内标存在不等于样品链路高阶残差已消除'],
 ['U12','FS-A;AP-A','针孔光孔面到SM1肩距离和壳轴向长','UNKNOWN','对应K1尺寸图','轴向实体仍占位；已知D30.5与SM1不可混同D25.4裸片'],
 ['U13','SH-CTRL;SH-MNT','SC22控制器和SHCP025/M详细图','UNKNOWN','现行产品二维/STEP','不用旧SHB一体控制器尺寸替代'],
 ['U14','MON-A','配套读出表完整型号/安装外形/接口电缆','UNKNOWN','1830-R等现行兼容规格和报价','探头不能单独采数；先作为非核心诊断子系统'],
 ['U15','CAM-A','相机CAD/可见光诊断成像及切换附件','UNKNOWN','官方CAD和光学设计','仅选相机不代表焦平面和视场已闭合'],
 ['U16','PUMP-A;GAUGE-A','KF25泵路/KF16表/隔离阀/节流/排气线','UNKNOWN','腔体接口确定后的管路BOM','不影响光学拓扑，但不能声称完整真空系统已可采购'],
 ['U17','VAC-CHAMBER','300 mm wafer厚度和腔体净空间','UNKNOWN','样品厚度范围；自制腔体包络','不设计夹持，但必须给硅片实体厚度参数；不得默认为已知775 μm'],
 ['U18','ALL','基板尺寸/安装孔阵列/立柱高度','UNKNOWN','下一阶段统一布局','建议自制接口优先M4/M6；保留商用4-40/8-32/SM1原生规格'],
 ['U19','ALL','200 nm有效计数/曝光剂量与ILS','UNKNOWN','谱功率×实际吞吐×QE和实测ILS','器件覆盖波段不等于系统SNR达标；不能据R预测高度精度'],
 ['U20','RF-A;ALL','RF-only采集/背景杂散分离具体实现','UNKNOWN','不移动样品的标定/光阑切换方案','固定wafer下不能假定关闭某支路就得到纯RF谱；不得添加XY违背用户'],
 ['U21','OUTPUT','装配交付格式的接收软件兼容性','STEP_AP242 proposed','先做小装配导入测试','后续交付STEP装配和参数化脚本；不是承诺SLDASM']
];

const workbook=Workbook.create();
function sheetValues(name,data){
 const sheet=workbook.worksheets.add(name);
 const range=sheet.getRangeByIndexes(0,0,data.length,data[0].length);
 range.values=data;
 return range.values;
}
const csv=(data)=>'\uFEFF'+data.map(row=>row.map(v=>'"'+String(v??'').replaceAll('"','""')+'"').join(',')).join('\r\n')+'\r\n';
const table=sheetValues('Components',[headers,...rows.map(r=>headers.map(h=>r[h]??''))]);
const unknown=sheetValues('Unresolved',[['parameter_id','component_id','parameter','value','required_evidence','impact'],...unresolved]);
if(new Set(rows.map(r=>r.component_id)).size!==rows.length) throw Error('Duplicate component_id');
for(const r of rows){
 if(!r.model || !r.critical_dimensions || !r.interface_type) throw Error('Missing essential field');
 if(r.evidence_type!=='user_scope' && !r.evidence_type.startsWith('user_scope_') && !r.source_url) throw Error('Missing source');
 for(const k of ['source_url','datasheet_url','cad_url']) if(r[k]&&!/^https:\/\//.test(r[k])) throw Error('Invalid URL');
}
const inspect=await workbook.inspect({kind:'table',range:'Components!A1:F5',include:'values',tableMaxRows:5,tableMaxCols:6});
console.log(inspect.ndjson);
// Artifact Tool authors/inspects the cells. CSV serialization preserves UTF-8 and embedded commas.
await fs.writeFile(path.join(dir,'component_sources.csv'),csv(table));
await fs.writeFile(path.join(dir,'unresolved_parameters.csv'),csv(unknown));
const fwhmAngular=[0.1,0.18].map(size=>size/203.2*180/Math.PI);
const ils=[200,400,600].map(w=>({wavelength_nm:w,fsr_nm:w*w/(2*100000),aryelle_fwhm_nm:w/15000,mechelle_fwhm_nm:w/5000,aryelle_gaussian_fringe_factor:Math.exp(-0.5*(2*Math.PI*(w/15000)/2.35482/(w*w/200000))**2),mechelle_gaussian_fringe_factor:Math.exp(-0.5*(2*Math.PI*(w/5000)/2.35482/(w*w/200000))**2)}));
const verification={date:'2026-09-22',component_rows:rows.length,unresolved_rows:unresolved.length,required_columns:headers.slice(0,12),unique_ids:true,urls_format_checked:true,urls_network_checked:'selected sources inspected; not every URL downloaded',artifact_tool_cell_authoring_and_inspection:true,source_angular_fwhm_deg:fwhmAngular,receive_magnification:50.8/203.2,roi_geometric_mm:0.05/(50.8/203.2),receive_object_na:0.0125,pupil_diameter_mm:2*203.2*0.0125,illumination_aperture_mm:4,gaussian_ils_estimates:ils,real_raytrace:false,collision_test:false,official_step_downloaded:0,solidworks_invoked:false};
await fs.writeFile(path.join(dir,'verification.json'),JSON.stringify(verification,null,2)+'\n');
console.log(JSON.stringify(verification,null,2));
