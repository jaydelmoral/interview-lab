import java.util.*;

class Solution {

    static List<String> repeatedInvoices(List<String> invoiceIds) {
        Set<String> seen = new HashSet<>();
        Set<String> reported = new HashSet<>();
        List<String> out = new ArrayList<>();
        for (String id : invoiceIds) {
            if (!seen.add(id) && reported.add(id)) out.add(id);
        }
        return out;
    }
}
