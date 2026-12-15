package questmanager;

public class Customer {
    private final int id;
    private String fullName;
    private String phone;
    private String email;

    public Customer(int id, String fullName, String phone, String email) {
        if (id <= 0 || fullName == null || fullName.isBlank()
                || phone == null || phone.isBlank()) {
            throw new IllegalArgumentException("Некорректные данные клиента");
        }
        this.id = id;
        this.fullName = fullName;
        this.phone = phone;
        this.email = email;
    }

    public int getId() { return id; }
    public String getFullName() { return fullName; }
    public String getPhone() { return phone; }
    public String getEmail() { return email; }

    public void setEmail(String email) {
        this.email = email;
    }

    @Override
    public String toString() {
        return fullName + " (" + phone + ")";
    }
}
