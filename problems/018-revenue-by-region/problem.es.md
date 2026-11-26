# Ingresos por región

Una cadena de tiendas registra cada venta con una región y un monto en centavos. Los reembolsos se registran como montos **negativos**. Finanzas quiere el ingreso neto de cada región.

**Especificaciones:**

- Devuelve un mapa de región a la suma de sus montos, reembolsos incluidos.
- Las regiones cuyo total neto es exactamente `0` se **omiten**.
- El mapa debe recorrer sus regiones en **orden alfabético**.
- Hasta medio millón de ventas; usa **colectores de Stream**.

Implementa `static Map<String, Long> revenueByRegion(List<Sale> sales)` en la clase `Solution` (el record `Sale` ya viene en la plantilla).

**Ejemplo:**

```java
List<Sale> sales = List.of(new Sale("north", 1000), new Sale("south", 250), new Sale("north", 500), new Sale("east", 75));
revenueByRegion(sales)  // {east=75, north=1500, south=250}
```
