import com.comsol.model.*;import com.comsol.model.util.*;import java.util.*;
public class EvaluatePrismFullbandControlV1 {
 public static void main(String[] args)throws Exception{
  Model m=ModelUtil.load("fullview","prism60_100um_fullband_control_v1.mph");
  m.result().dataset().create("ray_full","Ray");m.result().dataset("ray_full").set("solution","sol2");m.result().dataset("ray_full").set("posdof",new String[]{"comp1.qx","comp1.qy","comp1.qz"});m.result().dataset("ray_full").set("geom","geom1");m.result().dataset("ray_full").set("rgeom","pgeom_gop");m.result().dataset("ray_full").set("rgeomspec","fromphysics");m.result().dataset("ray_full").set("physicsinterface","gop");
  m.result().numerical().create("ray_eval_full","Ray");m.result().numerical("ray_eval_full").set("data","ray_full");
  String[] expressions={"qx","qy","qz","gop.lambda0"};
  for(int outer=1;outer<=120;outer++){
   double[][][] val=new double[4][][];
   for(int k=0;k<4;k++){m.result().numerical("ray_eval_full").set("expr",expressions[k]);m.result().numerical("ray_eval_full").set("unit",k==3?"nm":"mm");val[k]=m.result().numerical("ray_eval_full").getReal(false,outer);}
   for(int i=0;i<Math.min(3,val[0].length);i++){int last=val[0][i].length-1,earlier=last-5;System.out.printf(Locale.ROOT,"RAY,%d,%d,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f%n",outer,i,val[3][i][0],val[0][i][0],val[1][i][0],val[2][i][0],val[0][i][earlier],val[1][i][earlier],val[2][i][earlier],val[0][i][last],val[1][i][last],val[2][i][last]);}
   System.out.println("EXTRACTED_ORDER="+(outer+59)+" RAYS="+val[0].length);
  }
  ModelUtil.remove("fullview");
 }
}
