# una-o-varias-maquinas

Calculadora y experimento en Python para el **Problema 3: Una maquina o varias?** del modelo de examen de *Herramientas de Almacenamiento Big Data* (2026-27).

- **`tiempos.py`** hace las cuentas: cuanto se tarda en leer unos datos con 1 o con varias maquinas, si cabe en la ventana de la noche, cuantas maquinas hacen falta como minimo y una grafica en SVG.
- **`medir.py`** lo comprueba de verdad: reparte un trabajo entre varios procesos del ordenador y mide cuanto mejora.

![Horas segun el numero de maquinas](grafica.svg)

## Un poco de teoria

```text
tiempo con n maquinas = T1 x f  +  T1 x (1 - f) / n
```

- **T1:** lo que tarda una sola maquina, es decir, `MB / (MB/s) / 3.600` horas.
- **f:** la parte del trabajo que **no se puede repartir** y la hace una sola maquina.
- **Aceleracion:** `1 / (f + (1 - f) / n)`. Es la **ley de Amdahl**: por muchas maquinas que pongas, nunca bajas del tiempo de la parte fija.

**El precio de repartir:** hace falta mas disco para las copias, mas coordinacion entre maquinas (red, sincronizacion) y mas gente para cuidarlas, porque hay mas averias que atender.

## Como usarlo

Necesitas Python 3.9 o superior. No hay que instalar nada mas.

```bash
python tiempos.py
python tiempos.py --tb 30 --ventana 6 --fija 0.2
python tiempos.py --grafica grafica.svg
python medir.py
python medir.py --procesos 1 2 4 8 --fija 0.25
```

- `tiempos.py`: las cuentas con los datos del examen.
- `tiempos.py --tb ... --ventana ... --fija ...`: las cuentas con tus propios numeros.
- `tiempos.py --grafica grafica.svg`: ademas dibuja la grafica.
- `medir.py`: experimento real con 1, 2 y 4 procesos (o los que elijas con `--procesos`).

### Las cuentas del examen

```text
12 TB, ventana de 8 h, 200 MB/s por maquina

a) Una sola maquina:
   12 TB = 12.000.000 MB
   12.000.000 / 200 = 60.000 s
   60.000 / 3.600 = 16,7 h -> NO cabe en la ventana

b) Lo maximo que lee una maquina en la ventana:
   8 h x 3.600 = 28.800 s
   200 x 28.800 = 5.760.000 MB = 5,76 TB

c) Con 4 maquinas:
   Todo repartible: 16,7 / 4 = 4,2 h -> cabe en la ventana
   Con un 10 % que no se reparte:
     parte fija: 16,7 x 0,10 = 1,67 h
     parte repartida: 15 / 4 = 3,75 h
     total: 1,67 + 3,75 = 5,4 h -> cabe en la ventana
   Va 3,1 veces mas rapido, no 4: la parte fija frena la mejora (ley de Amdahl).

Maquinas minimas para caber en 8 h con un 10 % fijo: 3
```

### El experimento real

Ejemplo en un portatil de 8 nucleos (en tu ordenador los segundos seran otros):

```text
Procesos   Segundos  Mejora medida   Mejora teorica (Amdahl)
       1       2.52          1.00x                     1.00x
       2       1.49          1.69x                     1.82x
       4       1.15          2.20x                     3.08x
```

La mejora medida queda por debajo de la teorica porque arrancar procesos y repartirles el trabajo tambien cuesta. Es justo el precio de repartir del apartado d.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

## Estructura

- `tiempos.py`: cuentas, informe y grafica SVG.
- `medir.py`: experimento real con varios procesos.
- `grafica.svg`: grafica generada con los datos del examen.
- `tests/test_tiempos.py`: pruebas con los numeros del examen.
- `requirements.txt`: vacio, porque solo usa la libreria estandar.
- `README.md`: este documento.

Equivalencias usadas (las del examen): 1 TB = 1.000.000 MB y 1 hora = 3.600 segundos.

## Autor

**Guillermo Casado Diaz**, estudiante de Herramientas de Almacenamiento Big Data (2026-27)

[LinkedIn](https://www.linkedin.com/in/guillermocasadodiaz)
