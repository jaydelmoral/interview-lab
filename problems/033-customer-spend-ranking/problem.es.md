# Ranking de gasto por cliente

Toma las transacciones de la pasarela de pagos (el mismo registro `Transaction`, que ya viene en la plantilla) y arma el ranking completo de clientes por gasto exitoso.

```java
record Transaction(int id, String customer, int amount, String status) { }
```

**Especificaciones:**

- Cada elemento del resultado tiene el formato `CLIENTE=TOTAL`, donde el total es la suma de los montos de las transacciones `SUCCESS` de ese cliente.
- Ordena por total de mayor a menor y, en un empate, por ID de cliente en orden alfabético (el orden usual de `String`).
- Un cliente cuyas transacciones fallaron todas no aparece. Sin transacciones, el resultado es una lista vacía.
- La lista tiene de 0 a 100 000 transacciones, y el total de un cliente cabe en un `int`.

Implementa `static List<String> spendRanking(List<Transaction> txs)` en la clase `Solution` (el registro `Transaction` ya viene en la plantilla).

**Ejemplo:**

```java
List<Transaction> txs = List.of(
        new Transaction(1, "N20", 250, "SUCCESS"), new Transaction(2, "N31", 400, "SUCCESS"),
        new Transaction(3, "N20", 175, "SUCCESS"), new Transaction(4, "N45", 800, "FAILED"),
        new Transaction(5, "N45", 410, "SUCCESS"), new Transaction(6, "N31", 60, "SUCCESS"));
spendRanking(txs)   // ["N31=460", "N20=425", "N45=410"]

spendRanking(List.of(new Transaction(1, "N8", 90, "SUCCESS"), new Transaction(2, "N5", 90, "SUCCESS"),
                     new Transaction(3, "N6", 300, "FAILED")))   // ["N5=90", "N8=90"]  (un empate se ordena por ID; N6 no aparece)
```
