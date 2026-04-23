# Security Decisions :: travelguia

Registro cronológico de decisiones de seguridad del proyecto. Cada entrada es inmutable: si una decisión queda obsoleta, se añade una nueva que la reemplaza, pero la antigua **no se borra**.

Formato de cada entrada:

- **Fecha** (ISO 8601).
- **Decisión** (una frase).
- **Contexto** (qué problema estábamos resolviendo).
- **Alternativas consideradas** (al menos una).
- **Consecuencias** (qué implica para el futuro).
- **Estado** (`activa`, `reemplazada por SEC-NNN`, `revertida`).

---

## SEC-001  Auth inicial con email + password hasheado (argon2id)

- **Fecha:** 2026-04-23
- **Decisión:** la auth del MVP usa email + password con hash argon2id (memoria 64MB, iteraciones 3, paralelismo 4).
- **Contexto:** necesitamos auth funcional para el MVP sin depender de proveedor externo. El diseño debe permitir añadir OAuth2/SSO después sin romper usuarios existentes.
- **Alternativas consideradas:**
  - OAuth2 desde el primer día (Google / Apple): descartada por coste de cuentas de desarrollador y complejidad para el MVP.
  - bcrypt: descartada, argon2id es el estándar actual recomendado por OWASP.
  - passwordless con magic link: descartada por complejidad operativa (SMTP fiable, delivery).
- **Consecuencias:**
  - El campo `users.password_hash` es nullable desde el principio, para acomodar usuarios OAuth2 futuros.
  - Rate limiting obligatorio en el endpoint de login desde el día 1.
- **Estado:** activa.

---

<!-- Nuevas entradas se añaden arriba, las más recientes primero. -->
<!-- IDs correlativos: SEC-002, SEC-003, etc. -->
