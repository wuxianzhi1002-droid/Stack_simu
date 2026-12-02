import com.comsol.model.*; import com.comsol.model.util.*; import java.util.*;
public class RunPrism60V3 {
 public static void main(String[] args) throws Exception {
  Model m=ModelUtil.load("pr60","echelle_prism_three_orders_config_v1.mph");
  m.label("Three orders, 60 degree N-BK7 prism");
  m.component("comp1").geom("geom1").feature("wppr").geom().feature("pol1").set("x",new double[]{-39.088,-39.349,-40.930,-29.160});
  m.component("comp1").geom("geom1").feature("wppr").geom().feature("pol1").set("y",new double[]{-3.5,-3.5,5,5});
  m.component("comp1").geom("geom1").run();
  System.out.println("GRATING_FACE="+Arrays.toString(m.component("comp1").physics("gop").feature("grat1").selection().entities()));
  System.out.println("REFERENCE_EDGE="+Arrays.toString(m.component("comp1").physics("gop").feature("grat1").selection("ReferenceEdge").entities()));
  m.component("comp1").mesh("mesh1").run();
  m.save("echelle_prism_60deg_config_v3.mph");
  m.study("std1").run();
  m.save("echelle_prism_60deg_solved_v3.mph");
  System.out.println("SOLVED_SAVED"); ModelUtil.remove("pr60");
 }
}