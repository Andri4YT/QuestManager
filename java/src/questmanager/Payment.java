package questmanager;

import java.time.LocalDateTime;

public class Payment {
    private final int id;
    private final double amount;
    private final PaymentMethod method;
    private final LocalDateTime paidAt;

    public Payment(int id, double amount, PaymentMethod method) {
        if (id <= 0 || amount <= 0 || method == null) {
            throw new IllegalArgumentException("Некорректные данные оплаты");
        }
        this.id = id;
        this.amount = amount;
        this.method = method;
        this.paidAt = LocalDateTime.now();
    }

    public int getId() { return id; }
    public double getAmount() { return amount; }
    public PaymentMethod getMethod() { return method; }
    public LocalDateTime getPaidAt() { return paidAt; }
}
