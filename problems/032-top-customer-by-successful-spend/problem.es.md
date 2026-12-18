# Cliente con mayor gasto exitoso

Una pasarela de pagos registra transacciones cuyo estado es `SUCCESS` o `FAILED`. El registro que describe una ya viene en la plantilla:

```java
record Transaction(int id, String customer, int amount, String status) { }
```

**Especificaciones:**

- Devuelve el cliente cuya **suma de montos exitosos** es la más alta. Las transacciones `FAILED` no cuentan.
- En un empate, devuelve el ID de cliente que va primero en orden alfabético (el orden usual de `String`: `"N10"` va antes que `"N9"`).
- Si no hay ninguna transacción exitosa (la lista está vacía, o todas fallaron), devuelve `null`.
- La lista tiene de 0 a 100 000 transacciones, y el total de un cliente cabe en un `int`.

Implementa `static String topCustomer(List<Transaction> txs)` en la clase `Solution` (el registro `Transaction` ya viene en la plantilla).

**Ejemplo:**

```java
List<Transaction> txs = List.of(
        new Transaction(1, "N20", 250, "SUCCESS"), new Transaction(2, "N31", 400, "SUCCESS"),
        new Transaction(3, "N20", 175, "SUCCESS"), new Transaction(4, "N45", 800, "FAILED"),
        new Transaction(5, "N45", 410, "SUCCESS"), new Transaction(6, "N31", 60, "SUCCESS"));
topCustomer(txs)   // "N31"  (N20 = 425, N31 = 460, N45 = 410: los 800 que fallaron no cuentan)
```
