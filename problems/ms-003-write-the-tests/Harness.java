public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static void t(String id) throws Throwable {
        if (id.equals("correct")) {
            PricingServiceTest.run();
            return;
        }
        // any other id runs against a deliberately broken PricingService: the student's tests must FAIL on it
        try {
            PricingServiceTest.run();
        } catch (Throwable expected) {
            return;
        }
        throw new AssertionError("this broken version passes all your tests");
    }
}
