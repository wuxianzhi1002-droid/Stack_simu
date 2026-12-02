import com.comsol.model.*;
import com.comsol.model.util.*;
public class RunAirControlV5 {
 public static void main(String[] args) throws Exception {
  Model m=ModelUtil.load("aircontrol","prism_candidate_v5.mph");
  m.component("comp1").material("matpr").propertyGroup("DispersionModelSellmeierStandard").set("ODsma",new String[]{"0","0","0","0.00600069867","0.0200179144","103.560653"});
  m.component("comp1").material("matpr").label("Diagnostic: nondispersive n=1 prism");
  m.study("std1").run();
  m.save("prism_v5_air_control_solved.mph");
  System.out.println("CONTROL_SOLVED");
  ModelUtil.remove("aircontrol");
 }
}
