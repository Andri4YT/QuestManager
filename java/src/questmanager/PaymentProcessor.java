package questmanager;

public interface PaymentProcessor {
    void process(double amount);
    PaymentMethod getMethod();
}
