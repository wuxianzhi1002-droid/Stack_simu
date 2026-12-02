import com.comsol.model.*;
import com.comsol.model.util.*;
import java.io.*;
import java.util.*;
/** Independent read-only inspection of the stage2 order88 representative. */
public class ReviewFinalNativeV1 {
 public static void main(String[] args) throws Exception {
  String file="../stage2/stage2_order_88_attempt01_representative_v4.mph";
  if(file==null || !file.startsWith("../stage2/") || !file.endsWith(".mph")) throw new RuntimeException("invalid review input");
  Model m=ModelUtil.load("review_final",file);
  if(!"GeometricalOptics".equals(m.component("comp1").physics("gop").getType())) throw new RuntimeException("wrong physics");
  if(m.sol("sol1").isEmpty()) throw new RuntimeException("empty solution");
  if(!"Grating".equals(m.component("comp1").physics("gop").feature("grat1").getType())) throw new RuntimeException("wrong grating");
  if(Double.parseDouble(m.component("comp1").physics("gop").feature("grat1").feature("dfo1").getString("mg"))!=88) throw new RuntimeException("wrong native diffraction order");
  String ccd=m.component("comp1").physics("gop").feature("ccd1").getString("WallCondition");
  String mirror=m.component("comp1").physics("gop").feature("mirror1").getString("WallCondition");
  String aperture=m.component("comp1").physics("gop").feature("mirror1").getString("e");
  String otherwise=m.component("comp1").physics("gop").feature("mirror1").getString("Otherwise");
  if(!"Freeze".equals(ccd) || !"SpecularReflection".equals(mirror) || !"Disappear".equals(otherwise)) throw new RuntimeException("unexpected wall conditions");
  if(aperture==null || aperture.length()<50) throw new RuntimeException("missing native aperture expression");
  if(m.component("comp1").physics("gop").feature("ccd1").selection().entities().length<1 || m.component("comp1").physics("gop").feature("mirror1").selection().entities().length<1) throw new RuntimeException("empty boundary selection");
  System.out.println("REVIEW_NATIVE_CCD="+ccd);
  System.out.println("REVIEW_NATIVE_OAP="+mirror+" OTHERWISE="+otherwise+" APERTURE="+aperture);
  System.out.println("REVIEW_NATIVE_PRISM_N="+m.component("comp1").physics("gop").feature("mp2").getString("n"));
  m.result().dataset().create("review_rays","Ray");m.result().dataset("review_rays").set("solution","sol1");
  m.result().dataset("review_rays").set("posdof",new String[]{"comp1.qx","comp1.qy","comp1.qz"});
  m.result().dataset("review_rays").set("geom","geom1");m.result().dataset("review_rays").set("rgeom","pgeom_gop");
  m.result().dataset("review_rays").set("rgeomspec","fromphysics");m.result().dataset("review_rays").set("physicsinterface","gop");
  m.result().numerical().create("review_eval","Ray");m.result().numerical("review_eval").set("data","review_rays");
  String[] ex={"qx","qy","qz","gop.lambda0"};double[][][] values=new double[4][][];
  for(int k=0;k<4;k++){m.result().numerical("review_eval").set("expr",ex[k]);m.result().numerical("review_eval").set("unit",k==3?"nm":"mm");values[k]=m.result().numerical("review_eval").getReal();}
  int active=0;double worstlambda=0;
  for(int i=0;i<values[0].length;i++){
   if(values[0][i].length<2 || !Double.isFinite(values[0][i][0]))continue;
   active++;int j=values[0][i].length-1;
   for(int k=0;k<3;k++)if(!Double.isFinite(values[k][i][j]))throw new RuntimeException("released ray missing final point");
   worstlambda=Math.max(worstlambda,Math.abs(values[3][i][0]-297.47275279346638));
   System.out.printf(Locale.ROOT,"REVIEW_FINAL_RAY,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g%n",
    i,values[3][i][0],values[0][i][0],values[1][i][0],values[2][i][0],
    values[0][i][j-1],values[1][i][j-1],values[2][i][j-1],values[0][i][j],values[1][i][j],values[2][i][j]);
  }
  if(active!=5184 || worstlambda>1e-8)throw new RuntimeException("wrong source count or wavelength");
  System.out.println("REVIEW_FINAL_SOLVED_PASS active="+active+" max_lambda_error_nm="+worstlambda);
  ModelUtil.remove("review_final");
  Model cfg=ModelUtil.load("review_final_config","../stage1/stage1_full_400nm_config_v3.mph");
  if(!"GeometricalOptics".equals(cfg.component("comp1").physics("gop").getType())) throw new RuntimeException("wrong config physics");
  if(!"Grating".equals(cfg.component("comp1").physics("gop").feature("grat1").getType())) throw new RuntimeException("wrong config grating");
  if(!"Freeze".equals(cfg.component("comp1").physics("gop").feature("ccd1").getString("WallCondition"))) throw new RuntimeException("wrong config CCD");
  if(!"SpecularReflection".equals(cfg.component("comp1").physics("gop").feature("mirror1").getString("WallCondition"))) throw new RuntimeException("wrong config OAP");
  System.out.println("REVIEW_FINAL_CONFIG_ORDER="+cfg.component("comp1").physics("gop").feature("grat1").feature("dfo1").getString("mg"));
  System.out.println("REVIEW_FINAL_CONFIG_PASS");
  ModelUtil.remove("review_final_config");
  System.out.println("REVIEW_FINAL_NATIVE_PASS");
 }
}
