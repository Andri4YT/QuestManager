package questmanager;

public abstract class Employee {
    private final int id;
    private final String fullName;

    protected Employee(int id, String fullName) {
        if (id <= 0 || fullName == null || fullName.isBlank()) {
            throw new IllegalArgumentException("Некорректные данные сотрудника");
        }
        this.id = id;
        this.fullName = fullName;
    }

    public int getId() { return id; }
    public String getFullName() { return fullName; }

    public abstract String getRole();
}
