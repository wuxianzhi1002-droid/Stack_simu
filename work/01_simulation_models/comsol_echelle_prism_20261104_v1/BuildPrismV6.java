import com.comsol.model.*;
import com.comsol.model.util.*;

public class BuildPrismV6 {
  public static void main(String[] args) throws Exception {
    Model model = ModelUtil.load("candidate", "base_official_6p3.mph");
    model.label("Echelle prism spectrometer candidate v6");
    model.param().set("theta_xdp", "0[deg]");
    model.param().set("D", "1.5[mm]");
    model.component("comp1").physics("gop").prop("StoreRayStatusData").set("StoreRayStatusData", true);
    model.component("comp1").physics("gop").feature().remove("xgrat1");
    model.component("comp1").physics("gop").create("grat1", "Grating", 2);
    model.component("comp1").physics("gop").feature("grat1").label("Echelle grating");
    model.component("comp1").physics("gop").feature("grat1").selection().named("geom1_wp4_bnd");
    model.component("comp1").physics("gop").feature("grat1").set("DirectionOfPeriodicity", "ParallelToReferenceEdge");
    model.component("comp1").physics("gop").feature("grat1").selection("ReferenceEdge").set(39);
    model.component("comp1").physics("gop").feature("grat1").set("RaysToRelease", "Reflected");
    model.component("comp1").physics("gop").feature("grat1").set("dg", "sigma_ech");
    model.component("comp1").physics("gop").feature("grat1").feature("dfo1").set("mg", "m");
    model.component("comp1").geom("geom1").create("wppr", "WorkPlane");
    model.component("comp1").geom("geom1").feature("wppr").label("Prism cross section");
    model.component("comp1").geom("geom1").feature("wppr").set("unite", true);
    model.component("comp1").geom("geom1").feature("wppr").set("planetype", "transformed");
    model.component("comp1").geom("geom1").feature("wppr").set("workplane", "wp5");
    model.component("comp1").geom("geom1").feature("wppr").set("transaxistype", "y");
    model.component("comp1").geom("geom1").feature("wppr").set("transrot", 90);
    model.component("comp1").geom("geom1").feature("wppr").set("transdispl", new double[]{-20, 0, 0});
    model.component("comp1").geom("geom1").feature("wppr").geom().create("pol1", "Polygon");
    model.component("comp1").geom("geom1").feature("wppr").geom().feature("pol1").set("x", new double[]{-35,-40,-41.4,-35});
    model.component("comp1").geom("geom1").feature("wppr").geom().feature("pol1").set("y", new double[]{-20,-20,20,20});
    model.component("comp1").geom("geom1").run("wppr");
    System.out.println("WP_OBJECTS="+java.util.Arrays.toString(model.component("comp1").geom("geom1").feature("wppr").geom().objectNames()));
    model.component("comp1").geom("geom1").create("extpr", "Extrude");
    model.component("comp1").geom("geom1").feature("extpr").label("N-BK7 cross dispersion prism");
    model.component("comp1").geom("geom1").feature("extpr").set("workplane", "wppr");
    model.component("comp1").geom("geom1").feature("extpr").selection("input").all();
    model.component("comp1").geom("geom1").feature("extpr").setIndex("distance", 40, 0);
    model.component("comp1").geom("geom1").feature("extpr").set("selresult", true);
    model.component("comp1").geom("geom1").run();
    model.component("comp1").material().create("matpr", "Common");
    model.component("comp1").material("matpr").label("Prism N-BK7");
    model.component("comp1").material("matpr").propertyGroup().create("DispersionModelSellmeierStandard", "DispersionModelSellmeierStandard", "Sellmeier");
    model.component("comp1").material("matpr").propertyGroup("DispersionModelSellmeierStandard").set("ODsma", new String[]{"1.03961212E+00","2.31792344E-01","1.01046945E+00","6.00069867E-03","2.00179144E-02","1.03560653E+02"});
    model.component("comp1").material("matpr").propertyGroup("DispersionModelSellmeierStandard").set("Trefsma", "22[degC]");
    model.component("comp1").material("matpr").propertyGroup("DispersionModelSellmeierStandard").set("Prefsma", "1[atm]");
    model.component("comp1").material("matpr").propertyGroup("DispersionModelSellmeierStandard").addInput("frequency");
    model.component("comp1").material("matpr").selection().named("geom1_extpr_dom");
    model.save("prism_candidate_v6.mph");
    System.out.println("CANDIDATE_SAVED");
    model.study("std1").run();
    model.save("prism_candidate_v6_solved.mph");
    System.out.println("SOLVE_SAVED");
    ModelUtil.remove("candidate");
  }
}
