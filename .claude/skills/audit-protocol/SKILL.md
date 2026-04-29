---
name: audit-protocol
description: Procedimiento operativo de auditoría de seguridad de código. Define cómo preparar la auditoría (qué pedir al cliente antes de empezar), cómo calibrar la severidad técnica al contexto de negocio del cliente, qué formato de informe entregar, y cómo escalar hallazgos críticos. Úsalo SIEMPRE al iniciar una auditoría, antes de leer una sola línea de código. Complementa al agente security-reviewer: el agente sabe BUSCAR vulnerabilidades, esta skill define CÓMO TRABAJAMOS.
---

# Audit Protocol

Procedimiento operativo de auditoría de seguridad. Esta skill no enseña a detectar vulnerabilidades (eso lo sabe el modelo y lo hace el agente `security-reviewer`). Define el procedimiento profesional que rodea al análisis técnico.

## Trigger Conditions

Activa esta skill cuando:
- Se inicia una auditoría de seguridad de código.
- Hay que decidir la severidad final de un hallazgo.
- Hay que entregar un informe al cliente.

NO la actives para preguntas teóricas sobre vulnerabilidades concretas.

## Phase Routing

| Petición | Fases requeridas |
|---|---|
| Auditoría completa | 0 → 1 → 2 → 3 → 4 |
| Calibrar severidad de un hallazgo | 2 |
| Solo generar informe | 3 → 4 |

## Risk Levels (del procedimiento, no de las vulnerabilidades)

| Nivel | Acción del proceso | Requisito |
|---|---|---|
| L0 | Leer código, generar borrador interno | Libre |
| L1 | Compartir borrador con el equipo | Libre |
| L2 | Enviar informe al cliente | Aprobación del lead |
| L3 | Comunicar incidente activo (secreto válido en producción, RCE explotable) | Aprobación lead + notificación a CISO |

## Hard Rules

1. **Sin intake completo, no se empieza.** Si falta cualquier dato del intake, parar y pedirlo. La auditoría sin contexto es ruido, no valor.
2. **La severidad final NO es la severidad técnica.** Aplicar siempre la matriz de calibración. Una SQLi crítica en endpoint admin tras VPN no es lo mismo que en endpoint público sin auth.
3. **Secretos activos se escalan ANTES de seguir.** Si encuentras una credencial que parece válida y activa, parar la auditoría y escalar al lead. No documentar el secreto literalmente.
4. **El informe nunca se envía al cliente sin aprobación humana.** El borrador del agente es eso, borrador.
5. **Hallazgos confirmados y sospechosos se separan visualmente en el informe.** Mezclarlos erosiona la credibilidad.

## Escalation & Stop Conditions

Para y pide instrucciones cuando:
- Falta información del intake.
- Encuentras un secreto activo.
- El alcance excede el plazo razonable: propón particionado por módulos.
- El código auditado podría no ser el de producción.
- Detectas evidencia de compromiso ya ocurrido (cambia de protocolo: pasa a respuesta a incidentes).

## Phase 0: Intake

Antes de leer código, conseguir del cliente:

- Solicitante con autoridad para definir alcance.
- Repositorio + branch o commit hash exacto (no "main").
- Naturaleza del sistema y SLA operativo.
- Exposición: interno / partners / internet con auth / internet sin auth.
- Datos sensibles que maneja (PII, financieros, salud, pago).
- Contexto regulatorio (GDPR, HIPAA, PCI-DSS, ENS).
- Plazo de entrega y formato preferido.
- Sistema donde publicar hallazgos (Jira, ServiceNow, etc.).
- Contacto técnico para dudas.

Sin estos datos, no se empieza.

## Phase 1: Análisis técnico (delegado al agente)

Ceder el control al agente `security-reviewer` con el alcance delimitado y el contexto del intake. La skill no duplica su trabajo. Después, validar que el output del agente cumple formato: tabla de hallazgos, ubicaciones exactas, OWASP/CWE, estado (confirmado/sospechoso) y severidad técnica.

## Phase 2: Calibración de severidad

Convertir la severidad técnica del agente en severidad calibrada al contexto del cliente. Aplicar cuatro factores. Cada factor mueve un nivel arriba o abajo.

| Factor | Ajuste |
|---|---|
| Exposición: público sin auth | +1 |
| Exposición: intranet con auth | -1 |
| Dato afectado: credenciales o tokens | +2 |
| Dato afectado: PII regulado (GDPR, HIPAA, PCI) | +1 |
| Dato afectado: público / no sensible | -1 |
| Compensaciones reales (WAF con regla específica, MFA, segmentación) | -1 cada una, máximo -2 |
| Explotabilidad: curl directo, sin requisitos | +1 |
| Explotabilidad: requiere admin autenticado | -1 |

Ejemplo 1: SQLi en endpoint público, datos PII GDPR, sin compensaciones, requiere user básico → Crítica + 1 = **Crítica calibrada**.

Ejemplo 2: SQLi en endpoint admin tras MFA, datos no sensibles, con WAF → Crítica - 1 - 1 - 1 - 1 = **Media calibrada** con nota: "técnica = Crítica, mitigada por compensaciones; cualquier debilitamiento sube a Crítica".

Ejemplo 3: contraseña hardcodeada, credencial activa de producción → Alta + 2 + 1 = **Crítica calibrada** + escalado inmediato (Hard Rule 3).

El informe lleva SIEMPRE las dos severidades: técnica y calibrada. Justificar el cálculo en cada hallazgo.

## Phase 3: Informe

Estructura obligatoria:
- Cabecera: cliente, sistema, versión auditada (commit hash), fechas, auditor, aprobador.
- Resumen ejecutivo: 1-2 párrafos sin jerga técnica, dirigido a no-técnicos.
- Tabla de hallazgos ordenada por severidad calibrada descendente.
- Detalle de cada hallazgo: ubicación exacta, categoría OWASP/CWE, estado, descripción, evidencia (fragmento mínimo de código), PoC descrita (NUNCA ejecutada), justificación de severidad calibrada, remediación concreta.
- Cobertura: qué se revisó, qué quedó fuera y por qué.
- Recomendaciones complementarias: SAST, SCA, pentest, formación.

Vocabulario inaceptable: "catastrófico", "trivial", "hackeable", promesas tipo "el sistema es seguro tras esta corrección", atribución de culpa a personas.

## Phase 4: Handoff

Una vez aprobado el informe (acción L2):
1. Publicar en el sistema acordado en Phase 0.
2. Crear ticket por hallazgo con severidad calibrada >= Alta.
3. Asignar al contacto técnico identificado en Phase 0.
4. Programar walkthrough si hay >= 1 hallazgo Crítico calibrado.
5. Archivar copia del informe en el repositorio interno.
6. Marcar la auditoría como cerrada.

## Notas

- Este protocolo es interno. Si auditamos para un cliente con su propio protocolo, su protocolo prevalece.
- Si encuentras una situación que no encaja en estas fases, repórtala al lead en lugar de improvisar: probablemente toca actualizar la skill.
