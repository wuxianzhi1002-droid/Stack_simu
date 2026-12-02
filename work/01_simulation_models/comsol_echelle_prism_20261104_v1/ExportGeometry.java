import com.comsol.model.*;
import com.comsol.model.util.*;
public class ExportGeometry {
  public static void main(String[] args) throws Exception {
    Model model = ModelUtil.load("baseline", "base_geometry_6p3.mph");
    model.save("base_geometry.java", "java");
    ModelUtil.remove("baseline");
  }
}
