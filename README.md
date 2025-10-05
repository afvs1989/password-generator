# pgcli – Generador seguro de contraseñas (Librería + CLI)

Arquitectura modular (no todo en un solo archivo):

```text
pgcli/
  ├─ __init__.py        # Metadatos del paquete
  ├─ config.py          # Constantes (símbolos, ambiguos, lista débil)
  ├─ utils.py           # Utilidades reutilizables (secure_shuffle, etc.)
  ├─ core.py            # Lógica pura: generación, entropía, evaluación
  └─ cli.py             # CLI: argparse + menú interactivo
scripts/
  └─ pg.py              # Punto de entrada ejecutable (python scripts/pg.py)
diagrams/
  ├─ flow_high_level.puml
  ├─ flow_generation.puml
  ├─ flow_strength_check.puml
  └─ flow_cli_loop.puml
```

## Requisitos
- Python 3.8+
- Solo usa librerías estándar (`secrets`, `argparse`, `string`, etc.).

## Formas de ejecución

### 1) Modo interactivo (menú)
```bash
python3 -m pgcli.cli -i
# o
python3 scripts/pg.py -i
```

### 2) Modo directo (no interactivo)
Generar 5 contraseñas de 18 caracteres, incluyendo símbolos, y mostrarlas por consola:
```bash
python3 -m pgcli.cli -l 18 --symbols -n 5
```

Guardarlas en un archivo:
```bash
python3 -m pgcli.cli -l 20 --symbols -n 10 -o passwords.txt
```

### 3) Evaluar contraseñas existentes
```bash
python3 -m pgcli.cli --assess "TuContraseña123!"
```

## Parámetros clave
- `-l/--length` Longitud (default: 16)
- `--no-lower` Excluir minúsculas
- `--no-upper` Excluir mayúsculas
- `--no-digits` Excluir dígitos
- `--symbols` Incluir símbolos (por defecto no)
- `--extra-symbols` Símbolos adicionales
- `--include-ambiguous` Permitir ambiguos (`O,0,o,I,l,1,|`, etc.)
- `-n/--count` Número de contraseñas a generar
- `-o/--output` Ruta de archivo para guardar resultados
- `-i/--interactive` Activa el menú por consola
- `--assess` Evalúa la fortaleza de una contraseña y termina

## Decisiones de diseño
- **Separación de responsabilidades**: `core.py` no realiza I/O; esto facilita test unitarios.
- **Seguridad**: generación basada en `secrets`; barajado con `SystemRandom` (en `utils.secure_shuffle`).
- **Garantías**: al menos un carácter de cada clase elegida; validación de longitud vs. clases.
- **Extensibilidad**: `config.py` centraliza símbolos y lista de contraseñas comunes.


## Diagrama de flujos (PlantUML)
Los `.puml` en `diagrams/` describen:
- Flujo general del CLI
- Algoritmo de generación
- Evaluación de fortaleza
- Bucle del menú

> La ventaja de usar PlantUML es que se puede versionar y renderizar con cualquier servicio/CLI de PlantUML o en varios IDE, pero adicional; agregue un subdirectorio diagrams/renders para poder mirar.
