# Pokédorable

Aplicación web desarrollada con Python y Flask para consultar una selección de Pokémon, buscar y filtrar la Pokédex, ver fichas detalladas y realizar batallas por turnos contra un rival controlado por el servidor.

**Autora:** Cristina Fernández  
**Módulo:** Desarrollo Web en Entorno Servidor (DWES)  
**Curso:** 2026/27

## Funcionalidades

- Página de bienvenida con un formulario para introducir el nombre del entrenador.
- Validación del nombre: entre 3 y 15 caracteres.
- Listado de Pokémon con búsqueda por nombre y filtro por tipo.
- Ficha individual con imágenes, altura, peso, tipos, estadísticas y ataques.
- Selección de un Pokémon y de un rival distinto elegido aleatoriamente.
- Selección aleatoria de cuatro ataques para cada participante.
- Sistema de combate por turnos contra un rival controlado por el servidor.
- Cálculo de daño según la potencia, precisión, golpes críticos, efectividad de tipos y bonificación STAB.
- Movimientos de estado con efectos acumulables durante la batalla.
- Visualización de los efectos de los movimientos de estado.
- Visualización de los puntos de salud restantes de ambos Pokémon.
- Historial completo de la batalla.
- Control de ataques no válidos y de batallas finalizadas.
- Posibilidad de iniciar una nueva batalla contra otro rival o volver a la Pokédex.
- Sesión para conservar el entrenador, el Pokémon elegido y el estado de la batalla durante la navegación.
- Posibilidad de continuar una batalla activa desde la barra de navegación sin perder el progreso.
- Cierre de sesión mediante una petición POST.

## Tecnologías

- Python 3
- Flask
- Flask-Session
- Flask-WTF y WTForms
- Jinja2
- HTML5 y CSS3
- JSON

## Estructura del proyecto

```text
Pokedorable/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── forms/
│   │   └── entrenador_form.py
│   ├── models/
│   │   ├── pokemon.py
│   │   ├── movimiento.py
│   │   └── battle.py
│   ├── repositories/
│   │   └── pokemon_repository.py
│   ├── routes/
│   │   ├── decorators.py
│   │   ├── main_routes.py
│   │   └── battle_routes.py
│   ├── services/
│   │   └── pokemon_service.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── pokemons.html
│   │   ├── pokemon.html
│   │   └── batalla.html
│   └── static/
│       ├── css/
│       │   └── estilos.css
│       └── img/
│           ├── pokeball.png
│           ├── superball.png
│           ├── ultraball.png
│           └── masterball.png
├── data/
│   └── pokemons-cute.json
├── .gitignore
├── requirements.txt
├── test_battle.py
└── README.md
```

El entorno virtual (`venv/`) y los archivos temporales de sesión no se incluyen en la entrega.

## Arquitectura por capas

El proyecto separa las responsabilidades para que las rutas no tengan que leer directamente el JSON ni concentrar toda la lógica:

- **Presentación — `app/routes/` y `app/templates/`:** las rutas reciben las peticiones, llaman a los servicios, gestionan la sesión y seleccionan la plantilla que se devuelve. Las plantillas Jinja muestran los datos.
- **Negocio — `app/services/pokemon_service.py`:** busca Pokémon, aplica los filtros por nombre y tipo, selecciona rivales y ataques aleatorios, prepara las traducciones necesarias para las vistas y se encarga de crear las batallas.
- **Persistencia — `app/repositories/pokemon_repository.py`:** lee el fichero JSON y construye los objetos `Pokemon`. El acceso al fichero queda aislado en el repositorio.
- **Dominio — `app/models/`:** contiene los modelos que representan los Pokémon, sus movimientos y las batallas. `Pokemon` incluye métodos para calcular su clasificación de peso, el total de estadísticas y los puntos de salud máximos. `Move` representa cada movimiento y `Battle` contiene la lógica del combate.
- **Formularios — `app/forms/`:** `EntrenadorForm` define el formulario de entrada mediante Flask-WTF, con validadores y protección CSRF integrada en el formulario.

El flujo habitual es **ruta → servicio → repositorio → modelo**. Los datos obtenidos regresan a través de las capas hasta llegar a la ruta, que selecciona la plantilla correspondiente.

