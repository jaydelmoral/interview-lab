class PricingServiceTest {

    static void run() {
        PricingService s = new PricingService();
        Check.eq(116L, s.total(100, 1, null), "one unit: 16 % tax");
        Check.eq(57L, s.total(49, 1, null), "tax rounds half up (56.84 becomes 57)");
        Check.eq(1044L, s.total(100, 9, null), "9 units: no volume discount");
        Check.eq(1102L, s.total(100, 10, null), "10 units: 5 % off");
        Check.eq(5400L, s.total(100, 49, null), "49 units: 5 % off");
        Check.eq(5220L, s.total(100, 50, null), "50 units: 10 % off");
        Check.eq(104L, s.total(100, 1, "SAVE10"), "coupon SAVE10");
        Check.eq(104L, s.total(100, 1, "save10"), "coupon in lower case");
        Check.eq(116L, s.total(100, 1, "OTHER"), "an unknown coupon does nothing");
        Check.raises(IllegalArgumentException.class, () -> s.total(100, 0, null), "quantity 0");
        Check.raises(IllegalArgumentException.class, () -> s.total(100, -1, null), "negative quantity");
        Check.raises(IllegalArgumentException.class, () -> s.total(-1, 1, null), "negative price");
    }
}
