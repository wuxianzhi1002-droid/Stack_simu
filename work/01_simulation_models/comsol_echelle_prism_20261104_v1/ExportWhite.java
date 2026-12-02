import com.comsol.model.*;
import com.comsol.model.util.*;
public class ExportWhite {
  public static void main(String[] args) throws Exception {
    Model model = ModelUtil.load("baseline", "reference_white_pupil_6p3.mph");
    model.save("white_reference.java", "java");
    ModelUtil.remove("baseline");
  }
}
