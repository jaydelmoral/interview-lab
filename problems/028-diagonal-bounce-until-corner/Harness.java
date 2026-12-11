import java.util.*;

public class Harness {
    public static void main(String[] a) {
        Runner.run(a[0], Harness::t);
    }

    static void t(String id) throws Throwable {
        Solution s = new Solution();
        switch (id) {
            case "basic": {
                Check.eq(3, s.bouncesUntilCorner(3, 4, 1, 1, "DR"), Check.t("ejemplo 1", "example 1"));
                Check.eq(-1, s.bouncesUntilCorner(3, 3, 1, 0, "UR"), Check.t("ejemplo 2", "example 2"));
                Check.eq(0, s.bouncesUntilCorner(2, 5, 0, 4, "DL"), Check.t("ejemplo 3", "example 3"));
                return;
            }
            case "straight": {
                Check.eq(0, s.bouncesUntilCorner(4, 4, 1, 2, "UR"), Check.t("llega a una esquina sin rebotar (4x4 desde (1,2) hacia UR)", "it reaches a corner without bouncing (4x4 from (1,2) going UR)"));
                Check.eq(0, s.bouncesUntilCorner(5, 5, 2, 2, "DR"), Check.t("la diagonal principal de 5x5", "the main diagonal of 5x5"));
                return;
            }
            case "large": {
                Check.eq(walk(1000, 999, 1, 1, "DR"), s.bouncesUntilCorner(1000, 999, 1, 1, "DR"), Check.t("1000x999 desde (1,1) hacia DR", "1000x999 from (1,1) going DR"));
                Check.eq(walk(1000, 997, 500, 400, "UL"), s.bouncesUntilCorner(1000, 997, 500, 400, "UL"), Check.t("1000x997 desde (500,400) hacia UL", "1000x997 from (500,400) going UL"));
                return;
            }
            case "cycle": {
                Check.eq(-1, s.bouncesUntilCorner(3, 3, 1, 0, "UR"), Check.t("ciclo sin esquinas en 3x3", "a cycle with no corners in 3x3"));
                Check.eq(-1, s.bouncesUntilCorner(3, 3, 0, 1, "DL"), Check.t("otro ciclo en 3x3", "another cycle in 3x3"));
                Check.eq(-1, s.bouncesUntilCorner(5, 5, 1, 2, "DR"), Check.t("ninguna esquina de 5x5 tiene la paridad de (1,2)", "no corner of 5x5 has the parity of (1,2)"));
                Check.eq(-1, s.bouncesUntilCorner(101, 101, 50, 51, "UL"), Check.t("ciclo largo sin esquinas en 101x101", "a long cycle with no corners in 101x101"));
                return;
            }
            case "corner": {
                Check.eq(0, s.bouncesUntilCorner(5, 7, 0, 0, "DR"), Check.t("empieza en la esquina de arriba a la izquierda", "it starts in the top-left corner"));
                Check.eq(0, s.bouncesUntilCorner(5, 7, 0, 6, "DL"), Check.t("empieza en la esquina de arriba a la derecha", "it starts in the top-right corner"));
                Check.eq(0, s.bouncesUntilCorner(5, 7, 4, 0, "UR"), Check.t("empieza en la esquina de abajo a la izquierda", "it starts in the bottom-left corner"));
                Check.eq(0, s.bouncesUntilCorner(5, 7, 4, 6, "UL"), Check.t("empieza en la esquina de abajo a la derecha", "it starts in the bottom-right corner"));
                Check.eq(0, s.bouncesUntilCorner(5, 7, 0, 0, "UL"), Check.t("en una esquina la respuesta es 0 aunque la dirección apunte hacia afuera", "in a corner the answer is 0 even if the direction points outwards"));
                return;
            }
            case "tiny": {
                for (String d : new String[]{"UL", "UR", "DL", "DR"}) {
                    for (int r = 0; r < 2; r++) {
                        for (int c = 0; c < 2; c++) Check.eq(0, s.bouncesUntilCorner(2, 2, r, c, d), Check.t("en 2x2 toda celda es esquina: ", "in 2x2 every cell is a corner: ") + r + "," + c + " " + d);
                    }
                }
                return;
            }
            default: throw new AssertionError(Check.t("prueba desconocida", "unknown test"));
        }
    }

    /** The same walk written another way, without cycle detection: it stops at a corner, or gives up after more steps than there are states. */
    static int walk(int rows, int cols, int r, int c, String dir) {
        int dr = dir.charAt(0) == 'U' ? -1 : 1, dc = dir.charAt(1) == 'L' ? -1 : 1, bounces = 0;
        long limit = 4L * rows * cols + 4;
        for (long step = 0; step <= limit; step++) {
            if ((r == 0 || r == rows - 1) && (c == 0 || c == cols - 1)) return bounces;
            boolean flip = false;
            if (r + dr < 0 || r + dr >= rows) { dr = -dr; flip = true; }
            if (c + dc < 0 || c + dc >= cols) { dc = -dc; flip = true; }
            if (flip) bounces++;
            r += dr;
            c += dc;
        }
        return -1;
    }
}
