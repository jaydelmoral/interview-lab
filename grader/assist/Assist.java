import com.sun.source.tree.*;
import com.sun.source.util.*;
import javax.lang.model.element.*;
import javax.lang.model.type.*;
import javax.lang.model.util.*;
import javax.tools.*;
import java.io.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.*;

/* Code assist for the editor (spec 0008, ADR-0030). Started by interview_lab/adapters/java_assist.py with `java Assist.java`
   and kept alive between requests: one JSON request per line on stdin, one JSON answer per line on stdout.

   It only ANALYSES. The sources live in memory and are parsed and type-checked by the JDK's own compiler API with annotation
   processing off; nothing is written to disk, nothing the person wrote is loaded or run. The compiler is told to carry on after
   errors because the code is half-written while someone types. Needs a JDK 17 or newer (the one the grader already requires).

   Operations: complete, signature, hover (spec 0008) and diagnostics (spec 0009, ADR-0031: the compiler's errors for the open file, with the
   imports that would fix an unresolved class). Suggestions also carry the import of a standard class that is not imported yet. */
public class Assist {
    static final String MARK = "__ilab__";
    static final int MAX_ITEMS = 500;
    static final int MAX_DIAGS = 50;

    // ------------------------------------------------------------------------------------------------ protocol
    public static void main(String[] args) throws Exception {
        PrintStream out = new PrintStream(new FileOutputStream(FileDescriptor.out), false, StandardCharsets.UTF_8);
        System.setOut(System.err);                                       // a stray print must never corrupt the protocol
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        try {
            warmUp();
        } catch (Throwable t) {
            // the first real request reports the problem
        }
        out.print("{\"ready\":true}\n");
        out.flush();
        String line;
        while ((line = in.readLine()) != null) {                         // EOF = the server is gone: exit
            if (line.isBlank()) continue;
            Map<String, Object> res = new LinkedHashMap<>();
            try {
                Map<String, Object> req = obj(new Parser(line).parse());
                res.put("id", req.get("id"));
                res.putAll(handle(req));
                res.put("ok", true);
            } catch (Throwable t) {
                res.put("ok", false);
                res.put("error", t.getClass().getSimpleName());
            }
            out.print(Json.write(res));
            out.print('\n');
            out.flush();
        }
    }

    @SuppressWarnings("unchecked")
    static Map<String, Object> obj(Object o) {
        return (Map<String, Object>) o;
    }

    @SuppressWarnings("unchecked")
    static List<Object> list(Object o) {
        return (List<Object>) o;
    }

    static String str(Object o) {
        return o == null ? "" : o.toString();
    }

    static Map<String, Object> handle(Map<String, Object> req) throws Exception {
        List<Src> srcs = new ArrayList<>();
        Src cur = null;
        String file = str(req.get("file"));
        for (Object f : list(req.get("files"))) {
            Map<String, Object> m = obj(f);
            Src s = new Src(str(m.get("name")), str(m.get("text")));
            srcs.add(s);
            if (s.name.equals(file)) cur = s;
        }
        if (cur == null) throw new IllegalArgumentException("file");
        Number given = (Number) req.get("offset");                                       // diagnostics has no cursor
        int offset = given == null ? 0 : Math.max(0, Math.min(given.intValue(), cur.text.length()));
        switch (str(req.get("op"))) {
            case "complete": return complete(srcs, cur, offset);
            case "signature": return signature(srcs, cur, offset);
            case "hover": return hover(srcs, cur, offset);
            case "diagnostics": return diagnostics(srcs, cur);
            default: throw new IllegalArgumentException("op");
        }
    }

    static void warmUp() throws Exception {
        String code = "import java.util.*;\nclass Warm { int f(List<String> xs) { xs.\n return 0; } }\n";
        Src s = new Src("Warm.java", code);
        complete(List.of(s), s, code.indexOf("xs.") + 3);
        String bad = "class Warm2 { List<String> xs = new ArrayList<>(); int g() { return y; } }\n";    // an unresolved class: this builds the import index too
        Src b = new Src("Warm2.java", bad);
        diagnostics(List.of(b), b);
    }

    // ------------------------------------------------------------------------------------------------ the compiler
    static final class Src extends SimpleJavaFileObject {
        final String name;
        String text;

        Src(String name, String text) {
            super(URI.create("string:///" + name), Kind.SOURCE);
            this.name = name;
            this.text = text;
        }

        @Override
        public CharSequence getCharContent(boolean ignoreEncodingErrors) {
            return text;
        }
    }

    static final class Analysis implements AutoCloseable {
        JavacTask task;
        StandardJavaFileManager fm;
        Trees trees;
        Elements els;
        Types types;
        SourcePositions sp;
        final Map<Src, CompilationUnitTree> units = new IdentityHashMap<>();

        @Override
        public void close() {
            try {
                if (fm != null) fm.close();
            } catch (IOException e) {
                // nothing to do
            }
        }
    }

    /* Parses the sources; the compiler's messages go to `sink`. Type-checking is a separate step (attribute): the diagnostics skip it when
       the open file has syntax errors. */
    static Analysis open(List<Src> srcs, DiagnosticListener<JavaFileObject> sink) throws IOException {
        JavaCompiler jc = ToolProvider.getSystemJavaCompiler();
        if (jc == null) throw new IllegalStateException("no compiler");
        Analysis a = new Analysis();
        try {
            a.fm = jc.getStandardFileManager(d -> { }, null, StandardCharsets.UTF_8);
            a.task = (JavacTask) jc.getTask(null, a.fm, sink, List.of("-proc:none", "-XDshould-stop.ifError=FLOW"), null, srcs);
            for (CompilationUnitTree cu : a.task.parse()) {
                for (Src s : srcs) {
                    if (cu.getSourceFile().toUri().equals(s.toUri())) a.units.put(s, cu);   // the compiler hands back a wrapper, not our object
                }
            }
        } catch (Throwable e) {
            a.close();
            throw e;
        }
        return a;
    }

    static void attribute(Analysis a) throws IOException {
        a.task.analyze();
        a.trees = Trees.instance(a.task);
        a.els = a.task.getElements();
        a.types = a.task.getTypes();
        a.sp = a.trees.getSourcePositions();
    }

    static Analysis analyze(List<Src> srcs) throws IOException {
        Analysis a = open(srcs, d -> { });
        try {
            attribute(a);
        } catch (Throwable e) {
            a.close();
            throw e;
        }
        return a;
    }

    // ------------------------------------------------------------------------------------------------ text helpers
    static final int NORMAL = 0, LINE = 1, BLOCK = 2, STR = 3, CHR = 4, TEXTBLOCK = 5;

