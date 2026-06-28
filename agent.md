# Revit2Etabs - Contexto del Proyecto y Guía para IAs

Este archivo contiene la información necesaria para que cualquier IA (agente de desarrollo) comprenda la arquitectura, el flujo de datos, los componentes clave, los parámetros y las reglas de diseño del proyecto **Revit2Etabs**.

---

## 🏗️ 1. Resumen del Proyecto

**Revit2Etabs** es un pipeline de automatización para ingeniería estructural escrito en Python. Su objetivo es tender un puente entre el modelado BIM en **Autodesk Revit** y el análisis estructural en **CSI ETABS**.

### Flujo General:
1. **Revit** exporta un archivo JSON con los datos geométricos crudos de niveles, materiales, secciones, vigas, columnas, muros (con perforaciones) y losas.
2. **Revit2Etabs** lee el JSON, aplica filtros de carga, limpia la geometría, alinea los elementos, optimiza topológicamente el modelo mediante un gestor de nodos centralizado, detecta ángulos principales (grillas) mediante clustering y discretiza muros y losas complejas en mallas analíticas (shells y beams).
3. **ETABS COM API** recibe mediante `comtypes` los elementos resultantes y los dibuja de forma automatizada en ETABS respetando un orden secuencial estricto.

---

## 📂 2. Estructura de Directorios

- `data/`: Almacena archivos JSON de entrada provenientes de Revit, así como salidas temporales (`_out.json`).
- `src/domain/`: Modelo de dominio basado en DDD (Domain-Driven Design).
  - [model.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/domain/model.py): Agregado principal. Coordina elementos y managers.
  - [geometry.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/domain/geometry.py): Contiene `Node` y `NodeManager` (administración topológica y tolerancias) y `ElementManager` (generación de IDs secuenciales como M-1, F-1).
  - [Story.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/domain/Story.py): Entidades `Story` y `StoryManager`.
  - [grid_system.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/domain/grid_system.py) y [grid.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/domain/grid.py): Definición y almacenamiento de grillas estructurales.
  - [material.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/domain/material.py) y [sections.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/domain/sections.py): Secciones transversales y propiedades de materiales.
  - `elements/`: Subcarpeta con las clases `FrameElement` (vigas/columnas), `WallElement` (muros) y `SlabElement` (losas) heredadas de `StructuralElement` ([base.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/domain/elements/base.py)).
- `src/services/`: Lógica algorítmica y de integración.
  - [revit_loader.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/services/revit_loader.py): Deserializa el JSON, convierte unidades a metros y pobla el `Model`.
  - [BaseShellProcessor.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/services/BaseShellProcessor.py): Algoritmo basado en **Shapely** para subdividir polígonos complejos con agujeros (aberturas) en mallas analíticas coplanares de ETABS.
  - [wall_processor.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/services/wall_processor.py) y [slab_processor.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/services/slab_processor.py): Procesadores geométricos para muros y losas respectivamente.
  - [geometry_optimizer.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/services/geometry_optimizer.py): Depuración y corrección física. Alineación, eliminación de micro-elementos, unificación de nodos duplicados y conversiones de tipo (ej: vigas cortas a muros o dinteles a vigas).
  - [grid_factory.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/services/grid_factory.py): Detección de ángulos de grilla predominantes mediante DBSCAN y snapping automático de nodos.
  - [etabs_writer.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/services/etabs_writer.py): Exporta los elementos analíticos de dominio a la API COM de ETABS.
- `src/utils/`: Visualizadores 3D ([visualizer.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/utils/visualizer.py) con Matplotlib y [visualizer_Pyvista.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/utils/visualizer_Pyvista.py) con PyVista) y configuración del logger.
- [app.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/app.py): Interfaz web interactiva construida en **Streamlit** para visualización y ajuste en tiempo real de tolerancias.

---

## ⚙️ 3. Parámetros Críticos de Configuración

En [src/main.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/src/main.py) y en el panel lateral de [app.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/app.py), se definen tolerancias e interruptores fundamentales:

*   `LMIN` (ej. `0.2`): Longitud mínima en metros. Cualquier elemento de longitud menor es eliminado para evitar singularidades matemáticas en ETABS.
*   `DZ` (ej. `1.0`): Compensación de nivel para la base del modelo.
*   `DZ_LEVEL` (ej. `0.35`): Tolerancia en Z para ajustar nodos al nivel de entrepiso correspondiente (corrige errores decimales de Revit).
*   `MAX_DISTANCE` (ej. `0.30`): Tolerancia de distancia de snapping de nodos a líneas de grilla y nodos coincidentes.
*   `EPS_ANGLE` y `EPS_DIST`: Tolerancias de clustering para agrupar orientaciones y definir las líneas de grilla maestras.
*   `CANONICAL_ANGLES` (ej. `[0, 90]`): Ángulos ortogonales objetivo a los que se fuerza la alineación estructural.

---

## 🔄 4. Flujo Algorítmico Detallado

