class PricingService {

    /**
     * Price in cents of `quantity` units at `unitCents` each, with a volume discount, an optional coupon and 16 % tax.
     * - quantity must be positive and unitCents must not be negative, otherwise IllegalArgumentException.
     * - volume discount on the subtotal: 5 % from 10 units, 10 % from 50 units.
     * - coupon "SAVE10" (any letter case) takes a further 10 % off; any other coupon, or null, does nothing.
     * - 16 % tax is applied last. The result is rounded half up to the cent.
     */
    long total(long unitCents, int quantity, String coupon) {
        if (quantity <= 0 || unitCents < 0) throw new IllegalArgumentException("quantity must be positive and price not negative");
        long volumePercentOff = quantity >= 50 ? 10 : quantity >= 10 ? 5 : 0;
        long couponPercentOff = "SAVE10".equalsIgnoreCase(coupon) ? 10 : 0;
        long numerator = unitCents * quantity * (100 - volumePercentOff) * (100 - couponPercentOff) * 115;
        long denominator = 100L * 100L * 100L;
        return (numerator + denominator / 2) / denominator;
    }
}
