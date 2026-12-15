package questmanager;

import java.time.LocalDateTime;

public class Main {
    public static void main(String[] args) {
        System.out.println("=== QuestManager: демонстрация Java ООП ===");

        Quest quest = new Quest(
                1, "Тайна старого особняка", 60, 3500
        );

        Customer customer = new Customer(
                1, "Иванов Иван Иванович",
                "+79990000000", "ivanov@example.com"
        );

        Operator operator = new Operator(
                1, "Петров Пётр Петрович"
        );

        BookingService service = new BookingService();

        Booking booking = service.createBooking(
                1,
                quest,
                customer,
                4,
                LocalDateTime.now().plusDays(1)
        );

        System.out.println("\nСоздано бронирование:");
        System.out.println(booking);

        service.assignOperator(1, operator);

        PaymentProcessor processor = new CardPaymentProcessor();
        service.acceptPayment(1, processor);

        service.startQuest(1);
        System.out.println("\nКвест начат:");
        System.out.println(booking);

        service.completeQuest(1);
        System.out.println("\nКвест завершён:");
        System.out.println(booking);

        System.out.println("\nКоличество платежей: "
                + service.getAllPayments().size());

        System.out.println("\nРоль сотрудника: " + operator.getRole());

        SeniorOperator senior = new SeniorOperator(
                2, "Сидоров Алексей Сергеевич"
        );
        System.out.println("Роль старшего сотрудника: "
                + senior.getRole());

        System.out.println("\nДемонстрация завершена.");
    }
}
