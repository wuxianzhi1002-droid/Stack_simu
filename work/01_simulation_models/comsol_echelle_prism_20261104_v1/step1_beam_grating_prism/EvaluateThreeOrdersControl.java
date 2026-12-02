import com.comsol.model.*;import com.comsol.model.util.*;import java.util.*;
public class EvaluateThreeOrdersControl {
 public static void main(String[] args)throws Exception{
  Model m=ModelUtil.load("a","echelle_prism_three_orders_n1_control.mph");
  m.result().numerical().create("ray_eval_all","Ray");m.result().numerical("ray_eval_all").set("data","ray_three");
  String[] expressions={"qx","qy","qz","gop.lambda0"};
  for(int outer=1;outer<=3;outer++){
   double[][][] val=new double[4][][];
   for(int k=0;k<4;k++){m.result().numerical("ray_eval_all").set("expr",expressions[k]);m.result().numerical("ray_eval_all").set("unit",k==3?"nm":"mm");val[k]=m.result().numerical("ray_eval_all").getReal(false,outer);}
   for(int i=0;i<3;i++){int last=val[0][i].length-1,earlier=last-5;System.out.printf(Locale.ROOT,"RAY,%d,%d,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f%n",outer,i,val[3][i][0],val[0][i][0],val[1][i][0],val[2][i][0],val[0][i][earlier],val[1][i][earlier],val[2][i][earlier],val[0][i][last],val[1][i][last],val[2][i][last]);}
  }
  ModelUtil.remove("a");
 }
}