En la batalla, la ruta llama a la función `crear_batalla()` del servicio para preparar los participantes y crear el objeto `Battle`. Después utiliza los métodos del modelo para ejecutar los ataques y consultar el estado del combate.

De esta forma, la preparación de la batalla se realiza en el servicio y las reglas del combate se mantienen en el modelo, evitando concentrar esta lógica en las rutas o en las plantillas.

El repositorio no renderiza plantillas y el servicio no depende de Flask ni gestiona peticiones HTTP. Si en el futuro cambiase el formato de los datos, el punto principal que habría que adaptar sería el repositorio.

El JSON se carga una vez cuando se importa el repositorio. Los ataques del JSON se convierten en objetos `Move` y se guardan en cada Pokémon.

Para iniciar una batalla, el servicio crea copias de los Pokémon seleccionados, evitando modificar los objetos originales del repositorio al asignarles los cuatro ataques aleatorios.

Solo `app/` contiene `__init__.py`; las subcarpetas se importan como paquetes de espacio de nombres de Python 3. La ruta del archivo JSON se calcula a partir de la ubicación del propio módulo, por lo que no depende del directorio actual de la terminal.

## Blueprints y organización de las rutas

Se utilizan dos Blueprints, registrados en `app/main.py`:

- **`main_bp` — `app/routes/main_routes.py`:** contiene la página de inicio (`/`) y el cierre de sesión (`/logout`). Son las rutas relacionadas con la entrada y la sesión general del entrenador.
- **`battle_bp` — `app/routes/battle_routes.py`:** contiene el listado (`/pokemons`), el detalle (`/pokemons/<int:id>/`), la batalla (`/battle`) y la creación de una nueva batalla (`/battle/new`). Estas rutas forman el flujo de consulta, selección y combate de Pokémon.

Esta separación mantiene juntas las rutas que cumplen funciones relacionadas y satisface el requisito de disponer, como mínimo, de dos Blueprints.

Para construir las URL internas se utiliza `url_for`, incluyendo el nombre del Blueprint en el endpoint. Por ejemplo, `battle.listado_pokemons`.

## Formularios con Flask-WTF

El proyecto incorpora la carpeta `forms/`, donde se encuentra la clase `EntrenadorForm`.

Esta clase hereda de `FlaskForm` y utiliza validadores para comprobar que el nombre del entrenador no esté vacío y tenga entre 3 y 15 caracteres.

La plantilla de inicio utiliza los campos del formulario y `form.hidden_tag()` para incluir el campo de protección CSRF correspondiente.

## Instalación y ejecución

Se necesita Python 3 y Git.

1. Clona el repositorio y entra en su carpeta:

   ```bash
   git clone https://github.com/CristinaFR8/Pokedorable.git
   cd Pokedorable
   ```

2. Crea y activa un entorno virtual.

   En Windows PowerShell:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   En Windows CMD:

   ```cmd
   python -m venv venv
   .\venv\Scripts\activate
   ```

   En Git Bash:

   ```bash
   python -m venv venv
   source venv/Scripts/activate
   ```

3. Instala las dependencias:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Arranca la aplicación desde la carpeta raíz del proyecto:

   ```bash
   python -m app.main
   ```

