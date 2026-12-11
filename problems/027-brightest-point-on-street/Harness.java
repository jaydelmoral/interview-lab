import java.util.*;

public class Harness {
    public static void main(String[] a) {
        Runner.run(a[0], Harness::t);
    }

    static void t(String id) throws Throwable {
        Solution s = new Solution();
        switch (id) {
            case "basic": {
                Check.eq(0, s.brightestPoint(new int[][]{{-2, 3}, {2, 2}, {5, 3}}), Check.t("ejemplo 1", "example 1"));
                Check.eq(-1, s.brightestPoint(new int[][]{{0, 1}, {4, 1}}), Check.t("ejemplo 2", "example 2"));
                Check.eq(1, s.brightestPoint(new int[][]{{0, 1}, {2, 1}}), Check.t("ejemplo 3", "example 3"));
                Check.eq(3, s.brightestPoint(new int[][]{{5, 2}, {5, 2}, {0, 10}}), Check.t("ejemplo 4", "example 4"));
                return;
            }
            case "touching": {
                Check.eq(1, s.brightestPoint(new int[][]{{0, 1}, {2, 1}}), Check.t("[-1,1] y [1,3] se tocan en el punto 1", "[-1,1] and [1,3] touch at point 1"));
                Check.eq(2, s.brightestPoint(new int[][]{{0, 2}, {4, 2}}), Check.t("[-2,2] y [2,6] se tocan en el punto 2", "[-2,2] and [2,6] touch at point 2"));
                Check.eq(0, s.brightestPoint(new int[][]{{0, 0}, {1, 0}}), Check.t("0 y 1 son puntos distintos: no se juntan", "0 and 1 are different points: they do not overlap"));
                return;
            }
            case "large": {
                int n = 100_000;
                int[][] spread = new int[n][];
                for (int i = 0; i < n; i++) spread[i] = new int[]{i * 1000, 100_000_000};
                Check.eq(-1000, s.brightestPoint(spread), Check.t("100 000 lámparas con radio 10⁸", "100,000 lamps with radius 10⁸"));
                Random rnd = new Random(2026);
                int off = 100_000_000, span = 2 * off + 1;
                int[][] random = new int[n][];
                for (int i = 0; i < n; i++) random[i] = new int[]{rnd.nextInt(span) - off, rnd.nextInt(off + 1)};
                Check.eq(byStarts(random), s.brightestPoint(random), Check.t("100 000 lámparas aleatorias", "100,000 random lamps"));
                return;
            }
            case "single": {
                Check.eq(7, s.brightestPoint(new int[][]{{7, 0}}), Check.t("una lámpara de radio 0", "one lamp of radius 0"));
                Check.eq(-5, s.brightestPoint(new int[][]{{-5, 0}}), Check.t("una lámpara de radio 0 en un punto negativo", "one lamp of radius 0 at a negative point"));
                Check.eq(-3, s.brightestPoint(new int[][]{{0, 3}}), Check.t("una sola lámpara: gana el inicio de su tramo", "a single lamp: the start of its range wins"));
                return;
            }
            case "tie": {
                Check.eq(-1, s.brightestPoint(new int[][]{{0, 1}, {4, 1}}), Check.t("empate: gana el punto más pequeño", "tie: the smallest point wins"));
                Check.eq(8, s.brightestPoint(new int[][]{{10, 2}, {20, 2}, {30, 2}}), Check.t("tres tramos separados con el mismo brillo", "three separate ranges with the same brightness"));
                return;
            }
            case "samepos": {
                Check.eq(3, s.brightestPoint(new int[][]{{5, 2}, {5, 2}, {0, 10}}), Check.t("lámparas en la misma posición", "lamps at the same position"));
                Check.eq(2, s.brightestPoint(new int[][]{{3, 1}, {3, 1}, {3, 1}}), Check.t("tres lámparas idénticas", "three identical lamps"));
                return;
            }
            default: throw new AssertionError(Check.t("prueba desconocida", "unknown test"));
        }
    }

    /** Another way to the answer: the best point is the start of some range; its brightness is (starts <= p) - (ends + 1 <= p). */
    static int byStarts(int[][] lamps) {
        int n = lamps.length;
        int[] starts = new int[n], ends = new int[n];
        for (int i = 0; i < n; i++) {
            starts[i] = lamps[i][0] - lamps[i][1];
            ends[i] = lamps[i][0] + lamps[i][1] + 1;
        }
        Arrays.sort(starts);
        Arrays.sort(ends);
        int best = starts[0], bestCount = 0, e = 0;
        for (int i = 0; i < n; i++) {
            int p = starts[i];
            while (e < n && ends[e] <= p) e++;
            int count = (i + 1) - e;
            if (i + 1 < n && starts[i + 1] == p) continue;   // count every range that starts at p before judging it
            if (count > bestCount) {
                bestCount = count;
                best = p;
            }
        }
        return best;
    }
}
