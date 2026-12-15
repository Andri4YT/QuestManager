package questmanager;

public class OnlinePaymentProcessor implements PaymentProcessor {
    @Override
    public void process(double amount) {
        System.out.println("Принята онлайн-оплата: " + amount + " руб.");
    }

    @Override
    public PaymentMethod getMethod() {
        return PaymentMethod.ONLINE;
    }
}
