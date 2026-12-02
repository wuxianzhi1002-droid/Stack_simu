import com.comsol.model.*; import com.comsol.model.util.*;
public class RunPrismFullbandV1 {
 public static void main(String[] args) throws Exception {
  Model m=ModelUtil.load("fullband","echelle_prism_60deg_beam100um_config.mph");
  m.label("60 degree N-BK7, 100um beam, 200-600nm sampled orders 60-179");
  m.param().set("lambda_ref","35768[nm]/echelle_order");
  m.component("comp1").physics("gop").feature("relg1").setIndex("lambda0vals","max(200[nm],35768[nm]/(echelle_order+0.5)) lambda_ref min(600[nm],35768[nm]/(echelle_order-0.5))",0);
  m.study("std1").feature("param").setIndex("plistarr","range(60,1,179)",0);
  m.save("prism60_100um_fullband_config_v1.mph");
  System.out.println("CONFIG_SAVED START_SWEEP");
  m.study("std1").run();
  m.save("prism60_100um_fullband_solved_v1.mph");
  System.out.println("SOLVED_SAVED"); ModelUtil.remove("fullband");
 }
}