    /* Where does the cursor sit: in code, in a comment, in a string or in a char literal? */
    static int lexState(String t, int end) {
        int st = NORMAL;
        for (int i = 0; i < end; i++) {
            char c = t.charAt(i);
            char n = i + 1 < t.length() ? t.charAt(i + 1) : '\0';
            boolean triple = c == '"' && n == '"' && i + 2 < t.length() && t.charAt(i + 2) == '"';
            switch (st) {
                case NORMAL:
                    if (c == '/' && n == '/') { st = LINE; i++; }
                    else if (c == '/' && n == '*') { st = BLOCK; i++; }
                    else if (triple) { st = TEXTBLOCK; i += 2; }
                    else if (c == '"') st = STR;
                    else if (c == '\'') st = CHR;
                    break;
                case LINE:
                    if (c == '\n') st = NORMAL;
                    break;
                case BLOCK:
                    if (c == '*' && n == '/') { st = NORMAL; i++; }
                    break;
                case STR:
                    if (c == '\\') i++;
                    else if (c == '"' || c == '\n') st = NORMAL;
                    break;
                case CHR:
                    if (c == '\\') i++;
                    else if (c == '\'' || c == '\n') st = NORMAL;
                    break;
                default:
                    if (c == '\\') i++;
                    else if (triple) { st = NORMAL; i += 2; }
            }
        }
        return st;
    }

    static boolean idPart(char c) {
        return Character.isJavaIdentifierPart(c);
    }

    static String wordBefore(String t, int q) {
        int e = q + 1, s = e;
        while (s > 0 && idPart(t.charAt(s - 1))) s--;
        return t.substring(s, e);
    }

    static boolean lineStarts(String t, int pos, String... words) {
        int s = pos;
        while (s > 0 && t.charAt(s - 1) != '\n') s--;
        while (s < pos && Character.isWhitespace(t.charAt(s))) s++;
        for (String w : words) {
            if (t.startsWith(w, s) && s + w.length() < t.length() && Character.isWhitespace(t.charAt(s + w.length()))) return true;
        }
        return false;
    }

    /* What the editor will keep anyway: the first typed letter starts a word of the name (its beginning, after _ or $, or a capital
       letter: `ArL` finds ArrayList), the others follow in order. Cutting here keeps the answer small without hiding anything. */
    static boolean humpMatch(String name, String prefix) {
        String p = prefix.toLowerCase();
        for (int s = 0; s < name.length(); s++) {
            char c = name.charAt(s);
            boolean start = s == 0 || name.charAt(s - 1) == '_' || name.charAt(s - 1) == '$'
                || (Character.isUpperCase(c) && !Character.isUpperCase(name.charAt(s - 1)));
            if (!start || Character.toLowerCase(c) != p.charAt(0)) continue;
            int j = 1;
            for (int i = s + 1; i < name.length() && j < p.length(); i++) {
                if (Character.toLowerCase(name.charAt(i)) == p.charAt(j)) j++;
            }
            if (j == p.length()) return true;
        }
        return false;
    }

    static void sortItems(List<Map<String, Object>> items) {
        items.sort(Comparator.<Map<String, Object>>comparingInt(m -> (Integer) m.get("rank"))
            .thenComparing(m -> ((String) m.get("label")).toLowerCase()).thenComparing(m -> (String) m.get("label")));
    }

    // ------------------------------------------------------------------------------------------------ type names
    static String typeName(TypeElement te) {
        Element enc = te.getEnclosingElement();
        String n = te.getSimpleName().toString();
        return enc instanceof TypeElement ? typeName((TypeElement) enc) + "." + n : n;
    }

    /* Simple names, not the long ones the compiler prints: Map.Entry<String, Integer>, not java.util.Map.Entry<...>. */
    static String show(TypeMirror t) {
        if (t == null) return "";
        switch (t.getKind()) {
            case DECLARED: {
                DeclaredType d = (DeclaredType) t;
                TypeElement te = (TypeElement) d.asElement();
                String n = te.getSimpleName().length() == 0 ? "<anonymous>" : typeName(te);
                List<? extends TypeMirror> args = d.getTypeArguments();
                if (args.isEmpty()) return n;
                StringBuilder sb = new StringBuilder(n).append('<');
                for (int i = 0; i < args.size(); i++) sb.append(i > 0 ? ", " : "").append(show(args.get(i)));
                return sb.append('>').toString();
            }
            case ARRAY:
                return show(((ArrayType) t).getComponentType()) + "[]";
            case TYPEVAR: {
                TypeVariable v = (TypeVariable) t;
                String n = v.asElement().getSimpleName().toString();
                if (!n.startsWith("<")) return n;                                         // a captured wildcard has no real name
                if (v.getLowerBound().getKind() != TypeKind.NULL) return "? super " + show(v.getLowerBound());
                String up = show(v.getUpperBound());
                return up.equals("Object") ? "?" : "? extends " + up;
            }
            case WILDCARD: {
                WildcardType w = (WildcardType) t;
                if (w.getExtendsBound() != null) return "? extends " + show(w.getExtendsBound());
                if (w.getSuperBound() != null) return "? super " + show(w.getSuperBound());
                return "?";
            }
            case INTERSECTION: {
                StringBuilder sb = new StringBuilder();
                for (TypeMirror b : ((IntersectionType) t).getBounds()) sb.append(sb.length() > 0 ? " & " : "").append(show(b));
                return sb.toString();
            }
            default:
                return t.toString();
        }
    }

    static List<String> params(ExecutableElement m, ExecutableType mt) {
        List<? extends VariableElement> names = m.getParameters();
        List<? extends TypeMirror> types = mt.getParameterTypes();
        List<String> out = new ArrayList<>();
        for (int i = 0; i < types.size(); i++) {
            String type = show(types.get(i));
            if (m.isVarArgs() && i == types.size() - 1 && type.endsWith("[]")) type = type.substring(0, type.length() - 2) + "...";
            String name = i < names.size() ? names.get(i).getSimpleName().toString() : "";
            out.add(name.isEmpty() || name.matches("arg\\d+") ? type : type + " " + name);          // the JDK's classes carry no parameter names
        }
        return out;
    }

    static ExecutableType typeOf(Analysis a, DeclaredType site, ExecutableElement m) {
        try {
            if (site != null) return (ExecutableType) a.types.asMemberOf(site, m);
        } catch (RuntimeException e) {
            // not a member of that type: use the declaration
        }
        return (ExecutableType) m.asType();
    }

    static String kindName(ElementKind k) {
        switch (k) {
            case CLASS: return "class";
            case INTERFACE: case ANNOTATION_TYPE: return "interface";
            case ENUM: return "enum";
            case RECORD: return "record";
            case ENUM_CONSTANT: return "constant";
            case FIELD: case RECORD_COMPONENT: return "field";
            case PARAMETER: case EXCEPTION_PARAMETER: return "parameter";
            case METHOD: case CONSTRUCTOR: return "method";
            case PACKAGE: return "package";
            default: return "variable";
        }
    }

