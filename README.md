# una-o-varias-maquinas

[![Pruebas](https://github.com/casadodiazguillermo-art/Una-o-varias-maquinas/actions/workflows/tests.yml/badge.svg)](https://github.com/casadodiazguillermo-art/Una-o-varias-maquinas/actions/workflows/tests.yml)

Calculadora y experimento en Python para el **Problema 3: ¿Una máquina o varias?** del modelo de examen de *Herramientas de Almacenamiento Big Data* (2026-27).

- **`tiempos.py`** hace las cuentas: cuánto se tarda en leer unos datos con 1 o con varias máquinas, si cabe en la ventana de la noche, cuántas máquinas hacen falta como mínimo y una gráfica en SVG.
- **`medir.py`** lo comprueba de verdad: reparte un trabajo entre varios procesos del ordenador y mide cuánto mejora.

![Horas según el número de máquinas](grafica.svg)

## Enunciado

Una empresa guarda **12 TB**. Cada noche hay que leerlos enteros, y solo hay una ventana de **8 horas**. Una máquina lee a **200 MB/s**.

- **a)** ¿Cuántas horas tarda una sola máquina? ¿Le da tiempo?
- **b)** ¿Cuántos TB, como máximo, puede leer una máquina en una noche?
- **c)** La empresa reparte los datos entre 4 máquinas iguales. ¿Cuántas horas tarda si todo el trabajo se puede repartir? ¿Y si un 10 % del trabajo no se puede repartir y lo hace una sola máquina?
- **d)** Nombra un precio que se paga por repartir los datos entre varias máquinas.

## Un poco de teoría

```text
tiempo con n máquinas = T1 x f  +  T1 x (1 - f) / n
```

- **T1:** lo que tarda una sola máquina, es decir, `MB / (MB/s) / 3.600` horas.
- **f:** la parte del trabajo que **no se puede repartir** y la hace una sola máquina.
- **Aceleración:** `1 / (f + (1 - f) / n)`. Es la **ley de Amdahl**: por muchas máquinas que pongas, nunca bajas del tiempo de la parte fija.

**El precio de repartir:** hace falta más disco para las copias, más coordinación entre máquinas (red, sincronización) y más gente para cuidarlas, porque hay más averías que atender.

## Cómo usarlo

Necesitas Python 3.10 o superior. No hay que instalar nada más.

```bash
python tiempos.py
python tiempos.py --tb 30 --ventana 6 --fija 0.2
python tiempos.py --grafica grafica.svg
python medir.py
python medir.py --procesos 1 2 4 8 --fija 0.25
```

- `tiempos.py`: las cuentas con los datos del examen.
- `tiempos.py --tb ... --ventana ... --fija ...`: las cuentas con tus propios números.
- `tiempos.py --grafica grafica.svg`: además dibuja la gráfica.
- `medir.py`: experimento real con 1, 2 y 4 procesos (o los que elijas con `--procesos`).

### Las cuentas del examen

```text
12 TB, ventana de 8 h, 200 MB/s por máquina

a) Una sola máquina:
   12 TB = 12.000.000 MB
   12.000.000 / 200 = 60.000 s
   60.000 / 3.600 = 16,7 h -> NO cabe en la ventana

b) Lo máximo que lee una máquina en la ventana:
   8 h x 3.600 = 28.800 s
   200 x 28.800 = 5.760.000 MB = 5,76 TB

c) Con 4 máquinas:
   Todo repartible: 16,7 / 4 = 4,2 h -> cabe en la ventana
   Con un 10 % que no se reparte:
     parte fija: 16,7 x 0,10 = 1,67 h
     parte repartida: 15 / 4 = 3,75 h
     total: 1,67 + 3,75 = 5,4 h -> cabe en la ventana
   Va 3,1 veces más rápido, no 4: la parte fija frena la mejora (ley de Amdahl).

Máquinas mínimas para caber en 8 h con un 10 % fijo: 3
```

### El experimento real

Ejemplo en un ordenador de 8 núcleos (en el tuyo los segundos serán otros):

```text
Procesos   Segundos  Mejora medida   Mejora teórica (Amdahl)
       1       2.52          1.00x                     1.00x
       2       1.49          1.69x                     1.82x
       4       1.15          2.20x                     3.08x
```

La mejora medida queda por debajo de la teórica porque arrancar procesos y repartirles el trabajo también cuesta. Es justo el "precio de repartir" que pide el apartado d) del enunciado: más coordinación entre máquinas.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

GitHub Actions las ejecuta automáticamente cada vez que se sube un cambio, con Python 3.10 y 3.13. La insignia de arriba muestra el resultado de la última ejecución.

## Estructura

- `tiempos.py`: cuentas, informe y gráfica SVG.
- `medir.py`: experimento real con varios procesos.
- `grafica.svg`: gráfica generada con los datos del examen.
- `tests/test_tiempos.py`: pruebas con los números del examen.
- `.github/workflows/tests.yml`: ejecución automática de las pruebas en GitHub.
- `requirements.txt`: vacío, porque solo usa la librería estándar.
- `LICENSE`: licencia MIT.
- `README.md`: este documento.

Equivalencias usadas (las del examen): 1 TB = 1.000.000 MB y 1 hora = 3.600 segundos.

## Licencia

Este proyecto se distribuye bajo la licencia MIT. Consulta el fichero [LICENSE](LICENSE).

## Autor

**Guillermo Casado Díaz**, estudiante de Herramientas de Almacenamiento Big Data (2026-27)

[LinkedIn](https://www.linkedin.com/in/guillermocasadodiaz)
