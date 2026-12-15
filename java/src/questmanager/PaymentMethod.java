package questmanager;

public enum PaymentMethod {
    CASH("Наличные"),
    CARD("Банковская карта"),
    ONLINE("Онлайн");

    private final String title;

    PaymentMethod(String title) {
        this.title = title;
    }

    public String getTitle() {
        return title;
    }
}