    static String packageOf(Element e) {
        Element p = e;
        while (p != null && p.getKind() != ElementKind.PACKAGE) p = p.getEnclosingElement();
        return p == null ? "" : ((PackageElement) p).getQualifiedName().toString();
    }

    static boolean accessible(Analysis a, Scope scope, Element e, DeclaredType site) {
        if (scope == null) return e.getModifiers().contains(Modifier.PUBLIC);
        try {
            return a.trees.isAccessible(scope, e, site);                                  // the compiler's own visibility rules
        } catch (RuntimeException ex) {
            return e.getModifiers().contains(Modifier.PUBLIC);
        }
    }

    static int rankOf(Element e, TypeElement site) {
        Element owner = e.getEnclosingElement();
        if (owner.equals(site)) return 0;                                                 // declared in the type itself
        if (owner instanceof TypeElement && ((TypeElement) owner).getQualifiedName().contentEquals("java.lang.Object")) return 2;
        return 1;                                                                         // inherited
    }

    // ------------------------------------------------------------------------------------------------ items
    static Map<String, Object> item(String label, String kind, String sig, String ret, int rank) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("label", label);
        m.put("kind", kind);
        if (sig != null) m.put("sig", sig);
        if (ret != null && !ret.isEmpty()) m.put("ret", ret);
        m.put("rank", rank);
        return m;
    }

    record Ov(List<String> params, String ret) { }

    /* The overloads of one method name, shown as a single entry (the hints list them all). */
    static final class Group {
        final String name;
        int rank = 9;
        final List<Ov> ovs = new ArrayList<>();
        final Set<String> keys = new HashSet<>();

        Group(String name) {
            this.name = name;
        }

        void add(String key, Ov o, int r) {
            if (keys.add(key)) {
                ovs.add(o);
                rank = Math.min(rank, r);
            }
        }

        Map<String, Object> toItem() {
            Ov best = ovs.get(0);
            boolean args = false;
            for (Ov o : ovs) {
                if (o.params.size() < best.params.size()) best = o;
                if (!o.params.isEmpty()) args = true;
            }
            Map<String, Object> m = item(name, "method", "(" + String.join(", ", best.params) + ")", best.ret, rank);
            m.put("ovl", ovs.size() - 1);
            m.put("args", args);
            return m;
        }
    }

    static void addMethod(Analysis a, Map<String, Group> groups, ExecutableElement m, DeclaredType site, TypeElement siteEl) {
        ExecutableType mt = typeOf(a, site, m);
        StringBuilder key = new StringBuilder(m.getSimpleName()).append('(');
        for (VariableElement p : m.getParameters()) key.append(a.types.erasure(p.asType())).append(',');
        groups.computeIfAbsent(m.getSimpleName().toString(), Group::new)
            .add(key.toString(), new Ov(params(m, mt), show(mt.getReturnType())), rankOf(m, siteEl));
    }

    static void finish(List<Map<String, Object>> items, Map<String, Group> groups) {
        for (Group g : groups.values()) items.add(g.toItem());
    }

    // ------------------------------------------------------------------------------------------------ complete
    static Map<String, Object> complete(List<Src> srcs, Src cur, int offset) throws Exception {
        String t = cur.text;
        Map<String, Object> res = new LinkedHashMap<>();
        List<Map<String, Object>> items = new ArrayList<>();
        res.put("items", items);
        if (lexState(t, offset) != NORMAL) {
            res.put("inCode", false);                                                     // inside a comment or a string: nothing to offer
            return res;
        }
        int ps = offset, pe = offset;
        while (ps > 0 && idPart(t.charAt(ps - 1))) ps--;
        while (pe < t.length() && idPart(t.charAt(pe))) pe++;
        if (ps < offset && Character.isDigit(t.charAt(ps))) return res;                  // a number, not a name
        int q = ps - 1;
        while (q >= 0 && Character.isWhitespace(t.charAt(q))) q--;
        char before = q >= 0 ? t.charAt(q) : '\0';
        boolean dot = before == '.' && !(q >= 1 && t.charAt(q - 1) == '.');              // `...` (varargs) is not a member access
        if (before == '@' || (before == ':' && q >= 1 && t.charAt(q - 1) == ':')) return res;   // annotations and method references: later
        if (!dot && lineStarts(t, ps, "import", "package")) return res;
        boolean typesOnly = !dot && wordBefore(t, q).equals("new");
        String prefix = t.substring(ps, offset);
        cur.text = t.substring(0, ps) + MARK + "()" + t.substring(pe);                   // a valid call where the cursor is: the parser keeps the rest intact
        try (Analysis a = analyze(srcs)) {
            CompilationUnitTree cu = a.units.get(cur);
            if (dot) members(a, cu, items);
            else scope(a, cu, items, typesOnly, prefix, t, ps);
        } finally {
            cur.text = t;
        }
        if (!prefix.isEmpty()) items.removeIf(m -> !humpMatch((String) m.get("label"), prefix));
        sortItems(items);
        if (items.size() > MAX_ITEMS) items.subList(MAX_ITEMS, items.size()).clear();
        return res;
    }

    /* ---- after a dot */
    static void members(Analysis a, CompilationUnitTree cu, List<Map<String, Object>> items) {
        new TreePathScanner<Void, Void>() {
            boolean done;

            @Override
            public Void visitMemberSelect(MemberSelectTree t, Void v) {
                if (!done && t.getIdentifier().contentEquals(MARK)) {
                    done = true;
                    memberItems(a, new TreePath(getCurrentPath(), t.getExpression()), items);
                    return null;
                }
                return super.visitMemberSelect(t, v);
            }

            @Override
            public Void visitErroneous(ErroneousTree t, Void v) {                        // the unfinished statement is wrapped in one
                for (Tree e : t.getErrorTrees()) scan(e, v);
                return null;
            }
        }.scan(cu, null);
    }

    static void memberItems(Analysis a, TreePath recv, List<Map<String, Object>> items) {
        Element el = a.trees.getElement(recv);
        TypeMirror tm = a.trees.getTypeMirror(recv);
        if (el != null && el.getKind() == ElementKind.PACKAGE) {
            for (Element e : el.getEnclosedElements()) {
                if ((e.getKind().isClass() || e.getKind().isInterface()) && e.getModifiers().contains(Modifier.PUBLIC)) {
                    items.add(item(e.getSimpleName().toString(), kindName(e.getKind()), null, null, 0));
                }
            }
            return;
        }
        if (tm == null) return;
        boolean isType = el != null && (el.getKind().isClass() || el.getKind().isInterface());
        Scope scope;
        try {
            scope = a.trees.getScope(recv);
        } catch (RuntimeException e) {
            scope = null;
        }
        Map<String, Group> groups = new LinkedHashMap<>();
        fromType(a, tm, isType, scope, groups, items);
        finish(items, groups);
    }

    static void fromType(Analysis a, TypeMirror tm, boolean isType, Scope scope, Map<String, Group> groups, List<Map<String, Object>> items) {
        switch (tm.getKind()) {
            case DECLARED:
                fromDeclared(a, (DeclaredType) tm, isType, scope, groups, items);
                break;
            case TYPEVAR:
                fromType(a, ((TypeVariable) tm).getUpperBound(), false, scope, groups, items);
                break;
            case INTERSECTION:
                for (TypeMirror b : ((IntersectionType) tm).getBounds()) fromType(a, b, false, scope, groups, items);
                break;
            case ARRAY: {
                items.add(item("length", "field", null, "int", 0));
                TypeElement object = a.els.getTypeElement("java.lang.Object");
                fromDeclared(a, (DeclaredType) object.asType(), false, scope, groups, items);
                break;
            }
            default:
                break;                                                                   // a primitive, void, null or an error: nothing to list
        }
    }

    static void fromDeclared(Analysis a, DeclaredType dt, boolean isType, Scope scope, Map<String, Group> groups, List<Map<String, Object>> items) {
        TypeElement te = (TypeElement) dt.asElement();
        Set<String> seen = new HashSet<>();
        for (Element e : a.els.getAllMembers(te)) {
            ElementKind k = e.getKind();
            boolean st = e.getModifiers().contains(Modifier.STATIC);
            if (k == ElementKind.METHOD) {
                if (st != isType || !accessible(a, scope, e, dt)) continue;
                addMethod(a, groups, (ExecutableElement) e, dt, te);
            } else if (k == ElementKind.FIELD || k == ElementKind.ENUM_CONSTANT) {
                if (st != isType || !accessible(a, scope, e, dt) || !seen.add(e.getSimpleName().toString())) continue;
                TypeMirror ft;
                try {
                    ft = a.types.asMemberOf(dt, e);
                } catch (RuntimeException ex) {
                    ft = e.asType();
                }
                items.add(item(e.getSimpleName().toString(), kindName(k), null, show(ft), rankOf(e, te)));
            } else if ((k.isClass() || k.isInterface()) && isType && accessible(a, scope, e, dt) && seen.add("T" + e.getSimpleName())) {
                items.add(item(e.getSimpleName().toString(), kindName(k), null, null, rankOf(e, te)));      // Map.Entry
            }
        }
    }

    /* ---- while typing a name */
    static void scope(Analysis a, CompilationUnitTree cu, List<Map<String, Object>> items, boolean typesOnly, String prefix, String text, int wordStart) {
        new TreePathScanner<Void, Void>() {
            boolean done;

            @Override
            public Void visitIdentifier(IdentifierTree t, Void v) {
                if (!done && t.getName().contentEquals(MARK)) {
                    done = true;
                    scopeItems(a, cu, getCurrentPath(), items, typesOnly, prefix, text, wordStart);
                }
                return null;
            }

            @Override
            public Void visitErroneous(ErroneousTree t, Void v) {
                for (Tree e : t.getErrorTrees()) scan(e, v);
                return null;
            }
        }.scan(cu, null);
    }

    static boolean isLocal(ElementKind k) {
        return k == ElementKind.LOCAL_VARIABLE || k == ElementKind.PARAMETER || k == ElementKind.EXCEPTION_PARAMETER
            || k == ElementKind.RESOURCE_VARIABLE || k == ElementKind.BINDING_VARIABLE;
    }

    static void scopeItems(Analysis a, CompilationUnitTree cu, TreePath at, List<Map<String, Object>> items, boolean typesOnly, String prefix, String text, int wordStart) {
        Scope s0;
        try {
            s0 = a.trees.getScope(at);
        } catch (RuntimeException e) {
            return;
        }
        Set<String> seen = new HashSet<>();
        // locals, parameters and the types that are visible (java.lang, the imports), innermost first
        for (Scope c = s0; c != null; c = c.getEnclosingScope()) {
            for (Element e : c.getLocalElements()) {
                String n = e.getSimpleName().toString();
                ElementKind k = e.getKind();
                if (n.isEmpty() || n.equals("this") || n.equals("super") || n.equals(MARK)) continue;
                if (k.isClass() || k.isInterface()) {
                    if (seen.add("T" + n)) items.add(item(n, kindName(k), null, packageOf(e), 3));
                } else if (!typesOnly && isLocal(k) && seen.add("V" + n)) {
                    items.add(item(n, kindName(k), null, show(e.asType()), 0));
                }
            }
        }
        addVisibleTypes(a, cu, items, seen);
        addImportable(a, cu, items, seen, prefix, typesOnly, text, wordStart);
        if (typesOnly) return;
        // fields, methods and member types of the enclosing classes
        ExecutableElement method = s0.getEnclosingMethod();
        boolean onlyStatic = method != null && method.getModifiers().contains(Modifier.STATIC);
        Map<String, Group> groups = new LinkedHashMap<>();
        Set<String> taken = new HashSet<>();                                             // a name found in an inner class hides the outer ones
        for (TypeElement te = s0.getEnclosingClass(); te != null; te = outerOf(te)) {
            DeclaredType site = (DeclaredType) te.asType();
            Set<String> here = new HashSet<>();
            for (Element e : a.els.getAllMembers(te)) {
                ElementKind k = e.getKind();
                String n = e.getSimpleName().toString();
                boolean st = e.getModifiers().contains(Modifier.STATIC);
                if (k == ElementKind.METHOD || k == ElementKind.FIELD || k == ElementKind.ENUM_CONSTANT) {
                    if ((onlyStatic && !st) || taken.contains(k == ElementKind.METHOD ? "M" + n : "V" + n) || !accessible(a, s0, e, site)) continue;
                    if (k == ElementKind.METHOD) {
                        addMethod(a, groups, (ExecutableElement) e, site, te);
                        here.add("M" + n);
                    } else if (seen.add("V" + n)) {
                        items.add(item(n, kindName(k), null, show(a.types.asMemberOf(site, e)), rankOf(e, te)));
                        here.add("V" + n);
                    }
                } else if ((k.isClass() || k.isInterface()) && accessible(a, s0, e, site) && seen.add("T" + n)) {
                    items.add(item(n, kindName(k), null, typeName(te), 3));
                }
            }
            taken.addAll(here);
            if (te.getModifiers().contains(Modifier.STATIC) || te.getKind() != ElementKind.CLASS) onlyStatic = true;     // no outer instance to reach
        }
        finish(items, groups);
    }

    static TypeElement outerOf(TypeElement te) {
        Element p = te.getEnclosingElement();
        while (p != null && !(p instanceof TypeElement)) p = p.getEnclosingElement();
        return (TypeElement) p;
    }

    /* Named imports and the classes of the same package (the exercise's other files) are not in the compiler's local scopes. */
    static void addVisibleTypes(Analysis a, CompilationUnitTree cu, List<Map<String, Object>> items, Set<String> seen) {
        TreePath root = new TreePath(cu);
        for (ImportTree imp : cu.getImports()) {
            if (imp.isStatic()) continue;
            String name = imp.getQualifiedIdentifier().toString();
            if (name.endsWith("*")) continue;
            Element e = a.els.getTypeElement(name);
            if (e != null && seen.add("T" + e.getSimpleName())) items.add(item(e.getSimpleName().toString(), kindName(e.getKind()), null, packageOf(e), 3));
        }
        String pkg = cu.getPackageName() == null ? "" : cu.getPackageName().toString();
        PackageElement pe = a.els.getPackageElement(pkg);
        if (pe != null) {
            for (Element e : pe.getEnclosedElements()) {
                if ((e.getKind().isClass() || e.getKind().isInterface()) && seen.add("T" + e.getSimpleName())) {
                    items.add(item(e.getSimpleName().toString(), kindName(e.getKind()), null, pkg, 3));
                }
            }
        }
    }

    // ------------------------------------------------------------------------------------------------ signature
    static Map<String, Object> signature(List<Src> srcs, Src cur, int offset) throws Exception {
        String t = cur.text;
        Map<String, Object> res = new LinkedHashMap<>();
        List<Map<String, Object>> sigs = new ArrayList<>();
        res.put("signatures", sigs);
        res.put("active", 0);
        res.put("param", 0);
        if (lexState(t, offset) != NORMAL) return res;
        int ps = offset, pe = offset;
        while (ps > 0 && idPart(t.charAt(ps - 1))) ps--;
        while (pe < t.length() && idPart(t.charAt(pe))) pe++;
        cur.text = t.substring(0, ps) + MARK + t.substring(pe);                          // the marker is an argument: its index is the parameter being typed
        try (Analysis a = analyze(srcs)) {
            CompilationUnitTree cu = a.units.get(cur);
            TreePath[] found = new TreePath[1];
            new TreePathScanner<Void, Void>() {
                @Override
                public Void visitIdentifier(IdentifierTree id, Void v) {
                    if (found[0] == null && id.getName().contentEquals(MARK)) found[0] = getCurrentPath();
                    return null;
                }

                @Override
                public Void visitErroneous(ErroneousTree e, Void v) {
                    for (Tree x : e.getErrorTrees()) scan(x, v);
                    return null;
                }
            }.scan(cu, null);
            if (found[0] != null) signaturesAt(a, found[0], res, sigs);
        } finally {
            cur.text = t;
        }
        return res;
    }

    static void signaturesAt(Analysis a, TreePath marker, Map<String, Object> res, List<Map<String, Object>> sigs) {
        Tree child = marker.getLeaf();
        for (TreePath par = marker.getParentPath(); par != null; child = par.getLeaf(), par = par.getParentPath()) {
            Tree node = par.getLeaf();
            if (node instanceof BlockTree || node instanceof ClassTree || node instanceof MethodTree) return;     // a statement boundary: not inside a call
            int idx;
            if (node instanceof MethodInvocationTree && (idx = ((MethodInvocationTree) node).getArguments().indexOf(child)) >= 0) {
                callSignatures(a, par, (MethodInvocationTree) node, idx, res, sigs);
                return;
            }
            if (node instanceof NewClassTree && (idx = ((NewClassTree) node).getArguments().indexOf(child)) >= 0) {
                constructorSignatures(a, par, (NewClassTree) node, idx, res, sigs);
                return;
            }
        }
    }

    static DeclaredType declaredOf(TypeMirror tm) {
        if (tm == null) return null;
        if (tm.getKind() == TypeKind.DECLARED) return (DeclaredType) tm;
        if (tm.getKind() == TypeKind.TYPEVAR) return declaredOf(((TypeVariable) tm).getUpperBound());
        if (tm.getKind() == TypeKind.INTERSECTION) return declaredOf(((IntersectionType) tm).getBounds().get(0));
        return null;
    }

    static void callSignatures(Analysis a, TreePath call, MethodInvocationTree mi, int arg, Map<String, Object> res, List<Map<String, Object>> sigs) {
        Scope scope;
        try {
            scope = a.trees.getScope(call);
        } catch (RuntimeException e) {
            return;
        }
        ExpressionTree sel = mi.getMethodSelect();
        List<ExecutableElement> cands = new ArrayList<>();
        DeclaredType site = null;
        String name;
        if (sel instanceof MemberSelectTree) {
            MemberSelectTree ms = (MemberSelectTree) sel;
            name = ms.getIdentifier().toString();
            site = declaredOf(a.trees.getTypeMirror(new TreePath(new TreePath(call, sel), ms.getExpression())));
            if (site == null) return;
            cands = named(a, (TypeElement) site.asElement(), name, scope, site, false);
        } else if (sel instanceof IdentifierTree) {
            name = ((IdentifierTree) sel).getName().toString();
            TypeElement encl = scope.getEnclosingClass();
            if (name.equals("this") || name.equals("super")) {
                if (encl == null) return;
                TypeElement target = encl;
                if (name.equals("super")) {
                    DeclaredType sup = declaredOf(encl.getSuperclass());
                    if (sup == null) return;
                    target = (TypeElement) sup.asElement();
                }
                site = (DeclaredType) target.asType();
                cands = named(a, target, "<init>", scope, site, true);
                name = target.getSimpleName().toString();
            } else {
                for (TypeElement te = encl; te != null && cands.isEmpty(); te = outerOf(te)) {
                    site = (DeclaredType) te.asType();
                    cands = named(a, te, name, scope, site, false);
                }
            }
        } else {
            return;
        }
        fill(a, cands, site, name, false, arg, res, sigs);
    }

    static void constructorSignatures(Analysis a, TreePath at, NewClassTree nc, int arg, Map<String, Object> res, List<Map<String, Object>> sigs) {
        DeclaredType dt = declaredOf(a.trees.getTypeMirror(new TreePath(at, nc.getIdentifier())));
        if (dt == null) return;
        Scope scope;
        try {
            scope = a.trees.getScope(at);
        } catch (RuntimeException e) {
            return;
        }
        TypeElement te = (TypeElement) dt.asElement();
        DeclaredType site = (DeclaredType) te.asType();                                  // the generic declaration: ArrayList(Collection<? extends E>)
        fill(a, named(a, te, "<init>", scope, site, true), site, te.getSimpleName().toString(), true, arg, res, sigs);
    }

    static List<ExecutableElement> named(Analysis a, TypeElement te, String name, Scope scope, DeclaredType site, boolean constructors) {
        List<ExecutableElement> out = new ArrayList<>();
        Set<String> keys = new HashSet<>();
        Iterable<? extends Element> all = constructors ? te.getEnclosedElements() : a.els.getAllMembers(te);
        for (Element e : all) {
            if (constructors ? e.getKind() != ElementKind.CONSTRUCTOR : (e.getKind() != ElementKind.METHOD || !e.getSimpleName().contentEquals(name))) continue;
            if (!accessible(a, scope, e, site)) continue;
            StringBuilder key = new StringBuilder();
            for (VariableElement p : ((ExecutableElement) e).getParameters()) key.append(a.types.erasure(p.asType())).append(',');
            if (keys.add(key.toString())) out.add((ExecutableElement) e);
        }
        return out;
    }

    static void fill(Analysis a, List<ExecutableElement> cands, DeclaredType site, String name, boolean ctor, int arg, Map<String, Object> res, List<Map<String, Object>> sigs) {
        cands.sort(Comparator.comparingInt(m -> m.getParameters().size()));
        int active = -1;
        for (ExecutableElement m : cands) {
            ExecutableType mt = typeOf(a, site, m);
            List<String> ps = params(m, mt);
            Map<String, Object> s = new LinkedHashMap<>();
            s.put("name", name);
            s.put("params", ps);
            s.put("ret", ctor ? "" : show(mt.getReturnType()));
            if (active < 0 && (ps.size() > arg || m.isVarArgs())) active = sigs.size();
            sigs.add(s);
        }
        res.put("active", Math.max(active, 0));
        res.put("param", arg);
    }

    // ------------------------------------------------------------------------------------------------ hover
    static Map<String, Object> hover(List<Src> srcs, Src cur, int offset) throws Exception {
        Map<String, Object> res = new LinkedHashMap<>();
        String text = cur.text;
        try (Analysis a = analyze(srcs)) {
            CompilationUnitTree cu = a.units.get(cur);
            Object[] best = new Object[3];                                               // path, start, end of the smallest name under the cursor
            new TreePathScanner<Void, Void>() {
                void consider(TreePath p, int s, int e) {
                    if (s < 0 || e <= s || offset < s || offset > e) return;
                    if (best[0] == null || e - s <= (Integer) best[2] - (Integer) best[1]) { best[0] = p; best[1] = s; best[2] = e; }
                }

                @Override
                public Void visitIdentifier(IdentifierTree t, Void v) {
                    consider(getCurrentPath(), (int) a.sp.getStartPosition(cu, t), (int) a.sp.getEndPosition(cu, t));
                    return null;
                }

                @Override
                public Void visitMemberSelect(MemberSelectTree t, Void v) {
                    int e = (int) a.sp.getEndPosition(cu, t), s = e - t.getIdentifier().length();
                    if (s >= 0 && e <= text.length() && text.substring(s, e).contentEquals(t.getIdentifier())) consider(getCurrentPath(), s, e);
                    return super.visitMemberSelect(t, v);
                }

                @Override
                public Void visitVariable(VariableTree t, Void v) {                      // the name where it is declared
                    int from = (int) a.sp.getStartPosition(cu, t), to = (int) a.sp.getEndPosition(cu, t);
                    int typeEnd = t.getType() == null ? -1 : (int) a.sp.getEndPosition(cu, t.getType());
                    if (from >= 0 && to > from) {
                        int i = text.indexOf(t.getName().toString(), Math.max(from, typeEnd));
                        if (i >= 0 && i < to) consider(getCurrentPath(), i, i + t.getName().length());
                    }
                    return super.visitVariable(t, v);
                }

                @Override
                public Void visitErroneous(ErroneousTree t, Void v) {
                    for (Tree e : t.getErrorTrees()) scan(e, v);
                    return null;
                }
            }.scan(cu, null);
            if (best[0] != null) {
                Map<String, Object> h = describe(a, (TreePath) best[0]);
                if (h != null) {
                    h.put("start", best[1]);
                    h.put("end", best[2]);
                    res.put("hover", h);
                }
            }
        }
        return res;
    }

    static Map<String, Object> describe(Analysis a, TreePath path) {
        Element el = a.trees.getElement(path);
        if (el == null || el.asType().getKind() == TypeKind.ERROR) return null;           // an unknown name: the underline says so, hover has nothing to add
        TypeMirror tm = a.trees.getTypeMirror(path);
        String text, from = "";
        ElementKind k = el.getKind();
        if (k == ElementKind.METHOD || k == ElementKind.CONSTRUCTOR) {
            ExecutableElement m = (ExecutableElement) el;
            ExecutableType mt = tm instanceof ExecutableType ? (ExecutableType) tm : (ExecutableType) m.asType();
            String name = k == ElementKind.CONSTRUCTOR ? m.getEnclosingElement().getSimpleName().toString() : m.getSimpleName().toString();
            text = (k == ElementKind.CONSTRUCTOR ? "" : show(mt.getReturnType()) + " ") + name + "(" + String.join(", ", params(m, mt)) + ")";
            from = typeName((TypeElement) m.getEnclosingElement());
        } else if (k.isClass() || k.isInterface()) {
            text = kindName(k) + " " + show(el.asType());
            from = packageOf(el);
        } else if (k == ElementKind.PACKAGE) {
            text = "package " + ((PackageElement) el).getQualifiedName();
        } else {
            TypeMirror vt = tm != null && tm.getKind() != TypeKind.ERROR && tm.getKind() != TypeKind.EXECUTABLE ? tm : el.asType();
            text = show(vt) + " " + el.getSimpleName();
            if (k == ElementKind.FIELD || k == ElementKind.ENUM_CONSTANT) from = typeName((TypeElement) el.getEnclosingElement());
        }
        Map<String, Object> h = new LinkedHashMap<>();
        h.put("text", text);
        if (!from.isEmpty()) h.put("from", from);
        return h;
    }

    // ------------------------------------------------------------------------------------------------ errors and imports (spec 0009)
    /* The public types of the standard packages that a person practising for an interview imports, most common first: the order is the
       rank, so java.util.Date comes before java.sql.Date. java.lang needs no import; AWT and Swing are left out on purpose. */
    static final String[] IMPORT_PACKAGES = {
        "java.util", "java.util.function", "java.util.stream", "java.util.concurrent", "java.util.concurrent.atomic", "java.util.concurrent.locks",
        "java.util.regex", "java.io", "java.nio.file", "java.nio.charset", "java.nio", "java.time", "java.time.format", "java.time.temporal",
        "java.math", "java.text", "java.net", "java.net.http", "java.util.logging", "java.sql", "java.security"};
    /* Dropped on purpose: the single-file exercises are always Solution.java whatever the class is called, and the grader names the file itself. */
    static final Set<String> SKIPPED_ERRORS = Set.of("compiler.err.class.public.should.be.in.file");

    record Imp(String simple, String fqn, String pkg, String kind) { }

    static List<Imp> importIndex;                                                        // names only: nothing of the compiler is kept alive

    static List<Imp> importable(Analysis a) {
        if (importIndex == null) {
            List<Imp> all = new ArrayList<>();
            for (String p : IMPORT_PACKAGES) {
                PackageElement pe = a.els.getPackageElement(p);
                if (pe == null) continue;                                                // a package this JDK does not have
                for (Element e : pe.getEnclosedElements()) {
                    if ((e.getKind().isClass() || e.getKind().isInterface()) && e.getModifiers().contains(Modifier.PUBLIC)) {
                        all.add(new Imp(e.getSimpleName().toString(), ((TypeElement) e).getQualifiedName().toString(), p, kindName(e.getKind())));
                    }
                }
            }
            importIndex = all;
        }
        return importIndex;
    }

    static Map<String, Object> edit(String t, int offset, String text) {
        if (offset < 0 || offset > t.length()) return null;
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("offset", offset);
        m.put("text", text);
        return m;
    }

    static int lineStart(String t, int pos) {
        int s = Math.min(pos, t.length());
        while (s > 0 && t.charAt(s - 1) != '\n') s--;
        return s;
    }

    /* Where the line after `pos` begins; the import goes there, on a line of its own (even when the text has no newline at the end). */
    static Map<String, Object> importAfter(String t, int pos, String text) {
        int i = t.indexOf('\n', Math.max(0, Math.min(pos, t.length())));
        return i < 0 ? edit(t, t.length(), "\n" + text) : edit(t, i + 1, text);
    }

    /* The edit that adds `import fqn;` to the text that was sent: {offset, text}. In alphabetical place among the non-static imports; else
       ahead of the first one; else after `package`; else at the top. null when it is not needed (already imported, or covered by an
       import on demand) or not possible (another class with that name is imported). */
    static Map<String, Object> importEdit(CompilationUnitTree cu, SourcePositions sp, String t, String fqn) {
        String pkg = fqn.substring(0, fqn.lastIndexOf('.')), simple = fqn.substring(fqn.lastIndexOf('.') + 1), line = "import " + fqn + ";\n";
        ImportTree before = null, after = null, firstStatic = null;
        for (ImportTree imp : cu.getImports()) {
            String name = imp.getQualifiedIdentifier().toString();
            if (imp.isStatic()) {
                if (firstStatic == null) firstStatic = imp;
                continue;
            }
            if (name.equals(fqn) || name.equals(pkg + ".*") || name.endsWith("." + simple)) return null;
            if (name.compareTo(fqn) < 0) before = imp;
            else if (after == null) after = imp;
        }
        if (after != null) return edit(t, lineStart(t, (int) sp.getStartPosition(cu, after)), line);
        if (before != null) return importAfter(t, (int) sp.getEndPosition(cu, before), line);
        if (firstStatic != null) return edit(t, lineStart(t, (int) sp.getStartPosition(cu, firstStatic)), line + "\n");     // ahead of the static ones
        PackageTree pt = cu.getPackage();
        if (pt != null) return importAfter(t, (int) sp.getEndPosition(cu, pt), "\n" + line);
        return edit(t, 0, line + (t.isEmpty() || t.startsWith("\n") ? "" : "\n"));
    }

    /* Types that are not imported yet, offered after the visible ones once a letter was typed (a capital letter, or any letter after `new`);
       the item carries the import. Not when the insertion point would touch the word being typed. */
    static void addImportable(Analysis a, CompilationUnitTree cu, List<Map<String, Object>> items, Set<String> seen, String prefix, boolean typesOnly, String text, int wordStart) {
        if (prefix.isEmpty() || !(typesOnly || Character.isUpperCase(prefix.charAt(0)))) return;
        for (Imp imp : importable(a)) {
            if (seen.contains("T" + imp.simple()) || !humpMatch(imp.simple(), prefix)) continue;
            Map<String, Object> edit = importEdit(cu, a.sp, text, imp.fqn());
            if (edit == null || (Integer) edit.get("offset") >= wordStart) continue;
            Map<String, Object> m = item(imp.simple(), imp.kind(), null, imp.pkg(), 4);
            m.put("imp", imp.fqn());
            m.put("edit", edit);
            items.add(m);
        }
    }

    /* The compiler's errors for one source, in the order it reported them. */
    static List<Diagnostic<? extends JavaFileObject>> errorsOf(DiagnosticCollector<JavaFileObject> dc, Src cur) {
        List<Diagnostic<? extends JavaFileObject>> out = new ArrayList<>();
        for (Diagnostic<? extends JavaFileObject> d : dc.getDiagnostics()) {
            if (d.getKind() == Diagnostic.Kind.ERROR && d.getSource() != null && d.getSource().toUri().equals(cur.toUri())) out.add(d);
        }
        return out;
    }

    /* The text a diagnostic points at. The compiler often reports an empty range. When it sits on a character (`missing return statement`
       points at the closing brace) that token is underlined; when it sits on a blank or at the end of the text (`';' expected` is just
       after the last token) the token before it is, or the next character at the very start of the text. */
    static int[] widen(String t, long start, long end) {
        int len = t.length();
        int s = (int) Math.max(0, Math.min(start, len)), e = (int) Math.max(s, Math.min(end, len));
        if (e > s) return new int[]{s, e};
        if (s < len && !Character.isWhitespace(t.charAt(s))) {
            int q = s + 1;
            if (idPart(t.charAt(s))) while (q < len && idPart(t.charAt(q))) q++;
            return new int[]{s, q};
        }
        int p = s;
        while (p > 0 && Character.isWhitespace(t.charAt(p - 1))) p--;
        if (p == 0) return new int[]{s, Math.min(len, s + 1)};
        int q = p - 1;
        if (idPart(t.charAt(q))) while (q > 0 && idPart(t.charAt(q - 1))) q--;
        return new int[]{q, p};
    }

    /* `cannot find symbol` on a capitalised name that is a standard class: the imports that would fix it (several when the name is in
       several packages, the most common first). */
    static List<Map<String, Object>> fixesFor(Analysis a, CompilationUnitTree cu, String t, String code, String word) {
        List<Map<String, Object>> fixes = new ArrayList<>();
        if (!code.startsWith("cant.resolve") || code.contains(".args") || !word.matches("[A-Z][A-Za-z0-9_$]*")) return fixes;
        for (Imp imp : importable(a)) {
            if (!imp.simple().equals(word)) continue;
            Map<String, Object> edit = importEdit(cu, a.sp, t, imp.fqn());
            if (edit == null) continue;
            Map<String, Object> f = new LinkedHashMap<>();
            f.put("fqn", imp.fqn());
            f.put("offset", edit.get("offset"));
            f.put("text", edit.get("text"));
            fixes.add(f);
        }
        return fixes;
    }

    /* The errors of the open file. Syntax first: when it has syntax errors only those are reported, because the other errors would be
       echoes of the parser's recovery. Offsets are UTF-16 units, like the editor's. */
    static Map<String, Object> diagnostics(List<Src> srcs, Src cur) throws Exception {
        Map<String, Object> res = new LinkedHashMap<>();
        List<Map<String, Object>> out = new ArrayList<>();
        res.put("diagnostics", out);
        String t = cur.text;
        DiagnosticCollector<JavaFileObject> dc = new DiagnosticCollector<>();
        try (Analysis a = open(srcs, dc)) {
            if (errorsOf(dc, cur).isEmpty()) attribute(a);
            CompilationUnitTree cu = a.units.get(cur);
            Set<String> seen = new HashSet<>();
            for (Diagnostic<? extends JavaFileObject> d : errorsOf(dc, cur)) {
                if (SKIPPED_ERRORS.contains(d.getCode())) continue;
                long from = d.getStartPosition() >= 0 ? d.getStartPosition() : d.getPosition();
                if (from < 0) continue;
                int[] r = widen(t, from, d.getEndPosition());
                int nl = t.indexOf('\n', r[0]);
                if (d.getPosition() >= 0 && (r[1] - r[0] > 80 || (nl >= 0 && nl < r[1]))) r = widen(t, d.getPosition(), d.getPosition());   // a whole method body or class: only the point it names
                String msg = d.getMessage(Locale.ENGLISH).strip();
                if (!seen.add(r[0] + ":" + r[1] + ":" + msg)) continue;
                if (out.size() == MAX_DIAGS) {
                    res.put("truncated", true);
                    break;
                }
                String code = d.getCode() == null ? "" : d.getCode().replaceFirst("^compiler\\.err\\.", "");
                Map<String, Object> m = new LinkedHashMap<>();
                m.put("start", r[0]);
                m.put("end", r[1]);
                m.put("line", 1 + (int) t.substring(0, r[0]).chars().filter(c -> c == '\n').count());
                m.put("msg", msg);
                m.put("code", code);
                List<Map<String, Object>> fixes = a.els == null ? List.of() : fixesFor(a, cu, t, code, t.substring(r[0], r[1]));
                if (!fixes.isEmpty()) m.put("fixes", fixes);
                out.add(m);
            }
        }
        out.sort(Comparator.comparingInt(m -> (Integer) m.get("start")));
        return res;
    }

    // ------------------------------------------------------------------------------------------------ JSON (the little we need)
    static final class Parser {
        final String s;
        int i = 0;

        Parser(String s) {
            this.s = s;
        }

        Object parse() {
            Object v = value();
            ws();
            if (i != s.length()) throw new IllegalArgumentException("json");
            return v;
        }

        void ws() {
            while (i < s.length() && Character.isWhitespace(s.charAt(i))) i++;
        }

        void expect(char c) {
            if (s.charAt(i++) != c) throw new IllegalArgumentException("json");
        }

        Object value() {
            ws();
            char c = s.charAt(i);
            if (c == '{') return object();
            if (c == '[') return array();
            if (c == '"') return string();
            if (s.startsWith("true", i)) { i += 4; return Boolean.TRUE; }
            if (s.startsWith("false", i)) { i += 5; return Boolean.FALSE; }
            if (s.startsWith("null", i)) { i += 4; return null; }
            int j = i;
            while (i < s.length() && "+-0123456789.eE".indexOf(s.charAt(i)) >= 0) i++;
            if (i == j) throw new IllegalArgumentException("json");
            String n = s.substring(j, i);
            return n.contains(".") || n.contains("e") || n.contains("E") ? (Number) Double.valueOf(n) : (Number) Long.valueOf(n);
        }

        Map<String, Object> object() {
            expect('{');
            Map<String, Object> m = new LinkedHashMap<>();
            ws();
            if (s.charAt(i) == '}') { i++; return m; }
            while (true) {
                ws();
                String k = string();
                ws();
                expect(':');
                m.put(k, value());
                ws();
                char c = s.charAt(i++);
                if (c == '}') return m;
                if (c != ',') throw new IllegalArgumentException("json");
            }
        }

        List<Object> array() {
            expect('[');
            List<Object> l = new ArrayList<>();
            ws();
            if (s.charAt(i) == ']') { i++; return l; }
            while (true) {
                l.add(value());
                ws();
                char c = s.charAt(i++);
                if (c == ']') return l;
                if (c != ',') throw new IllegalArgumentException("json");
            }
        }

        String string() {
            expect('"');
            StringBuilder sb = new StringBuilder();
            while (true) {
                char c = s.charAt(i++);
                if (c == '"') return sb.toString();
                if (c != '\\') { sb.append(c); continue; }
                char e = s.charAt(i++);
                switch (e) {
                    case 'n': sb.append('\n'); break;
                    case 't': sb.append('\t'); break;
                    case 'r': sb.append('\r'); break;
                    case 'b': sb.append('\b'); break;
                    case 'f': sb.append('\f'); break;
                    case 'u': sb.append((char) Integer.parseInt(s.substring(i, i + 4), 16)); i += 4; break;
                    default: sb.append(e);                                               // \" \\ \/
                }
            }
        }
    }

    static final class Json {
        static String write(Object o) {
            StringBuilder sb = new StringBuilder();
            put(sb, o);
            return sb.toString();
        }

        static void put(StringBuilder sb, Object o) {
            if (o == null) {
                sb.append("null");
            } else if (o instanceof String) {
                quote(sb, (String) o);
            } else if (o instanceof Boolean || o instanceof Number) {
                sb.append(o);
            } else if (o instanceof Map) {
                sb.append('{');
                boolean first = true;
                for (Map.Entry<?, ?> e : ((Map<?, ?>) o).entrySet()) {
                    if (!first) sb.append(',');
                    first = false;
                    quote(sb, String.valueOf(e.getKey()));
                    sb.append(':');
                    put(sb, e.getValue());
                }
                sb.append('}');
            } else if (o instanceof List) {
                sb.append('[');
                boolean first = true;
                for (Object x : (List<?>) o) {
                    if (!first) sb.append(',');
                    first = false;
                    put(sb, x);
                }
                sb.append(']');
            } else {
                quote(sb, String.valueOf(o));
            }
        }

        static void quote(StringBuilder sb, String s) {
            sb.append('"');
            for (int i = 0; i < s.length(); i++) {
                char c = s.charAt(i);
                switch (c) {
                    case '"': sb.append("\\\""); break;
                    case '\\': sb.append("\\\\"); break;
                    case '\n': sb.append("\\n"); break;
                    case '\r': sb.append("\\r"); break;
                    case '\t': sb.append("\\t"); break;
                    default:
                        if (c < 0x20 || c == 0x2028 || c == 0x2029) sb.append(String.format("\\u%04x", (int) c));
                        else sb.append(c);
                }
            }
            sb.append('"');
        }
    }
}
