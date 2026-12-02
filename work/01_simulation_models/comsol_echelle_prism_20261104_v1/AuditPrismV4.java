import com.comsol.model.*;
import com.comsol.model.util.*;
import java.util.*;
public class AuditPrismV4 {
 public static void main(String[] args) throws Exception {
  Model model = ModelUtil.load("audit", "prism_candidate_v4_solved.mph");
  System.out.println("PROPS="+Arrays.toString(model.component("comp1").physics("gop").prop().tags()));
  for(String p:model.component("comp1").physics("gop").prop().tags()) {
   System.out.println("PROP="+p+" KEYS="+Arrays.toString(model.component("comp1").physics("gop").prop(p).properties()));
  }
  model.result().numerical().create("rayval","Ray");
  model.result().numerical("rayval").set("data","ray1");
  model.result().numerical("rayval").set("innerinput","last");
  for(int o=1;o<=3;o++) {
   for(String e:new String[]{"qx","qy","qz","gop.L"}) {
    try { model.result().numerical("rayval").set("expr",e);
      double[][] v=model.result().numerical("rayval").getReal(false,o);
      System.out.println("RAY_DATA outer="+o+" expr="+e+" rows="+v.length+" first="+(v.length>0?Arrays.toString(v[0]):"empty"));
    } catch(Exception ex){System.out.println("RAY_ERROR outer="+o+" expr="+e+" "+ex.toString());}
   }
  }
  System.out.println("PRISM_DOMAINS="+Arrays.toString(model.component("comp1").selection("geom1_extpr_dom").entities()));
  System.out.println("GRATING_BOUNDS="+Arrays.toString(model.component("comp1").physics("gop").feature("grat1").selection().entities()));
  System.out.println("DETECTOR_BOUNDS="+Arrays.toString(model.component("comp1").physics("gop").feature("wall2").selection().entities()));
  ModelUtil.remove("audit");
 }
}
