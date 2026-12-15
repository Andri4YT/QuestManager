package questmanager;

public class CashPaymentProcessor implements PaymentProcessor {
    @Override
    public void process(double amount) {
        System.out.println("Принята оплата наличными: " + amount + " руб.");
    }

    @Override
    public PaymentMethod getMethod() {
        return PaymentMethod.CASH;
    }
}
