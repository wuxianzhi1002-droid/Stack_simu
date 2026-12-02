import com.comsol.model.*; import com.comsol.model.util.*;
public class RunPrism60Beam100um {
 public static void main(String[] args) throws Exception {
  Model m=ModelUtil.load("beam100","echelle_prism_60deg_config_v3.mph");
  m.label("Three orders, 60 degree N-BK7, 100 um beam");
  m.component("comp1").physics("gop").feature("relg1").set("Rc","50[um]");
  m.save("echelle_prism_60deg_beam100um_config.mph");
  m.study("std1").run();
  m.save("echelle_prism_60deg_beam100um_solved.mph");
  System.out.println("SOLVED_SAVED"); ModelUtil.remove("beam100");
 }
}