import com.comsol.model.*;import com.comsol.model.util.*;import java.util.*;
public class InspectThreeOrdersV1 {
 public static void main(String[] args)throws Exception{
  Model m=ModelUtil.load("a","echelle_prism_three_orders_solved_v1.mph");
  System.out.println("SOLUTIONS="+Arrays.toString(m.sol().tags()));
  for(String s:m.sol().tags())System.out.println("SOL="+s+" EMPTY="+m.sol(s).isEmpty()+" PVALS="+Arrays.toString(m.sol(s).getPVals()));
  System.out.println("DATASETS="+Arrays.toString(m.result().dataset().tags()));
  System.out.println("RAY1_SOLUTION="+m.result().dataset("ray1").getString("solution"));
  m.result().numerical().create("rv","Ray");m.result().numerical("rv").set("data","ray1");m.result().numerical("rv").set("innerinput","last");m.result().numerical("rv").set("expr","gop.lambda0");m.result().numerical("rv").set("unit","nm");
  for(int i=1;i<=3;i++){try{double[][]v=m.result().numerical("rv").getReal(false,i);System.out.println("OUTER="+i+" COUNT="+v.length+" LAMBDA_FIRST="+v[0][0]);}catch(Exception e){System.out.println("OUTER_ERROR="+i+" "+e.toString());}}
  ModelUtil.remove("a");
 }
}
