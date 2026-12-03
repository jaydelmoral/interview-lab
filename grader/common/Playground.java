import java.lang.reflect.*;
import java.util.*;

/**
 * Corre UN método de la clase del estudiante con entradas escritas como literales JSON (el botón «Ejecutar»: ejemplos y entrada propia)
 * y escribe el resultado en forma canónica. No evalúa nada: las entradas son datos que este programa interpreta.
 *
 * Argumentos: nonce, clase, método, esperado (vacío si no hay), desordenado (0|1), entradas...
 * Salida: líneas «@@nonce:TIPO texto» después de lo que el propio programa imprimió (el nonce evita que sus prints se confundan con el protocolo).
 *   OUT valor · EXPECTED valor · MATCH true|false · ERR (INPUT|EXC) mensaje · LINE n · TRACE «línea texto» (varias) · TIME ms · MEM kb
 * Tipos admitidos (los que se pueden escribir en JSON): números, boolean, char, String, arreglos, List/Set/Map, Optional y enums.
 */
final class Playground {
    static String tag;
    static boolean started;

    static final class Bad extends RuntimeException {
        Bad(String m) { super(m); }
    }

    static void emit(String kind, Object text) {
        if (!started) { System.out.print("\n"); started = true; }       // el texto del programa sin salto de línea no se pega al protocolo
        System.out.print(tag + kind + " " + String.valueOf(text).replace('\n', ' ') + "\n");
        System.out.flush();
    }

    public static void main(String[] a) {
        tag = "@@" + a[0] + ":";
        String cls = a[1], method = a[2], expect = a[3];
        boolean unordered = "1".equals(a[4]);
        try {
            Class<?> c = Class.forName(cls);
            Method m = find(c, method, a.length - 5);
            if (m == null) throw new Bad(Check.t("no encuentro el método ", "cannot find the method ") + method + Check.t(" con ", " with ") + (a.length - 5) + Check.t(" parámetros", " parameters"));
            m.setAccessible(true);
            Type[] types = m.getGenericParameterTypes();
            Object[] args = new Object[types.length];
            for (int i = 0; i < types.length; i++) {
                try {
                    args[i] = convert(new Json(a[5 + i]).parse(), types[i]);
                } catch (Bad e) {
                    throw new Bad(Check.t("entrada ", "input ") + (i + 1) + ": " + e.getMessage());
                }
            }
            Object target = Modifier.isStatic(m.getModifiers()) ? null : c.getDeclaredConstructor().newInstance();
            long t0 = System.nanoTime();
            Object result;
            try {
                result = m.invoke(target, args);
            } catch (InvocationTargetException e) {
                fail(e.getCause() == null ? e : e.getCause(), cls);
                return;
            }
            long ms = (System.nanoTime() - t0) / 1_000_000;
            emit("OUT", canon(result, false));
            if (!expect.isEmpty()) {
                Object want;
                try {
                    want = convert(new Json(expect).parse(), m.getGenericReturnType());
                } catch (Bad e) {
                    throw new Bad(Check.t("salida esperada: ", "expected output: ") + e.getMessage());
                }
                emit("EXPECTED", canon(want, false));
                emit("MATCH", canon(want, unordered).equals(canon(result, unordered)));
            }
            emit("TIME", ms);
            emit("MEM", Runner.peakHeapKb());
        } catch (Bad e) {
            emit("ERR", "INPUT " + e.getMessage());
        } catch (ClassNotFoundException e) {
            emit("ERR", "INPUT " + Check.t("no encuentro la clase ", "cannot find the class ") + cls);
        } catch (Throwable t) {
            fail(t, cls);
        }
    }

    static Method find(Class<?> c, String name, int params) {
        for (Method m : c.getDeclaredMethods()) {
            if (m.getName().equals(name) && m.getParameterCount() == params && !m.isSynthetic()) return m;
        }
        return null;
    }

    /** Excepción del código del estudiante: su nombre, su mensaje, la línea (de su clase) donde ocurrió y su traza.
     *  TRACE «línea texto»: la línea es la del estudiante, o 0 para un marco de la biblioteca. */
    static void fail(Throwable t, String cls) {
        emit("ERR", "EXC " + t.getClass().getSimpleName() + (t.getMessage() == null ? "" : ": " + t.getMessage()));
        boolean first = true;
        int shown = 0;
        for (StackTraceElement f : t.getStackTrace()) {
            String c = f.getClassName();
            if (c.equals("Playground") || c.startsWith("java.lang.reflect.") || c.startsWith("jdk.internal.reflect.") || c.startsWith("sun.reflect.")) {
                if (shown > 0) break;                              // the call into the student's method ends the trace
                continue;
            }
            boolean mine = (c.equals(cls) || c.startsWith(cls + "$")) && f.getLineNumber() > 0;
            if (mine && first) {
                emit("LINE", f.getLineNumber());
                first = false;
            }
            emit("TRACE", (mine ? f.getLineNumber() : 0) + " " + c + "." + f.getMethodName() + " (" + f.getFileName() + (f.getLineNumber() > 0 ? ":" + f.getLineNumber() : "") + ")");
            if (++shown >= 12) break;
        }
    }

