# SpecKit Configuration

Esta carpeta contiene la configuración y especificaciones del proyecto usando SpecKit (Specify CLI).

## Estructura

- `project.yml`: Configuración del proyecto y referencias a especificaciones
- `specs/`: Especificaciones del producto y arquitectura
  - `constitution.md`: Principios y visión del proyecto
  - `specification.md`: Requerimientos funcionales del producto
  - `architecture.md`: Diseño del sistema (a completar)
- `tasks/`: Tareas generadas por SpecKit (backlog técnico)
- `docs/`: Documentación adicional (decisiones de arquitectura, etc.)
- `cache/`: Cache de SpecKit (ignorado por Git)

## Integración con Claude

Desde Claude Code, puedes usar los comandos de SpecKit:

```
/speckit.constitution   # Refinar los principios del proyecto
/speckit.specify        # Profundizar en especificaciones funcionales
/speckit.plan           # Diseñar la arquitectura y elegir stack
/speckit.tasks          # Generar backlog técnico
/speckit.implement      # Ejecutar tareas de forma controlada
```

## Flujo de Trabajo

1. **Constitution**: Define principios, valores y métricas de éxito
2. **Specify**: Profundiza en requisitos funcionales y no-funcionales
3. **Plan**: Propone opciones de arquitectura y stack
4. **Tasks**: Genera un backlog técnico basado en el plan
5. **Implement**: Ejecuta tareas de manera controlada y verificable
