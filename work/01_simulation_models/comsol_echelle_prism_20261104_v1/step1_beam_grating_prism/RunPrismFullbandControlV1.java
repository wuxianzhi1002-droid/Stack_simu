import com.comsol.model.*; import com.comsol.model.util.*;
public class RunPrismFullbandControlV1 {
 public static void main(String[] args) throws Exception {
  Model m=ModelUtil.load("fullcontrol","prism60_100um_fullband_config_v1.mph");
  m.component("comp1").material("matpr").propertyGroup("DispersionModelSellmeierStandard").set("ODsma",new String[]{"0","0","0","0.00600069867","0.0200179144","103.560653"});
  m.study("std1").run();m.save("prism60_100um_fullband_control_v1.mph");
  System.out.println("CONTROL_SAVED");ModelUtil.remove("fullcontrol");
 }
}