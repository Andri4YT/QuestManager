package questmanager;

public class Operator extends Employee {
    public Operator(int id, String fullName) {
        super(id, fullName);
    }

    @Override
    public String getRole() {
        return "Оператор";
    }
}
