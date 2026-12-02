import com.comsol.model.*;import com.comsol.model.util.*;import java.util.*;
public class EvaluatePrism60Beam100um {
 public static void main(String[] args)throws Exception{
  Model m=ModelUtil.load("a","echelle_prism_60deg_beam100um_dataset.mph");
  m.result().numerical().create("ray_eval_all","Ray");m.result().numerical("ray_eval_all").set("data","ray_three");
  String[] expressions={"qx","qy","qz","gop.lambda0"};
  for(int outer=1;outer<=3;outer++){
   double[][][] val=new double[4][][];
   for(int k=0;k<4;k++){m.result().numerical("ray_eval_all").set("expr",expressions[k]);m.result().numerical("ray_eval_all").set("unit",k==3?"nm":"mm");val[k]=m.result().numerical("ray_eval_all").getReal(false,outer);}
   for(int i=0;i<val[0].length;i++){int last=val[0][i].length-1,earlier=last-5;System.out.printf(Locale.ROOT,"RAY,%d,%d,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f%n",outer,i,val[3][i][0],val[0][i][0],val[1][i][0],val[2][i][0],val[0][i][earlier],val[1][i][earlier],val[2][i][earlier],val[0][i][last],val[1][i][last],val[2][i][last]);}
  }
  m.result().create("pg_three","PlotGroup3D");m.result("pg_three").label("Three echelle orders after prism");m.result("pg_three").set("data","ray_three");
  for(int i=1;i<=3;i++){String tag="r"+i;m.result("pg_three").create(tag,"RayTrajectories");m.result("pg_three").feature(tag).set("data","ray_three");m.result("pg_three").feature(tag).setIndex("looplevel",i,1);m.result("pg_three").feature(tag).set("linetype","line");m.result("pg_three").feature(tag).create("col1","Color");m.result("pg_three").feature(tag).feature("col1").set("expr","gop.lambda0");}
  m.result("pg_three").create("surf1","Surface");m.result("pg_three").feature("surf1").set("coloring","uniform");m.result("pg_three").feature("surf1").set("color","gray");m.result("pg_three").feature("surf1").create("tran1","Transparency");
  m.result("pg_three").run();
  m.result().export().create("three_image","pg_three","Image");m.result().export("three_image").set("pngfilename","prism60_beam100um_rays.png");m.result().export("three_image").run();
  m.save("echelle_prism_60deg_beam100um_visual.mph");System.out.println("VISUAL_SAVED");ModelUtil.remove("a");
 }
}
