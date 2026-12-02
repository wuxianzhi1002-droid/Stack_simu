import com.comsol.model.*;
import com.comsol.model.util.*;
public class RunThreeOrdersV1 {
 public static void main(String[] args) throws Exception {
  Model m=ModelUtil.load("threeorders","beam_echelle_prism_step1_zh.mph");
  m.label("Echelle prism: orders 67, 68, 69");
  m.param().set("echelle_order","68");
  m.param().set("lambda_ref","526[nm]*68/echelle_order");
  m.component("comp1").physics("gop").feature("grat1").feature("dfo1").set("mg","echelle_order");
  m.component("comp1").physics("gop").feature("relg1").setIndex("lambda0vals","lambda_ref-1[nm] lambda_ref lambda_ref+1[nm]",0);
  m.study("std1").create("param","Parametric");
  m.study("std1").feature("param").setIndex("pname","echelle_order",0);
  m.study("std1").feature("param").setIndex("plistarr","67 68 69",0);
  m.study("std1").feature("param").setIndex("punit","1",0);
  m.save("echelle_prism_three_orders_config_v1.mph");
  System.out.println("CONFIG_SAVED");
  m.study("std1").run();
  m.save("echelle_prism_three_orders_solved_v1.mph");
  System.out.println("SOLVED_SAVED");
  ModelUtil.remove("threeorders");
 }
}
