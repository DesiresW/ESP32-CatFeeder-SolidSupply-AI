# IA para monitoreo de suministro sólido en comedero inteligente

<p align="center">
  <video src="visualizacion/render/video_contenedor_animado.mp4" controls width="100%">
    Tu navegador no soporta la reproducción directa del video.
  </video>
</p>

<p align="center">
  <a href="visualizacion/render/video_contenedor_animado.mp4">
    Ver animación del comportamiento del contenedor
  </a>
</p>

---

## Descripción del proyecto

Este repositorio documenta el desarrollo de un flujo de inteligencia artificial embebida para analizar el comportamiento de un contenedor de suministro sólido, pensado como parte de un sistema de comedero inteligente para gatos.

El proyecto trabaja con secuencias de medición del nivel del contenedor y busca interpretar, de manera compacta y ejecutable en un entorno embebido, el estado del suministro y una estimación aproximada del tiempo restante antes de requerir recarga.

El enfoque no consiste en que la IA controle directamente motores, bombas o decisiones críticas. La IA se plantea como una capa de análisis: interpreta datos históricos, clasifica el estado del contenedor y entrega una estimación útil para generar alertas o apoyar la lógica convencional del firmware.

---

## Idea general

El sistema parte de una ventana de datos de **48 muestras**, equivalente a un día de mediciones si se toma una lectura cada 30 minutos.

Cada muestra representa el nivel del contenedor en una escala de 8 bits:

```text
0   = lleno o casi lleno
255 = vacío o casi vacío
```

A partir de esa ventana temporal, el modelo estima dos salidas:

```text
1. Estado del contenedor
2. Tiempo aproximado restante en horas
```

Los estados usados en el dataset son:

```text
00 = lleno o casi lleno
01 = capacidad media
10 = alerta para recarga
11 = vacío o casi vacío
```

---

## Flujo del proyecto

El repositorio está organizado como un pipeline completo:

```text
Simulación de datos
        ↓
Generación de dataset sintético
        ↓
Entrenamiento del modelo
        ↓
Validación del modelo
        ↓
Conversión a TensorFlow Lite
        ↓
Cuantización INT8
        ↓
Exportación a C/C++
        ↓
Integración futura en firmware ESP32
        ↓
Visualización animada del comportamiento
```

Este flujo permite pasar de una idea de comportamiento físico del contenedor a un modelo liviano que puede integrarse en un microcontrolador.

---

## Estructura del repositorio

```text
C:.
├───data
│       resultado_iteraciones_50000.txt
│
├───firmware_export
│       modelo_contenedor_48_int8.cc
│       modelo_contenedor_48_int8.h
│
├───models
│       modelo_contenedor_48.keras
│       modelo_contenedor_48_float.tflite
│       modelo_contenedor_48_int8.tflite
│
├───notebooks
│   │   01_generacion_muestras.ipynb
│   │   02_entrenamiento_modelo_contenedor_esp32.ipynb
│   │   03_analisis_y_validacion_modelo.ipynb
│   │
│   └───auxiliares
│           ejemplo_estimacion_maxima.ipynb
│
└───visualizacion
    │   04_visualizacion_animacion_manim.ipynb
    │
    └───render
            video_contenedor_animado.mp4
```

---

## Componentes principales

### `01_generacion_muestras.ipynb`

Notebook encargado de generar muestras sintéticas del comportamiento del contenedor.

Simula:

- consumo progresivo del contenido;
- eventos de vaciamiento;
- eventos de llenado;
- ruido en las mediciones;
- estimación del tiempo restante;
- clasificación del estado del contenedor.

El resultado principal de esta etapa es un archivo de datos con miles de secuencias simuladas.

---

### `resultado_iteraciones_50000.txt`

Dataset principal del proyecto.

Contiene **50.000 muestras**, cada una con:

```text
estado, estimación en horas, arreglo de 48 mediciones
```

Ejemplo conceptual:

```text
[estado, tiempo_estimado, [muestra_1, muestra_2, ..., muestra_48]]
```

Este archivo es la base para entrenar y validar el modelo de inteligencia artificial.

---

### `02_entrenamiento_modelo_contenedor_esp32.ipynb`

Notebook encargado de entrenar la red neuronal.

El modelo recibe como entrada:

```text
48 valores normalizados
```

Y produce dos salidas:

```text
- clasificación del estado del contenedor
- estimación del tiempo restante
```

La arquitectura usada es intencionalmente pequeña, porque el objetivo es que pueda convertirse y ejecutarse en un entorno embebido.

Modelo general:

```text
Entrada: 48 valores
Capa densa: 32 neuronas
Capa densa: 16 neuronas
Salida 1: clasificación de estado
Salida 2: estimación de tiempo
```

---

### `03_analisis_y_validacion_modelo.ipynb`

Notebook de análisis, inspección y validación.

Su función es revisar el dataset, verificar la distribución de clases, probar el modelo entrenado y analizar la conversión a formatos compatibles con despliegue embebido.

Este notebook no reemplaza al entrenamiento. Funciona como una etapa de revisión técnica para comprobar que los datos, las clases y los modelos generados se comporten de forma consistente.

---

### `modelo_contenedor_48.keras`

Modelo entrenado en formato Keras.

Sirve como versión base del modelo para:

- recargarlo en Python;
- evaluar predicciones;
- hacer nuevos experimentos;
- convertirlo nuevamente a TensorFlow Lite si es necesario.

---

### `modelo_contenedor_48_float.tflite`

Versión TensorFlow Lite en punto flotante.

Es útil para validar que la conversión desde Keras a TFLite conserve el comportamiento esperado antes de pasar a cuantización INT8.

---

