# Security Guidelines :: travelguia

Este documento fija los principios de Security by Design que se aplican al proyecto `travelguia` (app mobile-first de experiencias de naturaleza). Es una guía **operativa**: cada principio incluye qué significa aquí y qué regla concreta seguir.

Todos los agentes (Claude Code, Codex) deben leer este archivo antes de proponer cambios que afecten a auth, datos de usuario, geolocalización, o integración con servicios externos.

---

## 1. Minimize Attack Surface Area

**Qué significa aquí:** exponemos solo los endpoints y datos que el frontend realmente necesita. No publicamos APIs internas "por si acaso".

**Regla:** ningún endpoint nuevo entra a la API pública sin:
- un caso de uso documentado desde el frontend,
- auth configurada desde el primer commit (nunca se añade "después").

## 2. Establish Secure Defaults

**Qué significa aquí:** un usuario recién registrado tiene la configuración de privacidad **más restrictiva** posible. Las funciones que exponen datos (perfil público, localización visible, valoraciones con nombre) son opt-in explícito.

**Regla:** todo campo de privacidad nuevo se modela con `false` como valor por defecto en la base de datos. Nunca al revés.

## 3. Principle of Least Privilege

**Qué significa aquí:**
- El backend accede a la DB con un usuario que solo tiene permisos sobre las tablas que necesita.
- El servicio de recomendaciones (futuro) no accede a tablas de auth.
- Los tokens JWT del usuario final no tienen permisos de administración aunque el usuario sea admin en otra dimensión.

**Regla:** cada servicio tiene su propio usuario de DB y su propio scope de API. Si un servicio necesita más permisos, se discute y se registra en `security_decisions.md`.

## 4. Defense in Depth

**Qué significa aquí:** la autenticación no es la única defensa. Validación de input, rate limiting, logging auditado, permisos de DB y WAF (cuando llegue) forman capas independientes.

**Regla:** quitar una capa requiere decisión explícita documentada. No se quita una capa "porque ya tenemos otra".

## 5. Fail Securely

**Qué significa aquí:** si el servicio de auth está caído, el endpoint devuelve 503, no "adelante". Si el parser de geolocalización falla con datos raros, la experiencia no se publica; no se publica con lat/long a `null`.

**Regla:** cualquier `try/except` o equivalente en código de seguridad debe cerrar por defecto, nunca abrir. Está prohibido el patrón "si falla la validación, asumimos que es válido".

## 6. Don't Trust Services

**Qué significa aquí:** los datos del frontend se validan en el backend, siempre. Los datos de proveedores externos (mapas, LLMs, pasarelas de pago en el futuro) se validan también: respuestas con esquema inesperado se rechazan.

**Regla:** todo dato que cruce una frontera de red pasa por un validador de esquema (pydantic, zod, o equivalente según stack). Sin excepciones.

## 7. Separation of Duties

**Qué significa aquí:** el usuario que crea una experiencia no es el que la modera. El que modera no es el que borra cuentas. El sistema de recomendaciones (futuro) no puede modificar datos de usuarios.

**Regla:** los roles del sistema se diseñan desde el principio con esa separación. Nunca habrá un rol "superadmin" que pueda hacer todo en producción; las acciones críticas requieren dos personas distintas.

## 8. Avoid Security by Obscurity

**Qué significa aquí:** no ocultamos endpoints asumiendo que "nadie los va a encontrar". No confiamos en URLs largas, subdominios raros o rutas poco documentadas como defensa.

**Regla:** si un endpoint no puede ser público, requiere auth. No es aceptable "está en una URL que no se publica".

## 9. Keep Security Simple

**Qué significa aquí:** preferimos mecanismos estándar bien probados (OAuth2, JWT firmados, argon2 para passwords) a soluciones propias. Un sistema de auth complicado es un sistema de auth roto.

**Regla:** cualquier esquema criptográfico o de auth propio requiere decisión explícita y justificación técnica en `security_decisions.md`. Por defecto, usamos librerías y protocolos estándar.

## 10. Fix Security Issues Correctly

**Qué significa aquí:** si aparece un bug de seguridad, arreglamos la causa raíz, no el síntoma. Buscamos si el mismo patrón aparece en otros puntos del código. Escribimos un test que falle antes del fix y pase después.

**Regla:** cada fix de seguridad incluye:
- test de regresión que falla sin el fix,
- revisión del resto del código por patrones similares,
- entrada en `security_decisions.md` si el fix cambió alguna decisión previa.

---

## Datos sensibles en `travelguia`

Lista viva de qué consideramos dato sensible en este proyecto. Cuando añadimos una función nueva, revisamos si introduce alguno más:

- **Email y password hash** del usuario.
- **Localización en tiempo real** del usuario (si la comparte durante una ruta).
- **Localización de experiencias privadas** (rutas no públicas, secretos locales que la comunidad quiere preservar).
- **Claves de API** de proveedores externos (mapas, LLMs, pasarela de pago futura).
- **Mensajes privados** entre usuarios.
- **Historial de búsquedas y reservas** (sensible para perfilado).

## Referencias

- OWASP Security by Design Principles: https://owasp.org/www-project-developer-guide/
- NIST SP 800-160 (Systems Security Engineering).
- Saltzer & Schroeder, "The Protection of Information in Computer Systems" (1975).
