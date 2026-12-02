import com.comsol.model.*;import com.comsol.model.util.*;
public class LabelStep1Chinese {
 public static void main(String[] args) throws Exception {
  Model m=ModelUtil.load("a","beam_echelle_prism_v3_visual.mph");
  m.label("\u5149\u675f_\u9636\u68af\u5149\u6805_\u4ea4\u53c9\u8272\u6563\u68f1\u955c_\u7b2c\u4e00\u6b65");
  m.component("comp1").geom("geom1").label("\u9636\u68af\u5149\u6805\u4e0e\u4ea4\u53c9\u8272\u6563\u68f1\u955c\u4e09\u7ef4\u51e0\u4f55");
  m.component("comp1").geom("geom1").feature("wp1").label("\u9636\u68af\u5149\u6805\u5165\u5c04\u53c2\u8003\u9762");
  m.component("comp1").geom("geom1").feature("wp2").label("\u9636\u68af\u5149\u6805\u5207\u5411\u53c2\u8003\u9762");
  m.component("comp1").geom("geom1").feature("wp3").label("\u9636\u68af\u5149\u6805\u6cd5\u5411\u53c2\u8003\u9762");
  m.component("comp1").geom("geom1").feature("wp4").label("\u9636\u68af\u5149\u6805\u8868\u9762");
  m.component("comp1").geom("geom1").feature("ext1").label("\u9636\u68af\u5149\u6805\u57fa\u5e95");
  m.component("comp1").geom("geom1").feature("wp5").label("\u9636\u68af\u5149\u6805\u51fa\u5c04\u53c2\u8003\u9762");
  m.component("comp1").geom("geom1").feature("wppr").label("\u4ea4\u53c9\u8272\u6563\u68f1\u955c\u622a\u9762");
  m.component("comp1").geom("geom1").feature("extpr").label("\u4ea4\u53c9\u8272\u6563\u68f1\u955c N-BK7");
  m.component("comp1").physics("gop").feature("grat1").label("\u9636\u68af\u5149\u6805 68 \u7ea7");
  m.component("comp1").physics("gop").feature("relg1").label("\u51c6\u76f4\u5165\u5c04\u5149\u675f");
  m.result("pg1").label("\u5149\u675f\u7ecf\u9636\u68af\u5149\u6805\u4e0e\u68f1\u955c");
  m.save("beam_echelle_prism_step1_zh.mph");System.out.println("ZH_MODEL_SAVED");ModelUtil.remove("a");
 }
}