    // ------------------------------------------------------------------ JSON -> tipos de Java
    static Object convert(Object v, Type t) {
        if (t instanceof Class<?> c) return convertClass(v, c);
        if (t instanceof ParameterizedType p) {
            Class<?> raw = (Class<?>) p.getRawType();
            Type[] ta = p.getActualTypeArguments();
            if (raw == Optional.class) return v == null ? Optional.empty() : Optional.of(convert(v, ta[0]));
            if (v == null) return null;
            if (Map.class.isAssignableFrom(raw)) {
                if (!(v instanceof Map<?, ?> in)) throw new Bad(Check.t("se esperaba un objeto JSON {\"clave\": valor}", "a JSON object {\"key\": value} was expected"));
                Map<Object, Object> out = SortedMap.class.isAssignableFrom(raw) ? new TreeMap<>() : new LinkedHashMap<>();
                for (Map.Entry<?, ?> e : in.entrySet()) out.put(convertKey((String) e.getKey(), ta[0]), convert(e.getValue(), ta[1]));
                return out;
            }
            if (Collection.class.isAssignableFrom(raw) || raw == Iterable.class) {
                if (!(v instanceof List<?> in)) throw new Bad(Check.t("se esperaba una lista [a, b, c]", "a list [a, b, c] was expected"));
                Collection<Object> out = Set.class.isAssignableFrom(raw) ? (SortedSet.class.isAssignableFrom(raw) ? new TreeSet<>() : new LinkedHashSet<>())
                        : raw == Deque.class || raw == Queue.class ? new ArrayDeque<>() : new ArrayList<>();
                for (Object x : in) out.add(convert(x, ta[0]));
                return out;
            }
            throw new Bad(Check.t("tipo no admitido: ", "unsupported type: ") + p.getTypeName());
        }
        if (t instanceof GenericArrayType g) {
            if (v == null) return null;
            if (!(v instanceof List<?> in)) throw new Bad(Check.t("se esperaba una lista [a, b, c]", "a list [a, b, c] was expected"));
            Class<?> comp = rawOf(g.getGenericComponentType());
            Object arr = Array.newInstance(comp, in.size());
            for (int i = 0; i < in.size(); i++) Array.set(arr, i, convert(in.get(i), g.getGenericComponentType()));
            return arr;
        }
        if (t instanceof WildcardType w) return convert(v, w.getUpperBounds()[0]);
        if (t instanceof TypeVariable<?>) return v;
        throw new Bad(Check.t("tipo no admitido: ", "unsupported type: ") + t.getTypeName());
    }

    static Class<?> rawOf(Type t) {
        if (t instanceof Class<?> c) return c;
        if (t instanceof ParameterizedType p) return (Class<?>) p.getRawType();
        return Object.class;
    }

    static Object convertKey(String k, Type t) {
        Class<?> c = rawOf(t);
        if (c == String.class || c == Object.class) return k;
        try {
            if (c == Integer.class || c == int.class) return Integer.valueOf(k);
            if (c == Long.class || c == long.class) return Long.valueOf(k);
        } catch (NumberFormatException e) {
            throw new Bad(Check.t("la clave «", "the key \"") + k + Check.t("» no es un número", "\" is not a number"));
        }
        throw new Bad(Check.t("tipo de clave no admitido: ", "unsupported key type: ") + t.getTypeName());
    }