Cualquier cambio en la lógica de procesamiento debe encajar en el siguiente orden secuencial:

```mermaid
graph TD
    A[RevitLoader: Cargar JSON] --> B[NodeManager: Propagar Ángulos Verticales]
    B --> C[GeometryOptimizer: Limpieza inicial de micro-elementos LMIN]
    C --> D[GeometryOptimizer: Transformación Global dx, dy, dz]
    D --> E[GridFactory: Detectar Ángulos Maestros DBSCAN & Generar Grillas]
    E --> F[GridFactory: Snap de Nodos a Grillas]
    F --> G[GeometryOptimizer: Snap Z a Niveles & Fusión de Nodos Duplicados]
    G --> H[GridManager: Cleanup de Grillas Sobrantes y Renombrado]
    H --> I[GeometryOptimizer: Alineación y División de Muros Colineales]
    I --> J[GeometryOptimizer: Propagar cortes físicos por intersección split_by_intersection]
    J --> K[GeometryOptimizer: Convertir vigas cortas a muros & muros bajos a vigas]
    K --> L[GeometryOptimizer: Subdividir muros por líneas horizontales]
    L --> M[EtabsWriter / LocalEtabsWriter: Modelar en ETABS vía COM]
```

---

## 🔌 5. Integración con el Agente Local (`ConectorMT`)

El proyecto no opera únicamente como un script aislado. Forma parte de un sistema cliente-servidor para integraciones web y de plugins:

- **Conexión con Revit**: Un plugin de pyRevit (`Revit_conector.py/script.py`) se comunica directamente con el servidor del agente local.
- **FastAPI Agent Server**: [ConectorMT/agent_server.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/ConectorMT/agent_server.py) expone un servidor REST local en Windows.
  - `POST /api/saveRevit`: Recibe y guarda el JSON del modelo estructural directo desde Revit.
  - `GET /api/getRevit`: Entrega el JSON para que el frontend lo procese.
  - `POST /api/modelar`: Recibe la geometría final optimizada y utiliza [ConectorMT/local_etabs_writer.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/ConectorMT/local_etabs_writer.py) para inyectar los elementos directamente en una ventana activa de ETABS.
- **MTWeb**: Frontend web interactivo en React que se conecta con este servidor local.

---

## 🧠 6. Reglas de Programación y Guías para el Agente (IA)

Cuando modifiques el código, cumple estrictamente las siguientes directrices:

### 1. Consistencia de Unidades
*   **Métricas Estrictas**: Todas las dimensiones físicas internas deben almacenarse en **metros**. Las conversiones se realizan únicamente en la capa de carga (`RevitLoader`) y en la salida final de ETABS (`EtabsWriter`).

### 2. Integridad Topológica (NodeManager)
*   **No instanciar Nodes directamente**: Nunca crees un nodo suelto `Node(...)` y lo asocies a un elemento. Usa siempre `model.node_manager.get_or_create_node(x, y, z)`. Esto garantiza la fusión automática de coordenadas duplicadas dentro de la tolerancia.
*   **Reindexación tras edición física**: Si se alteran las coordenadas `x`, `y` o `z` de algún nodo existente en el optimizador, es MANDATORIO llamar a `model.node_manager.reindex(tolerance)` para reconstruir el diccionario de correspondencia espacial `(x, y, z) -> Node`.

### 3. Geometría Plana y Shells (Shapely)
*   El procesamiento de muros y losas utiliza la librería `shapely`. Asegúrate de que las proyecciones 2D y transformaciones de sistemas de coordenadas locales a globales mantengan los elementos perfectamente planos y coplanares. ETABS fallará si se intenta insertar un shell cuyos nodos no son coplanares (para muros, se requiere verticalidad; para losas, planicidad horizontal).

### 4. Interacción con la API de ETABS
*   La API COM de ETABS es sensible al orden. Debes asegurar siempre el flujo:
    1.  Materiales (`ConcreteMaterial`, `SteelMaterial`)
    2.  Secciones de Línea/Área (`FrameSection`, `ShellSection`)
    3.  Pisos (`StoryManager.to_etabs_commands()`)
    4.  Sistemas de Grillas (`GridManager.gridSystems_to_etabs()`)
    5.  Elementos de Barra e Intersecciones de Área (`AreaObj.AddByCoord` / `FrameObj.AddByCoord`)
*   Se utiliza `comtypes.client`. En Windows, requiere que ETABS esté instalado. La conexión se realiza a la ventana activa mediante `GetActiveObject("CSI.ETABS.API.ETABSObject")` o creando una nueva con `CreateObject("ETABSv1.Helper")`.

### 5. Compatibilidad Streamlit
*   Cualquier cambio de estado o variable en el modelo debe ser serializable o compatible con el ciclo de vida de Streamlit en [app.py](file:///c:/Users/mdsalina/Proyectos/Otros/Programas/Python/Mtransformer/Revit2Etabs/app.py). Evita variables globales persistentes no manejadas por `st.session_state`.
