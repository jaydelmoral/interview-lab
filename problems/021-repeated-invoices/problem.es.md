# Números de factura repetidos

El área de contabilidad recibe un flujo de números de factura y debe señalar cualquier número que se haya **emitido más de una vez**.

**Especificaciones:**

- Devuelve cada número de factura que aparece más de una vez, **cada uno una sola vez**.
- Ordénalos por el momento en que se detecta la repetición, es decir, por la posición de la **segunda** aparición del número.
- Los números son texto exacto: `F-1` y `f-1` son distintos. La entrada nunca es `null`, puede estar vacía y no debe modificarse.
- Hasta 300,000 números de factura por lote.

Implementa `static List<String> repeatedInvoices(List<String> invoiceIds)` en la clase `Solution`.

**Ejemplo:**

```java
repeatedInvoices(List.of("F-10", "F-11", "F-10", "F-12", "F-11", "F-10"))  // ["F-10", "F-11"]
```
