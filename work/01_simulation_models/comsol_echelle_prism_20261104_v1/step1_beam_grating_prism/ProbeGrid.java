import com.comsol.model.*;
import com.comsol.model.util.*;
import java.util.Arrays;
public class ProbeGrid {
 public static void main(String[] args) {
  Model m=ModelUtil.create("probe");m.component().create("comp1",true);m.component("comp1").geom().create("geom1",3);m.component("comp1").physics().create("gop","GeometricalOptics","geom1");m.component("comp1").physics("gop").create("grid1","ReleaseFromGrid",-1);
  for(String key:m.component("comp1").physics("gop").feature("grid1").properties()) {
    try {System.out.println("KEY="+key+" TYPE="+m.component("comp1").physics("gop").feature("grid1").getValueType(key)+" ALLOWED="+Arrays.toString(m.component("comp1").physics("gop").feature("grid1").getAllowedPropertyValues(key)));}catch(Exception e){System.out.println("ERR "+key+" "+e);}
  }
  ModelUtil.remove("probe");
 }
}
