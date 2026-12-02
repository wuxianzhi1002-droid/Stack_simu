import com.comsol.model.*;
import com.comsol.model.util.*;
public class ExportBase {
  public static void main(String[] args) throws Exception {
    Model model = ModelUtil.load("baseline", "base_official_6p3.mph");
    model.save("base_export.java");
    ModelUtil.remove("baseline");
  }
}
