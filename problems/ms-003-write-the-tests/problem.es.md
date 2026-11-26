# Escribe las pruebas unitarias de PricingService

El código de precios de una tienda hoy es correcto, pero nadie se atreve a tocarlo porque **no tiene pruebas**. Tu trabajo es escribirlas. `PricingService.total(unitCents, quantity, coupon)` está descrito en su comentario (descuento por volumen, cupón, impuesto, redondeo, entradas inválidas).

**Cómo se califica:** tus pruebas deben **pasar** con el código correcto y deben **fallar** con siete versiones de `PricingService` rotas a propósito (límite equivocado, tasa equivocada, redondeo equivocado...). Cada versión rota que detectes da puntos. Unas pruebas que no verifican nada pasan el código correcto pero no detectan nada.

**Especificaciones:**

- Escribe tus verificaciones dentro de `PricingServiceTest.run()`. Usa `Check.eq(esperado, obtenido, "mensaje")` y `Check.raises(AlgunaExcepcion.class, () -> ..., "mensaje")`; una verificación que falla lanza un `AssertionError`.
- Calcula a mano los valores esperados a partir del comentario de `total(...)`. Piensa en **límites** (justo debajo y exactamente en cada umbral), **valores exactos**, **entradas inválidas** y **redondeo**.
- No puedes editar `PricingService.java`.

**Ejemplo:**

```java
Check.eq(116L, service.total(100, 1, null), "una unidad: 16 % de impuesto");
```
