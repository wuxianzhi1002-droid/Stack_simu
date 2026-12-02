import com.comsol.model.*;
import com.comsol.model.util.*;
import java.util.*;
/** Independent saved-model reader: no solve and no model overwrite. */
public class ReviewStage0V1 {
 public static void main(String[] args) throws Exception {
  Model m=ModelUtil.load("review_stage0","../stage0_minimal_solved.mph");
  if(!"GeometricalOptics".equals(m.component("comp1").physics("gop").getType())) throw new RuntimeException("wrong physics");
  if(m.sol("sol1").isEmpty()) throw new RuntimeException("empty solution");
  m.result().dataset().create("review_rays","Ray");
  m.result().dataset("review_rays").set("solution","sol1");
  m.result().dataset("review_rays").set("posdof",new String[]{"comp1.qx","comp1.qy","comp1.qz"});
  m.result().dataset("review_rays").set("geom","geom1");
  m.result().dataset("review_rays").set("rgeom","pgeom_gop");
  m.result().dataset("review_rays").set("rgeomspec","fromphysics");
  m.result().dataset("review_rays").set("physicsinterface","gop");
  m.result().numerical().create("review_eval","Ray");
  m.result().numerical("review_eval").set("data","review_rays");
  double[][][] data=new double[3][][];
  String[] expr={"qx","qy","qz"};
  for(int k=0;k<3;k++){
   m.result().numerical("review_eval").set("expr",expr[k]);
   m.result().numerical("review_eval").set("unit","mm");
   data[k]=m.result().numerical("review_eval").getReal();
  }
  int active=0,unused=0; double worst=0;
  for(int i=0;i<data[0].length;i++){
   boolean initial=true;
   for(int k=0;k<3;k++) initial &= data[k][i].length>0 && Double.isFinite(data[k][i][0]);
   if(!initial){unused++;continue;}
   active++;
   int last=data[0][i].length-1;
   for(int k=0;k<3;k++) if(!Double.isFinite(data[k][i][last])) throw new RuntimeException("released ray missing final coordinate");
   double error=Math.max(Math.abs(data[0][i][last]-data[0][i][0]),
              Math.max(Math.abs(data[1][i][last]-data[1][i][0]),Math.abs(data[2][i][last]-50.0)));
   worst=Math.max(worst,error);
   System.out.printf(Locale.ROOT,"REVIEW_RAY,%d,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g%n",
    i,data[0][i][0],data[1][i][0],data[2][i][0],data[0][i][last],data[1][i][last],data[2][i][last]);
  }
  if(active!=19 || worst>1e-8) throw new RuntimeException("unexpected ray count or propagation");
  System.out.printf(Locale.ROOT,"REVIEW_STAGE0_PASS,active=%d,unused=%d,max_error_mm=%.12g%n",active,unused,worst);
  ModelUtil.remove("review_stage0");
 }
}