### `modelo_contenedor_48_int8.tflite`

Versión cuantizada del modelo.

Esta versión es más liviana y está pensada para sistemas embebidos, reduciendo tamaño y costo computacional.

---

### `modelo_contenedor_48_int8.cc` y `modelo_contenedor_48_int8.h`

Archivos exportados para incluir el modelo dentro de un proyecto en C/C++.

Estos archivos permiten integrar el modelo cuantizado en firmware, por ejemplo en un flujo con TensorFlow Lite Micro para ESP32.

---

### `04_visualizacion_animacion_manim.ipynb`

Notebook de visualización.

Genera una animación pedagógica del comportamiento del contenedor, mostrando:

- curva de mediciones;
- eventos de cambio;
- franjas de estado;
- interpretación visual de los datos;
- relación entre señal, eventos y estimaciones.

Esta parte es importante porque ayuda a comunicar el proyecto de manera visual, no solo desde el código o el modelo entrenado.

---

## Modelo de datos

Cada muestra del dataset representa una ventana temporal de 24 horas:

```text
48 mediciones × 30 minutos = 24 horas
```

La entrada del modelo es un vector de 48 posiciones:

```text
[x1, x2, x3, ..., x48]
```

Cada valor se normaliza antes del entrenamiento:

```text
valor_normalizado = valor_sensor / 255
```

Esto convierte la lectura original de 8 bits a un rango aproximado entre 0 y 1.

---

## Salidas del modelo

El modelo entrega dos resultados:

### 1. Estado del contenedor

Clasificación en cuatro clases:

```text
0 → 00 → lleno o casi lleno
1 → 01 → capacidad media
2 → 10 → alerta para recarga
3 → 11 → vacío o casi vacío
```

### 2. Tiempo estimado restante

Estimación aproximada en horas antes de que el contenedor llegue a una condición crítica de vaciado.

Esta salida debe entenderse como una ayuda de monitoreo, no como una decisión absoluta de control.

---

## Enfoque embebido

El proyecto está orientado a una implementación futura en ESP32.

Por eso se priorizan:

- entradas compactas;
- modelo pequeño;
- cuantización INT8;
- exportación a C/C++;
- separación entre análisis inteligente y control convencional.

La IA no debe reemplazar la lógica de seguridad del firmware. Su función es aportar una lectura adicional del comportamiento del sistema.

---

## Rol dentro del comedero inteligente

Dentro del comedero, este modelo puede apoyar tareas como:

- detectar si el nivel del contenedor se encuentra en estado normal;
- estimar cuánto tiempo queda antes de recargar;
- identificar patrones de consumo atípicos;
- alimentar alertas para el usuario;
- complementar reglas convencionales del firmware.

La lógica de apertura, suministro, bloqueo, activación de actuadores o seguridad debe permanecer bajo control convencional del sistema embebido.

---

## Requisitos sugeridos

Para trabajar con los notebooks se recomienda tener instalado:

```text
Python 3.10 o superior
Jupyter Notebook o Visual Studio Code
TensorFlow
NumPy
Matplotlib
scikit-learn
Manim
```

Dependiendo del entorno, algunos notebooks pueden requerir instalación adicional de paquetes.

---

## Uso recomendado

### 1. Revisar la generación de datos

Abrir:

```text
notebooks/01_generacion_muestras.ipynb
```

Este notebook permite entender cómo se construyen las secuencias del contenedor y cómo se asignan estados y estimaciones.

---

### 2. Entrenar o reentrenar el modelo

Abrir:

```text
notebooks/02_entrenamiento_modelo_contenedor_esp32.ipynb
```

Desde allí se puede entrenar el modelo, evaluar resultados y generar las versiones `.keras`, `.tflite` e INT8.

---

### 3. Validar el comportamiento

Abrir:

```text
notebooks/03_analisis_y_validacion_modelo.ipynb
```

Este notebook permite inspeccionar el dataset, validar clases y probar el modelo convertido.

---

### 4. Revisar la visualización

Abrir:

```text
visualizacion/04_visualizacion_animacion_manim.ipynb
```

Desde allí se genera la animación que acompaña la explicación del comportamiento del sistema.

---

## Notas importantes

Este proyecto usa datos sintéticos. Eso permite construir una primera versión funcional del modelo, pero no reemplaza la validación con datos reales.

Para una versión más robusta, el siguiente paso sería capturar mediciones físicas del contenedor real, comparar el comportamiento del sensor con el dataset generado y ajustar la simulación según la respuesta del hardware.

También se recomienda mantener separación entre:

```text
IA = interpretación y alertas
Firmware convencional = control, seguridad y actuadores
```

Esta separación evita que el modelo tome decisiones críticas sin validación suficiente.

---

## Posibles mejoras futuras

- Capturar datos reales desde el comedero físico.
- Comparar datos reales contra las muestras sintéticas.
- Ajustar reglas de generación del dataset.
- Probar el modelo INT8 directamente en ESP32.
- Integrar inferencia con TensorFlow Lite Micro.
- Generar alertas según comportamiento del contenedor.
- Relacionar el análisis del suministro sólido con el comportamiento de alimentación de la mascota.
- Documentar consumo de memoria y tiempo de inferencia en microcontrolador.

---


## Estado del proyecto

Proyecto en fase de prototipado y validación.

El objetivo actual es construir una base funcional y comprensible para integrar inteligencia artificial liviana en un sistema embebido de monitoreo de suministro sólido.

---

## Autor

Proyecto desarrollado por **Jose Miguel Sánchez Vargas** como parte de un proceso de prototipado en sistemas embebidos, ESP32, monitoreo sensórico e inteligencia artificial aplicada.
