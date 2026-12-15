package questmanager;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class BookingService {
    private final Map<Integer, Booking> bookings = new HashMap<>();
    private final List<Payment> payments = new ArrayList<>();
    private int nextPaymentId = 1;

    public Booking createBooking(int id, Quest quest, Customer customer,
                                 int participants, LocalDateTime startAt) {
        if (bookings.containsKey(id)) {
            throw new IllegalArgumentException(
                    "Бронирование с таким номером уже существует"
            );
        }
        if (!quest.isActive()) {
            throw new IllegalStateException("Квест неактивен");
        }

        Booking booking = new Booking(
                id, quest, customer, participants, startAt
        );
        bookings.put(id, booking);
        return booking;
    }

    public void acceptPayment(int bookingId, PaymentProcessor processor) {
        Booking booking = getBooking(bookingId);

        if (processor == null) {
            throw new IllegalArgumentException("Способ оплаты не указан");
        }

        double amount = booking.getQuest().getBasePrice();
        processor.process(amount);

        Payment payment = new Payment(
                nextPaymentId++, amount, processor.getMethod()
        );
        booking.addPayment(payment);
        payments.add(payment);
    }

    public void assignOperator(int bookingId, Operator operator) {
        getBooking(bookingId).assignOperator(operator);
    }

    public void startQuest(int bookingId) {
        getBooking(bookingId).start();
    }

    public void completeQuest(int bookingId) {
        getBooking(bookingId).complete();
    }

    public void cancelBooking(int bookingId) {
        getBooking(bookingId).cancel();
    }

    public Booking getBooking(int bookingId) {
        Booking booking = bookings.get(bookingId);
        if (booking == null) {
            throw new IllegalArgumentException("Бронирование не найдено");
        }
        return booking;
    }

    public List<Booking> getAllBookings() {
        return new ArrayList<>(bookings.values());
    }

    public List<Payment> getAllPayments() {
        return new ArrayList<>(payments);
    }
}
