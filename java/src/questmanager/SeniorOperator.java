package questmanager;

public class SeniorOperator extends Operator {
    public SeniorOperator(int id, String fullName) {
        super(id, fullName);
    }

    @Override
    public String getRole() {
        return "Старший оператор";
    }
}