5. Abre [http://127.0.0.1:5038/](http://127.0.0.1:5038/) en el navegador.

Se utiliza `python -m app.main` porque el proyecto está organizado como un paquete y usa imports absolutos como `app.routes...`.

La aplicación dispone de una clave secreta de desarrollo predeterminada para facilitar las pruebas locales. Para un despliegue real debe configurarse `SECRET_KEY` mediante una variable de entorno y no utilizar una clave pública o conocida.

## Vistas y flujo de interacción

### Inicio — `/`

Muestra la bienvenida y dos Pokémon de ejemplo. El formulario envía el campo `trainer` mediante POST.

`EntrenadorForm`, definido como una clase de Flask-WTF, comprueba que el campo no esté vacío y que tenga entre 3 y 15 caracteres. La plantilla incluye `form.hidden_tag()` para enviar el token CSRF.

Si los datos son válidos, el nombre se guarda en la sesión y se redirige a la Pokédex.

### Listado — `/pokemons`

Requiere que haya un entrenador válido en la sesión. Permite buscar Pokémon por nombre y filtrarlos por tipo.

Estos filtros se envían mediante parámetros de URL porque describen la búsqueda actual y resulta útil poder recargarla o compartirla.

Otro formulario permite elegir un Pokémon por su nombre. Si existe, su identificador se guarda en la sesión, se elimina la batalla anterior si existe y se redirige a la pantalla de combate.

### Detalle — `/pokemons/<id>/`

Muestra los datos del Pokémon indicado por su identificador: imágenes, altura, peso, clasificación calculada por `Pokemon`, tipos, estadísticas gráficas y ataques.

Si no existe ese identificador, la ruta devuelve una respuesta 404. Se necesita una sesión de entrenador para acceder.

### Batalla — `/battle`

Recupera de la sesión el Pokémon seleccionado. Si todavía no existe una batalla, la ruta llama a la función `crear_batalla()` del servicio.

Esta función selecciona un rival aleatorio distinto del Pokémon del entrenador, crea copias de ambos Pokémon y asigna cuatro movimientos aleatorios a cada participante.

La selección de movimientos comprueba que cada participante disponga de al menos un movimiento capaz de causar daño al rival. Si los cuatro movimientos seleccionados inicialmente no cumplen esta condición, se sustituye uno de ellos por un movimiento ofensivo válido.

De esta forma, se evita iniciar una batalla en la que alguno de los participantes no pueda causar daño, sin excluir del catálogo los movimientos de estado ni aquellos frente a los que el rival sea inmune.

El servicio devuelve un objeto `Battle` y la ruta guarda su representación como diccionario en la sesión.

La pantalla muestra los dos Pokémon, sus nombres, imágenes, puntos de salud, los cuatro movimientos del entrenador y el historial de la batalla. También se muestra el tipo, la precisión, la potencia y, cuando corresponde, el efecto de cada movimiento.

Cuando el entrenador pulsa un botón de ataque, se envía una petición POST con el nombre original del movimiento. El modelo comprueba que el ataque sea válido y que la batalla no haya terminado.

Primero actúa el Pokémon del entrenador y, si el rival sigue teniendo puntos de salud, la CPU responde con uno de sus cuatro movimientos elegido aleatoriamente.

Después de ejecutar los movimientos, se actualiza la batalla en la sesión y se redirige a `/battle` mediante una petición GET. Esto evita que se repita el ataque al recargar la página.

Cuando uno de los Pokémon llega a cero puntos de salud, se muestra el resultado de la batalla y desaparecen los botones de ataque.

### Continuar una batalla

La barra de navegación muestra el botón «Continuar batalla» únicamente cuando existe una batalla en la sesión y su ganador es `None`.

Este enlace permite regresar a `/battle` desde otras vistas, conservando el rival, los movimientos, los puntos de salud, el historial y los aumentos de ataque. No se crea una nueva batalla al utilizar este enlace.

Si se selecciona un Pokémon mediante el formulario de la Pokédex, se inicia una nueva batalla.

### Nueva batalla — `/battle/new`

Esta ruta recibe una petición POST y comprueba que la batalla anterior haya terminado.

Se conserva el identificador del rival anterior y se elimina la batalla de la sesión. Al volver a `/battle`, el servicio crea una nueva batalla con el mismo Pokémon del entrenador y un rival distinto del anterior.

Los puntos de salud se recuperan, el historial comienza vacío, se eliminan los aumentos de ataque acumulados y se seleccionan de nuevo los cuatro movimientos de cada participante.

También existe la opción de volver a la Pokédex para seleccionar otro Pokémon.

### Cierre de sesión — `/logout`

El botón aparece cuando hay un entrenador en la sesión. Envía una petición POST que elimina los datos de sesión mediante `session.clear()` y vuelve a la página principal.

## Gestión de sesión

Se utiliza Flask-Session con almacenamiento en archivos (`SESSION_TYPE = "filesystem"`) y sesiones no permanentes.

- `session["trainer"]`: nombre del entrenador. Se conserva para identificar al usuario durante la navegación y proteger las vistas que requieren haber pasado por el inicio.
- `session["pokemon"]`: identificador del Pokémon seleccionado, necesario para recuperar la elección sin pasarla por la URL.
- `session["battle"]`: diccionario que contiene los participantes, sus Pokémon y movimientos, el historial de turnos y el ganador de la batalla.
- `session["rival_anterior"]`: identificador del rival de la batalla anterior. Se utiliza temporalmente para evitar que se repita el mismo rival al iniciar una nueva batalla.

La clase `Battle` dispone de los métodos `to_dict()` y `from_dict()` para convertir el objeto en un diccionario y reconstruirlo cuando se recibe una nueva petición.

De esta forma, se guardan datos serializables en la sesión en lugar de guardar directamente los objetos del modelo.

Los puntos de salud actuales y los aumentos de ataque se calculan a partir del historial de turnos, por lo que no es necesario almacenarlos por separado en la sesión.

Las rutas del Blueprint de batalla están protegidas mediante el decorador `require_entrenador`, que comprueba que exista un entrenador en la sesión.

Los filtros no se guardan en la sesión: se envían por parámetros de URL y pueden modificarse desde la propia dirección.

Al cerrar sesión, `session.clear()` elimina los datos anteriores.

## Fase V: lógica de combate

### Modelo de batalla

La clase `Battle`, definida en `app/models/battle.py`, representa una batalla entre dos participantes.

La estructura de la batalla contiene:

- `participants`: lista con los dos participantes. El índice 0 corresponde al entrenador y el índice 1 a la CPU.
- `turns`: lista con todos los movimientos realizados durante la batalla.
- `winner`: índice del participante ganador. Su valor es `None` mientras la batalla no haya terminado.

Cada turno contiene los siguientes datos:

| Clave | Descripción |
|---|---|
| `number` | Número consecutivo del turno, comenzando en 1. |
| `attacker` | Índice del participante que realiza el movimiento. |
| `move` | Nombre del movimiento utilizado. |
| `hit` | Indica si el movimiento ha acertado. |
| `damage` | Cantidad de daño calculada para el movimiento. |
| `remaining_hp` | Puntos de salud restantes del defensor. |
| `critical` | Indica si se ha producido un golpe crítico. |
| `effective` | Indica si la efectividad del ataque es superior a 1. |
| `effectiveness` | Multiplicador de efectividad del movimiento. |
| `stab` | Indica si se aplica la bonificación por coincidencia de tipo. |
| `status` | Indica si el movimiento se trata como un movimiento de estado. |
| `attack_boost` | Número de niveles de ataque aumentados en el turno. |

Las claves `critical`, `effective`, `effectiveness`, `stab`, `status` y `attack_boost` se han añadido para implementar las mecánicas avanzadas sin modificar las claves obligatorias del enunciado.

### Métodos principales

| Método | Función |
|---|---|
| `attack(move_name)` | Ejecuta el movimiento del entrenador y la respuesta de la CPU si el rival sigue teniendo puntos de salud. |
| `current_hp(participant)` | Calcula los puntos de salud actuales del participante a partir de su vida máxima y del daño recibido. |
| `attack_level(participant)` | Calcula el nivel de ataque acumulado a partir del historial. |
| `check_effectiveness(move, defender)` | Calcula la efectividad del movimiento frente a los tipos del defensor. |
| `can_damage(move, defender)` | Comprueba si el movimiento puede causar daño al defensor. |
| `is_over()` | Comprueba si la batalla ha terminado. |
| `log()` | Devuelve una lista de mensajes que describen lo ocurrido en cada turno. |
| `to_dict()` | Convierte la batalla en un diccionario para guardarla en la sesión. |
| `from_dict(data)` | Reconstruye un objeto `Battle` a partir de los datos guardados. |

### Lógica básica

El entrenador siempre actúa primero. Si el rival sigue teniendo puntos de salud después del movimiento, responde con uno de sus movimientos elegido aleatoriamente.

Para determinar si un movimiento acierta, se utiliza su precisión. Se genera un número aleatorio entre 1 y 100 y se compara con su precisión. Si la precisión es `None`, el movimiento siempre acierta.

Cuando un movimiento ofensivo acierta, el daño básico se calcula utilizando un porcentaje aleatorio entre el 15 % y el 30 % de los puntos de salud máximos del defensor. Sobre este daño básico se aplican los multiplicadores de las mecánicas avanzadas.

El resultado se convierte en un número entero al final del cálculo.

Si el movimiento falla, el daño es cero.

Los puntos de salud nunca pueden ser inferiores a cero. Cuando uno de los participantes llega a cero, se registra el ganador y termina la batalla.

### Mecánicas avanzadas

Se han añadido varias mecánicas inspiradas en los juegos de Pokémon para que las batallas sean más variadas y permitan elegir los movimientos teniendo en cuenta sus características.

#### Potencia de los movimientos

El daño básico se multiplica por la potencia del movimiento dividida entre 100.

Por ejemplo:

- Un movimiento de potencia 20 aplica un multiplicador de 0,2.
- Un movimiento de potencia 80 aplica un multiplicador de 0,8.
- Un movimiento de potencia 100 mantiene el daño básico.
- Un movimiento de potencia 120 aplica un multiplicador de 1,2.

La potencia permite diferenciar los movimientos ofensivos sin sustituir el cálculo básico del enunciado.

Esta mecánica hace que la elección del movimiento no dependa únicamente de su precisión o de su tipo, sino también de su capacidad para causar daño.

#### Golpes críticos

Cada movimiento ofensivo que acierta y frente al que el rival no es inmune tiene un 10 % de probabilidad de convertirse en un golpe crítico.

Cuando se produce un crítico, el daño se multiplica por 1,5 y se registra mediante la clave `critical`.

Esta mecánica se ha elegido para introducir un elemento de azar adicional y hacer que un mismo movimiento pueda causar diferentes cantidades de daño.

#### Efectividad de tipos

Se utilizan tres diccionarios para representar las ventajas, resistencias e inmunidades de los 18 tipos de Pokémon.

| Relación entre tipos | Multiplicador |
|---|---:|
| Supereficaz | 2 |
| Neutra | 1 |
| Poco eficaz | 0,5 |
| Inmunidad | 0 |

Por ejemplo:

- Fuego tiene ventaja frente a Planta, Hielo, Bicho y Acero.
- Agua tiene ventaja frente a Fuego, Tierra y Roca.
- Eléctrico tiene ventaja frente a Agua y Volador.
- Planta es poco eficaz frente a Fuego.
- Normal no puede causar daño a Fantasma.
- Eléctrico no puede causar daño a Tierra.

Si el defensor tiene dos tipos, se combinan sus multiplicadores.

| Combinación | Multiplicador |
|---|---:|
| Doble ventaja | 4 |
| Una ventaja y una relación neutra | 2 |
| Una ventaja y una resistencia | 1 |
| Una resistencia y una relación neutra | 0,5 |
| Doble resistencia | 0,25 |
| Al menos una inmunidad | 0 |

Por ejemplo, un movimiento de tipo Lucha contra Cutiefly (Bicho/Hada) aplica un multiplicador de 0,25 porque ambos tipos resisten Lucha.

Si alguno de los tipos del defensor es inmune al movimiento, el daño es cero independientemente de la relación con su otro tipo.

Esta mecánica permite que la elección del movimiento dependa también de los tipos del rival y no únicamente de la potencia o del azar.

#### Bonificación por tipo (STAB)

STAB (Same Type Attack Bonus) es una bonificación que se aplica cuando el tipo de un movimiento ofensivo coincide con alguno de los tipos del Pokémon que lo utiliza.

En ese caso, el daño se multiplica por 1,5.

Por ejemplo, si Minccino, que es de tipo Normal, utiliza un movimiento ofensivo de tipo Normal, recibe esta bonificación. Si utiliza un movimiento de tipo Eléctrico, no se aplica.

La bonificación se registra mediante la clave `stab` y se indica en el historial de la batalla.

Esta mecánica permite que los tipos del Pokémon atacante también influyan en el daño, dando importancia a la elección del Pokémon y de sus movimientos.

#### Movimientos de estado y aumentos de ataque

Los movimientos sin potencia se tratan como movimientos de estado. No causan daño directamente y sus efectos se consultan en el diccionario `MOVE_EFFECTS` del modelo `Battle`.

Actualmente se ha implementado Limpieza General (`tidy-up`), que aumenta el ataque del Pokémon que lo utiliza en un nivel.

Los aumentos se acumulan hasta un máximo de seis niveles, siguiendo el sistema de niveles de ataque de los juegos originales.

| Nivel de ataque | Multiplicador |
|---:|---:|
| 0 | 1 |
| 1 | 1,5 |
| 2 | 2 |
| 3 | 2,5 |
| 4 | 3 |
| 5 | 3,5 |
| 6 | 4 |

Cada aumento afecta a los movimientos ofensivos posteriores del Pokémon que lo ha utilizado.

Una vez alcanzado el nivel seis, los usos adicionales del movimiento no aumentan el ataque.

El nivel de ataque se calcula a partir de los aumentos registrados en los turnos anteriores, sin guardar un contador adicional en la sesión. Al iniciar una nueva batalla, los aumentos desaparecen junto con el historial anterior.

La interfaz muestra «Sin daño» en lugar de la potencia y describe el efecto de Limpieza General.

El diccionario permite incorporar otros movimientos que aumenten el ataque sin introducir condiciones específicas para cada Pokémon. Los movimientos de estado sin un efecto implementado no producen efectos adicionales.

Esta mecánica permite elegir entre causar daño directamente o utilizar un turno para aumentar el daño de los movimientos posteriores.

#### Fórmula de daño

El cálculo del daño combina la lógica básica del enunciado con las mecánicas avanzadas implementadas.

```text
Daño base = PS máximos del defensor × porcentaje aleatorio (15-30) / 100

Daño = daño base
       × (potencia / 100)
       × efectividad
       × multiplicador crítico
       × multiplicador STAB
       × (1 + nivel de ataque / 2)
```

Los multiplicadores crítico y STAB valen 1 cuando no se aplican.

El resultado se convierte en entero al final y se garantiza un mínimo de un punto de daño para los movimientos ofensivos que aciertan y no encuentran una inmunidad.

Los movimientos fallidos, los movimientos de estado y los ataques frente a los que el rival es inmune causan cero puntos de daño.

Todos los multiplicadores pueden combinarse en un mismo ataque.

Por ejemplo, un movimiento puede ser supereficaz, producir un golpe crítico, recibir la bonificación STAB y beneficiarse de los aumentos de ataque acumulados.

El historial muestra el daño calculado, aunque supere los puntos de salud restantes del defensor. Los PS nunca bajan de cero.

No se establece un límite máximo de daño, por lo que es posible derrotar a un Pokémon de un solo golpe si se combinan suficientes factores favorables.

#### Adaptaciones respecto a los juegos originales

El objetivo no es reproducir todas las reglas de Pokémon, sino ampliar el sistema de combate del enunciado manteniendo una lógica comprensible.

Se han tomado las siguientes decisiones:

- Se conserva el daño básico basado en los puntos de salud máximos del defensor, tal y como establece el enunciado.
- El entrenador siempre actúa primero, independientemente de la velocidad de los Pokémon.
- Limpieza General aumenta únicamente el ataque. No aumenta la velocidad ni elimina obstáculos del campo, ya que estas mecánicas no forman parte del sistema de combate implementado.
- No se distinguen los ataques físicos de los especiales.
- No se implementan todos los efectos secundarios de los movimientos originales, como la recuperación de salud de Beso Drenaje.
- Los movimientos del catálogo siguen estando disponibles para la selección aleatoria.
- La CPU selecciona sus movimientos aleatoriamente, sin priorizar los más eficaces.
- Se muestra el daño numérico en el historial para facilitar la comprensión y comprobación de las mecánicas.

Estas decisiones permiten mantener un sistema de combate inspirado en Pokémon sin introducir toda la complejidad de los juegos originales.

### Historial de batalla

Cada movimiento queda registrado en la lista `turns`.

El método `log()` genera mensajes en lenguaje natural indicando el Pokémon atacante, el movimiento utilizado, si ha acertado y el daño causado.

También informa de:

- Golpes críticos.
- Movimientos supereficaces.
- Movimientos poco eficaces.
- Inmunidades.
- Bonificación por tipo.
- Aumentos de ataque.
- Movimientos de estado que no producen efectos adicionales.

El servicio prepara las traducciones de los movimientos mediante la función `obtener_historial_batalla()` para mostrar el historial en castellano, mientras que los nombres originales se mantienen en el modelo.

### Control de excepciones

Se han creado dos excepciones personalizadas:

- `InvalidMove`: se lanza cuando el movimiento recibido no pertenece a los cuatro movimientos del Pokémon del entrenador.
- `BattleOver`: se lanza cuando se intenta realizar un movimiento después de que la batalla haya terminado.

La ruta captura estas excepciones y muestra un mensaje al usuario sin modificar el estado de la batalla existente.

### Comprobaciones realizadas

Durante el desarrollo se han realizado pruebas manuales para comprobar:

- Victoria del entrenador y de la CPU.
- Actualización de los puntos de salud.
- Movimientos acertados y fallidos.
- Influencia de la potencia en el daño.
- Aparición de golpes críticos.
- Movimientos supereficaces y poco eficaces.
- Inmunidades entre tipos.
- Efectividad frente a Pokémon de doble tipo.
- Aplicación de la bonificación STAB.
- Funcionamiento de Limpieza General.
- Acumulación de los aumentos de ataque.
- Visualización de los efectos de los movimientos de estado.
- Registro de los movimientos en el historial.
- Finalización de la batalla cuando un Pokémon llega a cero puntos de salud.
- Creación de una nueva batalla contra otro rival.
- Conservación del estado al recargar la página.
- Continuación de una batalla activa desde Inicio y la Pokédex sin perder el progreso.
- Desaparición del enlace «Continuar batalla» al finalizar el combate.
- Conservación de los aumentos de ataque al recargar la página.
- Rechazo de movimientos no válidos.
- Rechazo de peticiones de ataque después de finalizar la batalla.

Se han probado batallas utilizando Minccino y Jigglypuff como Pokémon del entrenador frente a diferentes rivales, obteniendo tanto victorias como derrotas.

También se han comprobado situaciones en las que se combinan varias mecánicas en un mismo movimiento, como un golpe crítico supereficaz después de haber aumentado el ataque mediante Limpieza General.

#### Pruebas del modelo

El archivo `test_battle.py` contiene pruebas específicas del modelo `Battle` para comprobar situaciones que pueden resultar difíciles de reproducir mediante batallas normales.

Las pruebas realizadas son:

| Prueba | Resultado esperado | Resultado obtenido |
|---|---|---|
| Utilizar Limpieza General ocho veces | El ataque aumenta hasta seis niveles y no supera ese límite. | Correcto |
| Serializar y reconstruir la batalla | Se conservan el historial y los aumentos de ataque. | Correcto |
| Utilizar un movimiento de tipo Lucha contra Cutiefly | La efectividad es 0,25 debido a la doble resistencia. | Correcto |

Para ejecutar estas pruebas desde la raíz del proyecto, con el entorno virtual activado y las dependencias instaladas:

```bash
python test_battle.py
```

Resultado obtenido:

```text
Uso 1: nivel de ataque 1
Uso 2: nivel de ataque 2
Uso 3: nivel de ataque 3
Uso 4: nivel de ataque 4
Uso 5: nivel de ataque 5
Uso 6: nivel de ataque 6
Uso 7: nivel de ataque 6
Uso 8: nivel de ataque 6
Prueba superada correctamente.
Prueba de persistencia superada correctamente.
Efectividad: 0.25
Prueba de doble resistencia superada correctamente.
```

Las tres comprobaciones han dado el resultado esperado. Estas pruebas cubren las principales mecánicas añadidas, aunque no todas las combinaciones posibles de movimientos y Pokémon.

## Datos y plantillas

Los datos están en `data/pokemons-cute.json`. El repositorio lo lee una vez al importarse y crea objetos `Pokemon` y `Move` a partir de sus campos.

Las plantillas utilizan herencia Jinja: `base.html` contiene la estructura compartida, la navegación y el pie de página; las demás plantillas rellenan sus bloques.

Las rutas y los recursos estáticos se generan con `url_for`.
