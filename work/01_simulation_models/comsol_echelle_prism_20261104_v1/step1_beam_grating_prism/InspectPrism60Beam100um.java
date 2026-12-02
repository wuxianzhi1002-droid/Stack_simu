import com.comsol.model.*;import com.comsol.model.util.*;import java.util.*;
public class InspectPrism60Beam100um {
 public static void main(String[] args)throws Exception{
  Model m=ModelUtil.load("a","echelle_prism_60deg_beam100um_solved.mph");
  System.out.println("SOLUTIONS="+Arrays.toString(m.sol().tags()));
  System.out.println("DATASETS="+Arrays.toString(m.result().dataset().tags()));
  m.result().dataset().create("ray_three","Ray");
  m.result().dataset("ray_three").set("solution","sol2");
  m.result().dataset("ray_three").set("posdof",new String[]{"comp1.qx","comp1.qy","comp1.qz"});
  m.result().dataset("ray_three").set("geom","geom1");m.result().dataset("ray_three").set("rgeom","pgeom_gop");
  m.result().dataset("ray_three").set("rgeomspec","fromphysics");m.result().dataset("ray_three").set("physicsinterface","gop");
  m.result().numerical().create("rayvals_new","Ray");m.result().numerical("rayvals_new").set("data","ray_three");m.result().numerical("rayvals_new").set("innerinput","last");m.result().numerical("rayvals_new").set("expr","gop.lambda0");m.result().numerical("rayvals_new").set("unit","nm");
  for(int i=1;i<=3;i++){try{double[][]v=m.result().numerical("rayvals_new").getReal(false,i);System.out.println("OUTER="+i+" COUNT="+v.length+" FIRST_THREE="+v[0][0]+","+v[1][0]+","+v[2][0]);}catch(Exception e){System.out.println("OUTER_ERROR="+i+" "+e.toString());}}
  m.save("echelle_prism_60deg_beam100um_dataset.mph");
  ModelUtil.remove("a");
 }
}
