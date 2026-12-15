package questmanager;

public class CardPaymentProcessor implements PaymentProcessor {
    @Override
    public void process(double amount) {
        System.out.println("Принята оплата картой: " + amount + " руб.");
    }

    @Override
    public PaymentMethod getMethod() {
        return PaymentMethod.CARD;
    }
}