    static Object convertClass(Object v, Class<?> c) {
        if (v == null) {
            if (c.isPrimitive()) throw new Bad(Check.t("null no es válido para ", "null is not valid for ") + c.getSimpleName());
            return null;
        }
        if (c == Object.class) return v;
        if (c == int.class || c == Integer.class) return (int) whole(v, Integer.MIN_VALUE, Integer.MAX_VALUE, "int");
        if (c == long.class || c == Long.class) return whole(v, Long.MIN_VALUE, Long.MAX_VALUE, "long");
        if (c == short.class || c == Short.class) return (short) whole(v, Short.MIN_VALUE, Short.MAX_VALUE, "short");
        if (c == byte.class || c == Byte.class) return (byte) whole(v, Byte.MIN_VALUE, Byte.MAX_VALUE, "byte");
        if (c == double.class || c == Double.class) return number(v, "double").doubleValue();
        if (c == float.class || c == Float.class) return number(v, "float").floatValue();
        if (c == boolean.class || c == Boolean.class) {
            if (v instanceof Boolean b) return b;
            throw new Bad(Check.t("se esperaba true o false", "true or false was expected"));
        }
        if (c == char.class || c == Character.class) {
            if (v instanceof String s && s.length() == 1) return s.charAt(0);
            throw new Bad(Check.t("se esperaba un texto de un solo carácter, como \"a\"", "a one-character string such as \"a\" was expected"));
        }
        if (c == String.class) {
            if (v instanceof String s) return s;
            throw new Bad(Check.t("se esperaba un texto entre comillas, como \"hola\"", "a quoted string such as \"hello\" was expected"));
        }
        if (c.isEnum()) {
            try {
                @SuppressWarnings({"unchecked", "rawtypes"}) Object e = Enum.valueOf((Class) c, String.valueOf(v));
                return e;
            } catch (IllegalArgumentException e) {
                throw new Bad(Check.t("valor desconocido: ", "unknown value: ") + v);
            }
        }
        if (c.isArray()) {
            if (!(v instanceof List<?> in)) throw new Bad(Check.t("se esperaba una lista [a, b, c]", "a list [a, b, c] was expected"));
            Object arr = Array.newInstance(c.getComponentType(), in.size());
            for (int i = 0; i < in.size(); i++) Array.set(arr, i, convertClass(in.get(i), c.getComponentType()));
            return arr;
        }
        if (c == List.class || c == Collection.class || c == Iterable.class) return convert(v, new TypeOfList());
        if (c == Map.class && v instanceof Map<?, ?>) return v;
        throw new Bad(Check.t("tipo no admitido: ", "unsupported type: ") + c.getSimpleName() + Check.t(" (no se puede escribir como JSON)", " (it cannot be written as JSON)"));
    }

    /** List sin tipo declarado: sus elementos quedan como los leyó el JSON. */
    static final class TypeOfList implements ParameterizedType {
        public Type[] getActualTypeArguments() { return new Type[]{Object.class}; }
        public Type getRawType() { return List.class; }
        public Type getOwnerType() { return null; }
    }

    static Number number(Object v, String what) {
        if (v instanceof Number n) return n;
        throw new Bad(Check.t("se esperaba un número (" + what + ")", "a number (" + what + ") was expected"));
    }

    static long whole(Object v, long min, long max, String what) {
        Number n = number(v, what);
        double d = n.doubleValue();
        if (d != Math.rint(d) || Double.isInfinite(d)) throw new Bad(Check.t("se esperaba un entero (" + what + "), no ", "an integer (" + what + ") was expected, not ") + v);
        if (d < min || d > max) throw new Bad(Check.t("fuera del rango de " + what + ": ", "out of the range of " + what + ": ") + v);
        return n.longValue();
    }

    // ------------------------------------------------------------------ valor -> texto canónico
    /** Forma canónica (JSON sin espacios). Con `all`, toda lista queda ordenada: se usa solo para comparar cuando el orden no importa. Los Set y Map siempre se ordenan. */
    static String canon(Object o, boolean all) {
        if (o == null) return "null";
        if (o instanceof Optional<?> p) return p.isPresent() ? canon(p.get(), all) : "null";
        if (o instanceof String || o instanceof Character || o instanceof Enum<?>) return quote(String.valueOf(o));
        if (o instanceof Boolean || o instanceof Integer || o instanceof Long || o instanceof Short || o instanceof Byte) return String.valueOf(o);
        if (o instanceof Double || o instanceof Float) {
            double d = ((Number) o).doubleValue();
            return Double.isNaN(d) || Double.isInfinite(d) ? quote(String.valueOf(d)) : String.valueOf(o);
        }
        if (o.getClass().isArray()) {
            List<String> parts = new ArrayList<>();
            for (int i = 0, n = Array.getLength(o); i < n; i++) parts.add(canon(Array.get(o, i), all));
            return join(parts, all);
        }
        if (o instanceof Map<?, ?> m) {
            List<String> parts = new ArrayList<>();
            for (Map.Entry<?, ?> e : m.entrySet()) parts.add(quote(String.valueOf(e.getKey())) + ":" + canon(e.getValue(), all));
            Collections.sort(parts);
            return "{" + String.join(",", parts) + "}";
        }
        if (o instanceof Iterable<?> it) {
            List<String> parts = new ArrayList<>();
            for (Object x : it) parts.add(canon(x, all));
            return join(parts, all || o instanceof Set<?>);
        }
        return quote(String.valueOf(o));
    }

    static String join(List<String> parts, boolean sort) {
        if (sort) Collections.sort(parts);
        return "[" + String.join(",", parts) + "]";
    }

