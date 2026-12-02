import com.comsol.model.*;import com.comsol.model.util.*;import java.util.*;
public class InspectStep1V3 {
 public static void main(String[] args) throws Exception {
  Model m=ModelUtil.load("a","beam_echelle_prism_v3_solved.mph");
  System.out.println("GEOM_FEATURES="+Arrays.toString(m.component("comp1").geom("geom1").feature().tags()));
  for(String tag:m.component("comp1").geom("geom1").feature().tags())System.out.println("GEOM="+tag+" NAME="+m.component("comp1").geom("geom1").feature(tag).label());
  System.out.println("PHYSICS_FEATURES="+Arrays.toString(m.component("comp1").physics("gop").feature().tags()));
  System.out.println("PRISM_DOMAINS="+Arrays.toString(m.component("comp1").selection("geom1_extpr_dom").entities()));
  m.result().numerical().create("rv","Ray");m.result().numerical("rv").set("data","ray1");
  String[] expr={"qx","qy","qz","gop.lambda0"}; double[][][] values=new double[4][][];
  for(int i=0;i<expr.length;i++){m.result().numerical("rv").set("expr",expr[i]);values[i]=m.result().numerical("rv").getReal();System.out.println("ARRAY "+expr[i]+" rays="+values[i].length+" steps="+values[i][0].length);}
  for(int row:new int[]{0,91,182}) {if(row>=values[0].length)continue;for(int col:new int[]{0,10,20,30,40}) {if(col>=values[0][row].length)continue;System.out.printf(Locale.ROOT,"RAY=%d STEP=%d POS=%.6f,%.6f,%.6f LAMBDA=%.6f%n",row,col,values[0][row][col],values[1][row][col],values[2][row][col],values[3][row][col]);}}
  m.result("pg1").create("surf1","Surface");m.result("pg1").feature("surf1").set("coloring","uniform");m.result("pg1").feature("surf1").set("color","gray");m.result("pg1").feature("surf1").create("tran1","Transparency");
  m.result("pg1").run();
  m.result().export().create("img","pg1","Image");m.result().export("img").set("pngfilename","beam_echelle_prism_v3.png");m.result().export("img").run();
  m.save("beam_echelle_prism_v3_visual.mph");System.out.println("VISUAL_SAVED");ModelUtil.remove("a");
 }
}
