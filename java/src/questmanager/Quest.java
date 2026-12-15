package questmanager;

public class Quest {
    private final int id;
    private String name;
    private int durationMinutes;
    private double basePrice;
    private boolean active;

    public Quest(int id, String name, int durationMinutes, double basePrice) {
        if (id <= 0 || durationMinutes <= 0 || basePrice <= 0) {
            throw new IllegalArgumentException("Некорректные данные квеста");
        }
        this.id = id;
        this.name = name;
        this.durationMinutes = durationMinutes;
        this.basePrice = basePrice;
        this.active = true;
    }

    public int getId() { return id; }
    public String getName() { return name; }
    public int getDurationMinutes() { return durationMinutes; }
    public double getBasePrice() { return basePrice; }
    public boolean isActive() { return active; }

    public void setName(String name) {
        if (name == null || name.isBlank()) {
            throw new IllegalArgumentException("Название обязательно");
        }
        this.name = name;
    }

    public void setActive(boolean active) {
        this.active = active;
    }

    @Override
    public String toString() {
        return name + " (" + durationMinutes + " мин., "
                + basePrice + " руб.)";
    }
}
