---
id: SPEC-031
status: IMPLEMENTED
feature: certificados-cursos-fondo-personalizado
created: 2026-11-30
updated: 2026-11-30
author: spec-generator
version: "1.0"
related-specs: ["SPEC-003", "SPEC-010"]
---

# Spec: Certificados de cursos con fondo personalizado

> **Estado:** `IMPLEMENTED`
> **Ciclo de vida:** DRAFT → APPROVED → IN_PROGRESS → IMPLEMENTED → DEPRECATED

---

## 1. REQUERIMIENTOS

### Descripción
Los certificados descargados desde el módulo de cursos deben incluir el arte de fondo existente en `frontend/public/cursos/fondo.webp` y presentar los datos de la persona y del curso legibles y alineados. La composición debe adaptarse a nombres y títulos extensos sin salir de sus áreas ni solaparse.

### Requerimiento de Negocio
El usuario solicita que el PDF descargado al presionar el certificado deje de tener fondo blanco, use `frontend/public/cursos/fondo.webp` como fondo y complete el diseño con los datos de la persona. Solicita probar la descarga con datos de longitudes variadas hasta lograr una alineación correcta, incluyendo títulos y nombres largos.

### Historias de Usuario

#### HU-01: Descargar certificado con diseño de fondo

```
Como:        Participante o administrador de cursos
Quiero:      Descargar el certificado con el fondo institucional y mis datos
Para:        Obtener un certificado terminado, legible y presentable

Prioridad:   Alta
Estimación:  M
Dependencias: Ninguna
Capa:        Backend
```

#### Criterios de Aceptación — HU-01

**Happy Path**
```gherkin
CRITERIO-1.1: fondo y datos
  Dado que:  existe un certificado de curso descargable
  Cuando:    el usuario descarga el PDF
  Entonces:  el PDF muestra fondo.webp a página completa y los datos de persona,
             curso, fecha y código que actualmente incluye el certificado
```

**Error Path**
```gherkin
CRITERIO-1.2: fondo no disponible
  Dado que:  el recurso de fondo no se encuentra disponible en el entorno
  Cuando:    se genera el PDF
  Entonces:  la generación informa el error de forma controlada y no produce
             silenciosamente un certificado incompleto
```

**Edge Case**
```gherkin
CRITERIO-1.3: textos extensos
  Dado que:  el nombre de la persona o el título del curso es largo
  Cuando:    se genera y descarga el certificado
  Entonces:  el texto se ajusta dentro del área definida (reducción de tamaño
             y/o salto de línea según corresponda), sin recortes ni solapamientos
```

### Reglas de Negocio
1. El correo de certificado adjunta los mismos bytes recién generados para el PDF, con su nombre de archivo de certificado.
2. Se conservan los datos, el código y las condiciones de emisión del certificado actuales.
3. El fondo se escala para cubrir la página del PDF sin franjas blancas, manteniendo la orientación y proporción del arte.
4. Los campos de texto deben caber en áreas seguras de la plantilla para valores cortos y extensos.
5. El certificado se genera por el backend y debe incluir el recurso de fondo también en entornos desplegados; no depender de una ruta local exclusiva del frontend en producción.

---

## 2. DISEÑO

### Modelos de Datos
Sin cambios de modelo ni persistencia. Se reutilizan la inscripción, el curso y el certificado actuales.

### API Endpoints
Sin cambios de contrato. Se mantienen las rutas actuales de generación y descarga de certificados de cursos, tanto para administración como para miembros.

### Diseño Frontend
Sin cambios de interfaz requeridos. Los botones actuales de descarga continúan usando las rutas existentes.

### Arquitectura y Dependencias
- Paquetes nuevos requeridos: ninguno previsto; reutilizar el generador PDF y sus dependencias actuales.
- Servicio externo: ninguno.
- Punto de generación: adapter PDF de `backend/app/modules/courses/infrastructure/`.
- El arte fuente se encuentra en `frontend/public/cursos/fondo.webp`; su inclusión/copia al artefacto del backend debe resolverse de forma compatible con desarrollo y despliegue.

### Notas de Implementación
> Revisar el generador actual para preservar el tamaño/orientación y campos vigentes. Calcular ajuste de texto por ancho disponible (y altura si hay multilinea). Validar mediante PDFs de muestra con nombre y título largos y revisar visualmente el resultado renderizado, además de confirmar que la descarga HTTP produce el PDF esperado.

---

## 3. LISTA DE TAREAS

> Checklist accionable para todos los agentes. Marcar cada ítem (`[x]`) al completarlo.

### Backend

#### Implementación
- [x] Revisar el generador de certificados existente y definir dimensiones/áreas de texto según el arte de fondo.
- [x] Integrar `fondo.webp` como fondo completo del certificado en generación backend y asegurar disponibilidad en despliegues.
- [x] Adjuntar al correo los mismos bytes generados para el certificado, sin volver a leer una ruta o URL anterior.
- [x] Ajustar nombre, título y demás textos variables para que entren en sus áreas sin recorte ni solapamiento.

#### Tests Backend
- [x] Cubrir el PDF válido con fondo y los datos existentes.
- [x] Cubrir el envío del correo y confirmar que adjunta el PDF recién generado.
- [x] Cubrir nombres y títulos largos y verificar páginas y contenido PDF.
- [x] Renderizar ejemplos representativos y revisar visualmente alineación y legibilidad.

### Frontend

#### Implementación
- [x] Confirmar que descarga admin y descarga de miembro continúan invocando las rutas actuales; no se modificaron rutas ni clientes.

### QA
- [x] Generar y revisar visualmente certificado de muestra con fondo, alineación, textos largos y código.
- [x] Confirmar que el generador produce un PDF válido de una página con imagen de fondo.
