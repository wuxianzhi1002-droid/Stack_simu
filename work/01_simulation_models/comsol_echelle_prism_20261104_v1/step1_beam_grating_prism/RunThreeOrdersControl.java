import com.comsol.model.*;import com.comsol.model.util.*;
public class RunThreeOrdersControl { public static void main(String[] args)throws Exception {
 Model m=ModelUtil.load("control","echelle_prism_three_orders_config_v1.mph");
 m.component("comp1").material("matpr").propertyGroup("DispersionModelSellmeierStandard").set("ODsma",new String[]{"0","0","0","0.00600069867","0.0200179144","103.560653"});
 m.study("std1").run();
 m.result().dataset().create("ray_three","Ray");m.result().dataset("ray_three").set("solution","sol2");m.result().dataset("ray_three").set("posdof",new String[]{"comp1.qx","comp1.qy","comp1.qz"});m.result().dataset("ray_three").set("geom","geom1");m.result().dataset("ray_three").set("rgeom","pgeom_gop");m.result().dataset("ray_three").set("rgeomspec","fromphysics");m.result().dataset("ray_three").set("physicsinterface","gop");
 m.save("echelle_prism_three_orders_n1_control.mph");System.out.println("CONTROL_SAVED");ModelUtil.remove("control");
}}
