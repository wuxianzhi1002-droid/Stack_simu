from pathlib import Path
import json,sys
p=Path(__file__).resolve().parent;m=int(sys.argv[1]);row=next(x for x in json.loads((p/'stage2_case_plan_v1.json').read_text()) if x['order']==m);w=row['base_wavelength_nm']+[row['holdout_nm']];wl=','.join(format(x,'.17g') for x in w);template=json.dumps(str((p.parent/'stage1/stage1_full_400nm_config_v3.mph').resolve()));both=json.dumps(str((p/'stage2_source_combined_v1.txt').resolve()));cal=json.dumps(str((p/'stage2_source_calibration_only_v2.txt').resolve()));cls=f'Stage2Order{m:03d}V1'
code='''import com.comsol.model.*;import com.comsol.model.util.*;import java.util.*;
public class __CLASS__{public static void main(String[] args)throws Exception{
Model m=ModelUtil.load("stage2",__TEMPLATE__);double[] wl={__WAVELENGTHS__};int order=__ORDER__;m.component("comp1").physics("gop").feature("grat1").feature("dfo1").set("mg",order);String current="";
for(int ci=0;ci<wl.length;ci++){
 boolean reuse=order==44&&(ci==0||ci==16);String source=reuse?__CAL__:__BOTH__;if(!source.equals(current)){m.component("comp1").physics("gop").feature("relfile").set("Filename",source);m.component("comp1").physics("gop").feature("relfile").importData();current=source;}
 m.param().set("lambda_ref",Double.toString(wl[ci])+"[nm]");System.out.printf(Locale.ROOT,"CASE_BEGIN,%d,%d,%.15g,%s%n",order,ci,wl[ci],reuse?"cal_only_reused_science":"science_and_cal");m.study("std1").run();
 if(ci==0){m.result().dataset().create("ray2","Ray");m.result().dataset("ray2").set("solution","sol1");m.result().dataset("ray2").set("posdof",new String[]{"comp1.qx","comp1.qy","comp1.qz"});m.result().dataset("ray2").set("geom","geom1");m.result().dataset("ray2").set("rgeom","pgeom_gop");m.result().dataset("ray2").set("rgeomspec","fromphysics");m.result().dataset("ray2").set("physicsinterface","gop");m.result().numerical().create("eval2","Ray");m.result().numerical("eval2").set("data","ray2");}
 String[] ex={"qx","qy","qz","gop.lambda0"};double[][][] v=new double[4][][];for(int k=0;k<4;k++){m.result().numerical("eval2").set("expr",ex[k]);m.result().numerical("eval2").set("unit",k==3?"nm":"mm");v[k]=m.result().numerical("eval2").getReal();}int expected=reuse?480:5184;if(v[0].length!=expected)throw new RuntimeException("RAY_SLOT_COUNT "+v[0].length+" != "+expected);
 for(int i=0;i<expected;i++){int j=v[0][i].length-1;if(!Double.isFinite(v[0][i][0]))throw new RuntimeException("SOURCE_MISSING "+i);if(Math.abs(v[3][i][0]-wl[ci])>1e-7)throw new RuntimeException("LAMBDA_MISMATCH "+i+" "+v[3][i][0]+" expected "+wl[ci]);System.out.printf(Locale.ROOT,"RAY,%d,%d,%d,%.12f,%.12f,%.12f,%.12f,%.12f,%.12f,%.12f,%.12f,%.12f,%.12f%n",order,ci,i,v[3][i][0],v[0][i][0],v[1][i][0],v[2][i][0],v[0][i][j-1],v[1][i][j-1],v[2][i][j-1],v[0][i][j],v[1][i][j],v[2][i][j]);}
 if(ci==8){m.save("stage2_order___ORDER___representative_v1.mph");System.out.println("REPRESENTATIVE_SAVED");}System.out.println("CASE_COMPLETE "+order+" "+ci+" count="+expected);
}System.out.println("ORDER_COMPLETE "+order);ModelUtil.remove("stage2");}}
'''
for a,b in {'__CLASS__':cls,'__TEMPLATE__':template,'__WAVELENGTHS__':wl,'__ORDER__':str(m),'__CAL__':cal,'__BOTH__':both}.items():code=code.replace(a,b)
(p/(cls+'.java')).write_text(code,encoding='utf8');print(cls)
