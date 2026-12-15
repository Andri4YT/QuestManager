package questmanager;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

public class Booking {
    public enum Status {
        CONFIRMED, CANCELLED, STARTED, COMPLETED
    }

    private final int id;
    private final Quest quest;
    private final Customer customer;
    private final int participantsCount;
    private final LocalDateTime startAt;
    private final List<Payment> payments = new ArrayList<>();
    private final List<Operator> operators = new ArrayList<>();
    private Status status;

    public Booking(int id, Quest quest, Customer customer,
                   int participantsCount, LocalDateTime startAt) {
        if (id <= 0 || quest == null || customer == null
                || participantsCount <= 0 || startAt == null) {
            throw new IllegalArgumentException("Некорректное бронирование");
        }
        this.id = id;
        this.quest = quest;
        this.customer = customer;
        this.participantsCount = participantsCount;
        this.startAt = startAt;
        this.status = Status.CONFIRMED;
    }

    public int getId() { return id; }
    public Quest getQuest() { return quest; }
    public Customer getCustomer() { return customer; }
    public int getParticipantsCount() { return participantsCount; }
    public LocalDateTime getStartAt() { return startAt; }
    public Status getStatus() { return status; }
    public boolean isPaid() { return !payments.isEmpty(); }
    public List<Payment> getPayments() { return List.copyOf(payments); }
    public List<Operator> getOperators() { return List.copyOf(operators); }

    public void addPayment(Payment payment) {
        if (status != Status.CONFIRMED || isPaid()) {
            throw new IllegalStateException("Оплата невозможна");
        }
        payments.add(payment);
    }

    public void assignOperator(Operator operator) {
        if (operator == null) {
            throw new IllegalArgumentException("Оператор не указан");
        }
        if (!operators.contains(operator)) {
            operators.add(operator);
        }
    }

    public void cancel() {
        if (status != Status.CONFIRMED) {
            throw new IllegalStateException("Отмена невозможна");
        }
        status = Status.CANCELLED;
    }

    public void start() {
        if (status != Status.CONFIRMED || !isPaid()
                || operators.isEmpty()) {
            throw new IllegalStateException(
                    "Для начала необходимы оплата и назначенный оператор"
            );
        }
        status = Status.STARTED;
    }

    public void complete() {
        if (status != Status.STARTED) {
            throw new IllegalStateException("Квест ещё не начат");
        }
        status = Status.COMPLETED;
    }

    @Override
    public String toString() {
        return "Бронирование №" + id + ": " + quest.getName()
                + ", клиент: " + customer.getFullName()
                + ", статус: " + status
                + ", оплата: " + (isPaid() ? "получена" : "не получена");
    }
}