    static String quote(String s) {
        StringBuilder b = new StringBuilder("\"");
        for (char ch : s.toCharArray()) {
            switch (ch) {
                case '"': b.append("\\\""); break;
                case '\\': b.append("\\\\"); break;
                case '\n': b.append("\\n"); break;
                case '\r': b.append("\\r"); break;
                case '\t': b.append("\\t"); break;
                default:
                    if (ch < 0x20) b.append(String.format("\\u%04x", (int) ch));
                    else b.append(ch);
            }
        }
        return b.append('"').toString();
    }

    // ------------------------------------------------------------------ lector de JSON (lo justo)
    static final class Json {
        final String s;
        int i;

        Json(String s) { this.s = s; }

        Object parse() {
            ws();
            if (i >= s.length()) throw new Bad(Check.t("la entrada está vacía", "the input is empty"));
            Object v = value();
            ws();
            if (i < s.length()) throw err(Check.t("sobra texto después del valor", "there is extra text after the value"));
            return v;
        }

        Bad err(String m) {
            return new Bad(m + Check.t(" (posición ", " (position ") + (i + 1) + Check.t("). Usa JSON: [1,2,3], \"texto\", true, null", "). Use JSON: [1,2,3], \"text\", true, null"));
        }

        void ws() {
            while (i < s.length() && Character.isWhitespace(s.charAt(i))) i++;
        }

        Object value() {
            ws();
            if (i >= s.length()) throw err(Check.t("el valor está incompleto", "the value is incomplete"));
            char c = s.charAt(i);
            if (c == '[') return list();
            if (c == '{') return object();
            if (c == '"') return string();
            if (s.startsWith("true", i)) { i += 4; return Boolean.TRUE; }
            if (s.startsWith("false", i)) { i += 5; return Boolean.FALSE; }
            if (s.startsWith("null", i)) { i += 4; return null; }
            if (c == '-' || Character.isDigit(c)) return number();
            throw err(Check.t("no entiendo «", "cannot read \"") + c + Check.t("»", "\""));
        }

        List<Object> list() {
            List<Object> out = new ArrayList<>();
            i++;
            ws();
            if (i < s.length() && s.charAt(i) == ']') { i++; return out; }
            while (true) {
                out.add(value());
                ws();
                if (i >= s.length()) throw err(Check.t("falta ]", "missing ]"));
                char c = s.charAt(i++);
                if (c == ']') return out;
                if (c != ',') { i--; throw err(Check.t("se esperaba , o ]", ", or ] was expected")); }
            }
        }

        Map<String, Object> object() {
            Map<String, Object> out = new LinkedHashMap<>();
            i++;
            ws();
            if (i < s.length() && s.charAt(i) == '}') { i++; return out; }
            while (true) {
                ws();
                if (i >= s.length() || s.charAt(i) != '"') throw err(Check.t("la clave debe ir entre comillas", "the key must be quoted"));
                String k = string();
                ws();
                if (i >= s.length() || s.charAt(i++) != ':') { i--; throw err(Check.t("falta :", "missing :")); }
                out.put(k, value());
                ws();
                if (i >= s.length()) throw err(Check.t("falta }", "missing }"));
                char c = s.charAt(i++);
                if (c == '}') return out;
                if (c != ',') { i--; throw err(Check.t("se esperaba , o }", ", or } was expected")); }
            }
        }

        String string() {
            StringBuilder b = new StringBuilder();
            i++;
            while (i < s.length()) {
                char c = s.charAt(i++);
                if (c == '"') return b.toString();
                if (c != '\\') { b.append(c); continue; }
                if (i >= s.length()) break;
                char e = s.charAt(i++);
                switch (e) {
                    case 'n': b.append('\n'); break;
                    case 't': b.append('\t'); break;
                    case 'r': b.append('\r'); break;
                    case 'b': b.append('\b'); break;
                    case 'f': b.append('\f'); break;
                    case 'u':
                        if (i + 4 > s.length()) throw err(Check.t("secuencia \\u incompleta", "incomplete \\u sequence"));
                        try { b.append((char) Integer.parseInt(s.substring(i, i + 4), 16)); } catch (NumberFormatException x) { throw err(Check.t("secuencia \\u inválida", "invalid \\u sequence")); }
                        i += 4;
                        break;
                    default: b.append(e);                       // \" \\ \/
                }
            }
            throw err(Check.t("falta cerrar las comillas", "missing closing quote"));
        }

        Object number() {
            int start = i;
            if (s.charAt(i) == '-') i++;
            while (i < s.length() && (Character.isDigit(s.charAt(i)) || ".eE+-".indexOf(s.charAt(i)) >= 0)) i++;
            String t = s.substring(start, i);
            try {
                if (t.matches("-?\\d+")) {
                    try { return Long.parseLong(t); } catch (NumberFormatException big) { return Double.parseDouble(t); }
                }
                return Double.parseDouble(t);
            } catch (NumberFormatException e) {
                i = start;
                throw err(Check.t("número inválido: ", "invalid number: ") + t);
            }
        }
    }
}
